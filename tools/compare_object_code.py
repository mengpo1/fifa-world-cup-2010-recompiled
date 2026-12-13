#!/usr/bin/env python3
"""Compares the code and data of the object files of two builds, debug information and the
builds' own folder names excepted.

tools/compare_generated_trees.py proves that two trees of generated SOURCE are the same. That is
not the same thing as the same compiled code (reserve R-45): the objects also depend on the
compiler, its flags, the definitions and on every header the sources include -- the SDK's
installed headers among them, through the precompiled header. This tool answers the second
question, for two build folders of the port built from identical generated sources:

    compare_object_code.py BUILD_A BUILD_B [--under SUBFOLDER] [--path LEFT=RIGHT ...]

It pairs the *.o files of the two folders by their path relative to each (optionally only those
under SUBFOLDER) and compares, pair by pair, everything the linker takes into the program:

  * every section's bytes -- .text*, .rodata*, .data*, .init_array and the rest -- by name, in
    order; the sizes of .bss-like sections;
  * every relocation, by place, type, the symbol it names and the target it reaches;
  * the symbol table, entry by entry: name, value, size, type, binding, visibility, section.

The same code built in two folders is not the same bytes: __FILE__ (in the SDK's logging and
assert macros, and so in the generated code) holds the absolute path of the source, and an inline
function of an SDK header the path of that header, in the SDK's own store path. Those strings sit
in the string sections (.rodata.str*), and their lengths move every string after them. So the
string sections are compared as lists of strings, after replacing, in the left build's strings,
each LEFT given with --path by its RIGHT (for M4: the two private trees, and the two SDKs); and a
relocation or symbol that points into a string section is compared by the string it points at,
not by its offset. Nothing else is rewritten: a path anywhere else is a difference.

What is set aside, because it holds the build's paths or the compiler's identity rather than code:
the .debug* sections and their relocations, .comment, the raw .strtab (names are compared through
the symbols), and STT_FILE symbols (the source file's name as the build spelt it).

Verdicts, as the exit status:
  0  IDENTICAL      every object is on both sides, and every pair is the same, as above
  1  DIFFERENT      an object is on one side only, or a pair differs: the first few differing
                    sections and symbols are named. A string section that differs is reported by
                    string number and lengths, never by its text (it can hold private paths); if
                    only strings differ, it says so, as a hint that a --path is missing
  2  cannot tell    a folder is unreadable, holds no object, or an object is not ELF64 little-endian

ELF64 little-endian only (x86_64 and aarch64 Linux, the builds this project compares). A Mach-O
(macOS) or COFF (Windows) object is "cannot tell", never "identical".
"""

import argparse
import bisect
import hashlib
import struct
import sys
from pathlib import Path

SET_ASIDE_PREFIXES = (".debug", ".rela.debug", ".rel.debug", ".zdebug")
SET_ASIDE_NAMES = {".comment", ".strtab"}
SHT_SYMTAB, SHT_RELA, SHT_NOBITS, SHT_REL = 2, 4, 8, 9
SHF_MERGE, SHF_STRINGS = 0x10, 0x20
STT_SECTION, STT_FILE = 3, 4
SHOWN = 5


class CannotTell(Exception):
    pass


class StringSection:
    """A section of NUL-terminated strings, as a list, with the place of each."""

    def __init__(self, body, substitutions):
        self.starts, self.strings, at = [], [], 0
        for piece in body.split(b"\0")[:-1] if body.endswith(b"\0") else body.split(b"\0"):
            self.starts.append(at)
            at += len(piece) + 1
            for left, right in substitutions:
                piece = piece.replace(left, right)
            self.strings.append(piece)

    def place(self, offset):
        """(string number, distance from its start) for an offset into the section: the nearest
        string start, so that an offset just before a string (a PC-relative addend) names that
        string and not the end of the one before it, whose length may be a path's."""
        if not self.starts:
            return (None, offset)
        i = bisect.bisect_left(self.starts, offset)
        candidates = [j for j in (i - 1, i) if 0 <= j < len(self.starts)]
        best = min(candidates, key=lambda j: (abs(offset - self.starts[j]), -j))
        return (best, offset - self.starts[best])


def read_object(path, substitutions=()):
    """{section key: comparable form}, from an ELF64 LE object."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise CannotTell(f"cannot read {path}: {exc}") from exc
    if len(data) < 64 or data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise CannotTell(f"{path} is not an ELF64 little-endian object")
    try:
        shoff, = struct.unpack_from("<Q", data, 0x28)
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
        headers = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
                   for i in range(shnum)]
        names_at = headers[shstrndx][4]

        def cstr(offset):
            return data[offset:data.index(b"\0", offset)].decode("utf-8", "replace")

        names = [cstr(names_at + h[0]) for h in headers]

        def body(index):
            h = headers[index]
            return b"" if h[1] == SHT_NOBITS else data[h[4]:h[4] + h[5]]

        strings = {i: StringSection(body(i), substitutions) for i, h in enumerate(headers)
                   if i and h[2] & SHF_MERGE and h[2] & SHF_STRINGS and h[9] <= 1}

        def where(section, value):
            """A value in a section: a string place in a string section, else the value."""
            if section in strings:
                return ("string",) + strings[section].place(value)
            return value

        # The symbol table, kept whole by index (relocations name symbols by index), and as the
        # compared list without the file symbols.
        symbols, compared_symbols = [], []
        for index, h in enumerate(headers):
            if h[1] != SHT_SYMTAB:
                continue
            strtab = headers[h[6]][4]
            for at in range(h[4], h[4] + h[5], h[9] or 24):
                st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
                    "<IBBHQQ", data, at)
                section = names[st_shndx] if 0 < st_shndx < len(names) else st_shndx
                name = section if st_info & 0xF == STT_SECTION else cstr(strtab + st_name)
                symbols.append((name, st_shndx, st_value))
                if st_info & 0xF != STT_FILE:
                    # In a string section a symbol's size is its string's, compared already.
                    size = None if st_shndx in strings else st_size
                    compared_symbols.append((name, where(st_shndx, st_value), size, st_info,
                                             st_other, section))

        sections, seen = {}, {}
        for index, (h, name) in enumerate(zip(headers, names)):
            sh_type, sh_flags, sh_size, sh_info, sh_entsize = h[1], h[2], h[5], h[7], h[9]
            if index == 0 or sh_type == SHT_SYMTAB:
                continue
            if name.startswith(SET_ASIDE_PREFIXES) or name in SET_ASIDE_NAMES:
                continue
            if index in strings:
                form = ("strings", sh_type, sh_flags, tuple(strings[index].strings))
            elif sh_type in (SHT_RELA, SHT_REL):
                rela = sh_type == SHT_RELA
                size = sh_entsize or (24 if rela else 16)
                entries = []
                for at in range(h[4], h[4] + sh_size, size):
                    if rela:
                        r_offset, r_info, r_addend = struct.unpack_from("<QQq", data, at)
                    else:
                        (r_offset, r_info), r_addend = struct.unpack_from("<QQ", data, at), 0
                    sym_name, sym_section, sym_value = symbols[r_info >> 32] if symbols else (
                        None, 0, 0)
                    target = (where(sym_section, sym_value + r_addend) if sym_section in strings
                              else r_addend)
                    entries.append((r_offset, r_info & 0xFFFFFFFF, sym_name, target))
                form = ("relocations", sh_type, sh_flags, names[sh_info], tuple(entries))
            else:
                digest = hashlib.sha256(struct.pack("<IQQ", sh_type, sh_flags, sh_size) +
                                        body(index)).hexdigest()
                form = ("bytes", digest)
            seen[name] = seen.get(name, 0) + 1
            sections[name if seen[name] == 1 else f"{name}#{seen[name]}"] = form
        sections[" symbols"] = ("symbols", tuple(compared_symbols))
    except (struct.error, IndexError, ValueError) as exc:
        raise CannotTell(f"{path}: malformed ELF: {exc}") from exc
    return sections


def objects(folder, under):
    root = Path(folder)
    if not root.is_dir():
        raise CannotTell(f"not a folder: {folder}")
    base = root / under if under else root
    found = {str(p.relative_to(root)): p for p in base.rglob("*.o") if p.is_file()}
    if not found:
        raise CannotTell(f"no *.o under {base}")
    return found


def describe(name, left, right):
    if left[0] == "strings" and right[0] == "strings":
        a, b = left[3], right[3]
        if len(a) != len(b):
            return f"section {name}: {len(a)} strings against {len(b)}"
        differing = [i for i in range(len(a)) if a[i] != b[i]]
        shown = ", ".join(f"string {i} ({len(a[i])} and {len(b[i])} bytes)"
                          for i in differing[:SHOWN])
        return f"section {name}: {len(differing)} string(s) differ: {shown}"
    if name == " symbols":
        only_a = sorted(set(left[1]) - set(right[1]), key=repr)[:SHOWN]
        only_b = sorted(set(right[1]) - set(left[1]), key=repr)[:SHOWN]
        return (f"symbols differ: first only on the left {[s[0] for s in only_a]}, "
                f"first only on the right {[s[0] for s in only_b]}"
                if only_a or only_b else "symbols differ in order")
    return f"section {name} differs"


def compare(a, b, substitutions):
    """(problems, only strings differ) between two objects; no problem when they are the same."""
    left, right = read_object(a, substitutions), read_object(b)
    problems, kinds = [], set()
    if list(left) != list(right):
        problems.append(f"sections differ in name or order: "
                        f"{sorted(set(left) ^ set(right)) or 'same names, other order'}")
        kinds.add("layout")
    for name in left:
        if name in right and left[name] != right[name]:
            problems.append(describe(name, left[name], right[name]))
            kinds.add(left[name][0])
    return problems, kinds == {"strings"}


def parse_path(text):
    left, sep, right = text.partition("=")
    if not sep or not left:
        raise argparse.ArgumentTypeError(f"expected LEFT=RIGHT, got {text!r}")
    return left.encode(), right.encode()


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("left")
    ap.add_argument("right")
    ap.add_argument("--under", default="", help="compare only the objects under this subfolder")
    ap.add_argument("--path", type=parse_path, action="append", default=[],
                    help="LEFT=RIGHT: in the left build's strings, read LEFT as RIGHT")
    args = ap.parse_args(argv[1:])
    # Longest first, so that a folder inside another is replaced before its parent.
    substitutions = sorted(args.path, key=lambda pair: -len(pair[0]))
    try:
        left, right = objects(args.left, args.under), objects(args.right, args.under)
        only = sorted(set(left) ^ set(right))
        differing, strings_only = {}, 0
        for rel in sorted(set(left) & set(right)):
            problems, just_strings = compare(left[rel], right[rel], substitutions)
            if problems:
                differing[rel] = problems
                strings_only += just_strings
    except CannotTell as exc:
        print(f"CANNOT TELL: {exc}")
        return 2
    both = len(set(left) & set(right))
    for rel in only[:SHOWN]:
        print(f"only {'left' if rel in left else 'right'}: {rel}")
    for rel in list(differing)[:SHOWN]:
        print(f"differs: {rel}")
        for problem in differing[rel][:SHOWN]:
            print(f"   {problem}")
    if only or differing:
        print(f"DIFFERENT: {len(only)} object(s) on one side only, {len(differing)} of {both} "
              f"pair(s) differ")
        if differing and strings_only == len(differing):
            print("   every differing pair differs in its strings only: if they are the builds' "
                  "folders, give them with --path LEFT=RIGHT")
        return 1
    print(f"IDENTICAL: {both} object(s), the same code, data, relocations and symbols on both "
          f"sides (debug information, .comment and file symbols set aside; "
          f"{len(substitutions)} path substitution(s) in strings)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
