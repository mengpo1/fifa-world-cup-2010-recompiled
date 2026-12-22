#!/usr/bin/env python3
"""Compares the code and data of the object files of two builds, debug information and the
builds' own folder names excepted.

tools/compare_generated_trees.py proves that two trees of generated SOURCE are the same. That is
not the same thing as the same compiled code (reserve R-45): the objects also depend on the
compiler, its flags, the definitions and on every header the sources include -- the SDK's
installed headers among them, through the precompiled header. This tool answers the second
question, for two build folders of the port built from identical generated sources:

    compare_object_code.py BUILD_A BUILD_B [--complete | --under SUBFOLDER]
                           [--path LEFT=RIGHT ...]

What it compares, pair by pair, is everything the linker takes into the program:

  * every section's bytes -- .text*, .rodata*, .data*, .init_array and the rest -- by name, in
    order, with its flags, alignment and element size; the sizes of .bss-like sections;
  * every relocation, by place, type, the very symbol it names and the target it reaches;
  * the symbol table, entry by entry: name, value, size, type, binding, visibility, section.

WHICH OBJECTS. The port is several CMake targets, each with a folder of its own: the executable
(CMakeFiles/fifawc10.dir), the recompiled executable's code (fifawc10_recomp.dir, an object
library) and the game's module (fifawc10_fifadllzf.dir). --under one of them leaves the others
out, and the verdict then says how many objects it did not look at. --complete is for a verdict
on the whole build: every object under both folders, after checking each folder against its own
build.ninja -- an object the build declares and the folder lacks, or an object in the folder the
build does not declare, is "cannot tell", even when both sides lack the same one.

HOW THEY ARE PAIRED. By name only, one to one: the path of the object relative to its build
folder. Contents are never used to pair; two objects without a common name stay unpaired, however
alike. One thing in a name is not the object's own: CMake names the object of a source that lies
outside the project after that source's ABSOLUTE path, without its first '/', below
CMakeFiles/<target>.dir/. Two sources of the SDK are compiled into the port that way, so their
objects carry the SDK's store path in their names. A folder declared with --path is read there as
it is in the strings, at that one place in the name. Every pair made so is listed.

WHAT --path MEANS. The same code built in two folders is not the same bytes: __FILE__ (in the
SDK's logging and assert macros, and so in the generated code) holds the absolute path of the
source, and an inline function of an SDK header the path of that header, in the SDK's own store
path. Those strings sit in the string sections (.rodata.str*), and their lengths move every string
after them. So the string sections are compared as lists of strings, and a relocation or symbol
that points into one is compared by the string it points at. --path LEFT=RIGHT declares that the
folder LEFT of the left build plays the part RIGHT plays in the right build. LEFT in the left
build and RIGHT in the right build are both read as one neutral mark; LEFT on the right, or RIGHT
on the left, stays what it is and is a difference (a build that used the other's SDK is caught).
Whole folders only: /a/tree is not read inside /a/tree-two, nor after another name's character
(-I/a/tree). Nothing else is rewritten: a path in
any other section is a difference. Both must be absolute; no folder may be declared twice on one
side; and a declared folder found in neither the compared strings nor the names of its build is
refused, as a substitution nothing justifies.

What is set aside, because it holds the build's paths or the compiler's identity rather than code:
the .debug* sections that are not loaded, with their relocations, .comment, the raw .strtab (names are compared through
the symbols), and STT_FILE symbols (the source file's name as the build spelt it).

Verdicts, as the exit status:
  0  IDENTICAL      every object looked at is on both sides, and every pair is the same, as above
  1  DIFFERENT      an object is on one side only, or a pair differs: the first few differing
                    sections and symbols are named. A string section that differs is reported by
                    string number and lengths, never by its text (it can hold private paths); if
                    only strings differ, it says so, as a hint that a --path is missing
  2  cannot tell    a folder is unreadable, holds no object or is not complete (--complete), an
                    object is not ELF64 little-endian, the two sides are one and the same file, or
                    a --path is malformed, ambiguous or justified by nothing, or an object is malformed

ELF64 little-endian only (x86_64 and aarch64 Linux, the builds this project compares). A Mach-O
(macOS) or COFF (Windows) object is "cannot tell", never "identical".
"""

import argparse
import bisect
import hashlib
import os
import re
import struct
import sys
from pathlib import Path

SET_ASIDE_PREFIXES = (".debug", ".rela.debug", ".rel.debug", ".zdebug")
SET_ASIDE_NAMES = {".comment", ".strtab"}
SHT_SYMTAB, SHT_RELA, SHT_NOBITS, SHT_REL, SHT_GROUP = 2, 4, 8, 9, 17
SHF_ALLOC, SHF_MERGE, SHF_STRINGS, SHF_LINK_ORDER = 0x2, 0x10, 0x20, 0x80
SHN_LORESERVE = 0xFF00
# x86-64's PC-relative relocations count from the end of their own four bytes, so their addend is
# the target less 4. (R_X86_64_PC32, PLT32, GOTPCREL, GOTPCRELX, REX_GOTPCRELX.)
EM_X86_64, X86_64_PC_RELATIVE = 62, {2, 4, 9, 41, 42}
STT_SECTION, STT_FILE = 3, 4
SHOWN = 5


class CannotTell(Exception):
    pass


class Paths:
    """The folders declared for ONE side, each read as a mark. The n-th --path has the same mark
    on both sides. A mark starts with NUL, which neither a string nor a file name can hold, so a
    marked text never equals an unmarked one and two different texts never become the same."""

    def __init__(self, folders):
        self.folders = folders
        self.in_strings, self.in_names = [0] * len(folders), [0] * len(folders)
        self.number = {folder: n for n, folder in enumerate(folders)}
        # Longest first, so that a folder inside another is read as itself, in a single pass.
        either = b"|".join(re.escape(f) for f in sorted(folders, key=len, reverse=True))
        self.pattern = re.compile(
            rb"(?<![A-Za-z0-9_.~+/\x80-\xff-])(?:" + either + rb")(?=/|\Z)") if folders else None

    @staticmethod
    def mark(number):
        return b"\0<path %d>" % (number + 1)

    def string(self, text):
        """(the string with its declared folders marked, [(start, end) of each in the string])"""
        if not self.pattern:
            return text, []
        spans = []

        def replace(match):
            number = self.number[match.group()]
            self.in_strings[number] += 1
            spans.append(match.span())
            return self.mark(number)

        return self.pattern.sub(replace, text), spans

    def name(self, relative):
        """The name an object is paired by: a declared folder is marked only where CMake writes
        the absolute path of a source, right after CMakeFiles/<target>.dir/."""
        text = os.fsencode(relative)
        place = re.match(rb"(?:.*?/)?CMakeFiles/[^/]+\.dir(?=/)", text)
        if self.pattern and place:
            found = self.pattern.match(text[place.end():])
            if found:
                number = self.number[found.group()]
                self.in_names[number] += 1
                return text[:place.end()] + b"/" + self.mark(number) + text[
                    place.end() + found.end():]
        return text


class StringSection:
    """A section of NUL-terminated strings, as a list, with the place of each."""

    def __init__(self, body, paths):
        self.starts, self.raw, self.spans, self.strings, at = [], body.split(b"\0")[:-1], [], [], 0
        for piece in self.raw:
            self.starts.append(at)
            at += len(piece) + 1
            text, spans = paths.string(piece)
            self.strings.append(text)
            self.spans.append(spans)

    def is_whole(self, offset, size):
        """Whether these bytes are one string, its NUL included."""
        i = bisect.bisect_right(self.starts, offset) - 1
        return i >= 0 and offset == self.starts[i] and size == len(self.raw[i]) + 1

    def place(self, offset):
        """What an offset into the section points at: (string number, distance, from where). A
        declared folder has another length on the other side, so past one the distance is taken
        from its end. A pointer INTO a folder is not neutral: it is the text it reaches."""
        i = bisect.bisect_right(self.starts, offset) - 1
        if i < 0:
            return (None, offset, "before")
        distance, base, origin = offset - self.starts[i], 0, "start"
        for n, (start, end) in enumerate(self.spans[i]):
            if distance <= start:
                break
            if distance < end:
                return (i, self.raw[i][distance:], "inside")
            base, origin = end, f"after folder {n}"
        return (i, distance - base, origin)


def read_object(path, paths):
    """{section key: comparable form}, from an ELF64 LE object."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise CannotTell(f"cannot read {path}: {exc}") from exc
    if len(data) < 64 or data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise CannotTell(f"{path} is not an ELF64 little-endian object")
    try:
        machine, = struct.unpack_from("<H", data, 0x12)
        flags, = struct.unpack_from("<I", data, 0x30)
        shoff, = struct.unpack_from("<Q", data, 0x28)
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
        headers = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
                   for i in range(shnum)]
        names_at = headers[shstrndx][4]

        def cstr(offset):
            return data[offset:data.index(b"\0", offset)].decode("utf-8", "surrogateescape")

        names = [cstr(names_at + h[0]) for h in headers]

        def body(index):
            h = headers[index]
            return b"" if h[1] == SHT_NOBITS else data[h[4]:h[4] + h[5]]

        # A name of its own for every section: several can be called .text.startup or .group. The
        # NUL keeps the second .r apart from a section whose name really is ".r#2".
        keys, seen = [], {}
        for name in names:
            seen[name] = seen.get(name, 0) + 1
            keys.append(name if seen[name] == 1 else f"{name}\0#{seen[name]}")

        def set_aside(index):
            """Never a section that is loaded with the program, whatever its name."""
            h, name = headers[index], names[index]
            return not h[2] & SHF_ALLOC and (name.startswith(SET_ASIDE_PREFIXES)
                                             or name in SET_ASIDE_NAMES)

        # Not the debug strings: they are not compared, so a folder found only there is no
        # reason to declare it.
        strings = {}
        for i, h in enumerate(headers):
            if (i and h[2] & SHF_MERGE and h[2] & SHF_STRINGS and h[9] <= 1 and h[5]
                    and not set_aside(i)):
                if not body(i).endswith(b"\0"):
                    raise CannotTell(f"{path}: string section {keys[i]} does not end a string")
                strings[i] = StringSection(body(i), paths)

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
                section = keys[st_shndx] if 0 < st_shndx < SHN_LORESERVE else st_shndx
                name = section if st_info & 0xF == STT_SECTION else cstr(strtab + st_name)
                # Its place among the compared symbols says which one it is: local names repeat.
                symbols.append((name, len(compared_symbols), st_shndx, st_value))
                if st_info & 0xF != STT_FILE:
                    # The size of a whole string is the string's, compared already.
                    size = "whole string" if (st_shndx in strings and strings[st_shndx].is_whole(
                        st_value, st_size)) else st_size
                    compared_symbols.append((name, where(st_shndx, st_value), size, st_info,
                                             st_other, section))

        sections = {"\0header": ("header", data[7:9], data[16:18], machine, flags)}
        for index, (h, key) in enumerate(zip(headers, keys)):
            sh_type, sh_flags, sh_size, sh_info, sh_entsize = h[1], h[2], h[5], h[7], h[9]
            if index == 0 or sh_type == SHT_SYMTAB:
                continue
            if set_aside(index) and not (sh_type in (SHT_RELA, SHT_REL)
                                         and headers[sh_info][2] & SHF_ALLOC):
                continue
            if index in strings:
                form = ("strings", sh_type, sh_flags, tuple(strings[index].strings), h[8], sh_entsize)
            elif sh_type in (SHT_RELA, SHT_REL):
                rela = sh_type == SHT_RELA
                size = sh_entsize or (24 if rela else 16)
                entries = []
                for at in range(h[4], h[4] + sh_size, size):
                    if rela:
                        r_offset, r_info, r_addend = struct.unpack_from("<QQq", data, at)
                    else:
                        (r_offset, r_info), r_addend = struct.unpack_from("<QQ", data, at), 0
                    r_type = r_info & 0xFFFFFFFF
                    sym_name, sym_rank, sym_section, sym_value = (
                        symbols[r_info >> 32] if symbols else (None, 0, 0, 0))
                    target = r_addend
                    if sym_section in strings:
                        ahead = 4 if machine == EM_X86_64 and r_type in X86_64_PC_RELATIVE else 0
                        target = where(sym_section, sym_value + r_addend + ahead)
                    entries.append((r_offset, r_type, sym_name, sym_rank, target))
                form = ("relocations", sh_type, sh_flags, keys[sh_info], tuple(entries))
            else:
                digest = hashlib.sha256(
                    struct.pack("<IQQQQ", sh_type, sh_flags, sh_size, h[8], sh_entsize) +
                    body(index)).hexdigest()
                # A group is known by its signature, a symbol its header names.
                form = ("bytes", digest, symbols[sh_info][:2] if sh_type == SHT_GROUP else None)
            # The section this one is tied to, whose fate at link time it shares.
            sections[key] = (form if not sh_flags & SHF_LINK_ORDER else
                             (*form, ("tied to", keys[h[6]])))
        sections["\0symbols"] = ("symbols", tuple(compared_symbols))
    except (struct.error, IndexError, ValueError, OverflowError) as exc:
        raise CannotTell(f"{path}: malformed ELF: {exc}") from exc
    return sections


def declared_objects(root):
    """The *.o the build itself says it makes: the outputs of the build statements of CMake's
    build.ninja, relative to the build folder."""
    record = root / "build.ninja"
    try:
        text = record.read_text(encoding="utf-8", errors="surrogateescape")
    except OSError as exc:
        raise CannotTell(f"--complete needs the build's own record, build.ninja: {exc}") from exc
    found = set()
    for line in re.sub(r"\$\r?\n[ \t]*", "", text).splitlines():
        if not line.startswith("build "):
            continue
        # Outputs end at the first ':' that is not escaped; '$' escapes ' ', ':' and itself.
        outputs = re.match(r"build ((?:\$.|[^:$])*):", line)
        for word in re.findall(r"(?:\$.|[^ $])+", outputs.group(1)) if outputs else ():
            name = re.sub(r"\$([ :$])", r"\1", word)
            if name.endswith(".o") and "${" not in name:
                found.add(os.path.relpath(root / name, root))
    if not found:
        raise CannotTell(f"{record} declares no *.o")
    return found


def objects(folder, under, complete, paths):
    """({name an object is paired by: its file}, how many objects --under leaves out)"""
    root = Path(folder)
    if not root.is_dir():
        raise CannotTell(f"not a folder: {folder}")
    base = root / under if under else root
    everything = {str(p.relative_to(root)): p for p in root.rglob("*.o") if p.is_file()}
    found = {rel: p for rel, p in everything.items() if base == root or base in p.parents}
    if not found:
        raise CannotTell(f"no *.o under {base}")
    if complete:
        declared = declared_objects(root)
        for what, names in (("declared by build.ninja and not in the folder",
                             declared - set(found)),
                            ("in the folder and not declared by build.ninja",
                             set(found) - declared)):
            if names:
                raise CannotTell(f"{folder} is not a complete build: {len(names)} object(s) "
                                 f"{what}, the first: {', '.join(sorted(names)[:SHOWN])}")
    named = {}
    for rel, p in sorted(found.items()):
        key = paths.name(rel)
        if key in named:
            raise CannotTell(f"two objects of {folder} have one name to be paired by: {rel}")
        named[key] = p
    return named, len(everything) - len(found)


def shown(key):
    return os.fsdecode(key.replace(b"\0", b""))


def target_of(key):
    match = re.match(r"(?:.*?/)?CMakeFiles/[^/]+\.dir(?=/)", shown(key))
    return match.group() if match else "outside any CMakeFiles/<target>.dir"


def describe(name, left, right):
    symbols, title = name == "\0symbols", name.replace("\0", "")
    if left[0] == "strings" and right[0] == "strings":
        a, b = left[3], right[3]
        if len(a) != len(b):
            return f"section {title}: {len(a)} strings against {len(b)}"
        if a == b:
            return f"section {title}: the same strings, other flags, alignment or element size"
        differing = [i for i in range(len(a)) if a[i] != b[i]]
        first = ", ".join(f"string {i} ({len(a[i])} and {len(b[i])} bytes)"
                          for i in differing[:SHOWN])
        return f"section {title}: {len(differing)} string(s) differ: {first}"
    if symbols:
        only_a = sorted(set(left[1]) - set(right[1]), key=repr)[:SHOWN]
        only_b = sorted(set(right[1]) - set(left[1]), key=repr)[:SHOWN]
        return (f"symbols differ: first only on the left {[s[0] for s in only_a]}, "
                f"first only on the right {[s[0] for s in only_b]}"
                if only_a or only_b else "symbols differ in order")
    return f"section {title} differs"


def compare(a, b, left_paths, right_paths):
    """(problems, only strings differ) between two objects; no problem when they are the same."""
    if os.path.samefile(a, b):
        raise CannotTell(f"both sides are one and the same file: {a}")
    left, right = read_object(a, left_paths), read_object(b, right_paths)
    problems, kinds = [], set()
    if list(left) != list(right):
        problems.append(f"sections differ in name or order: "
                        f"{sorted(n.replace(chr(0), '') for n in set(left) ^ set(right)) or 'same names, other order'}")
        kinds.add("layout")
    for name in left:
        if name in right and left[name] != right[name]:
            problems.append(describe(name, left[name], right[name]))
            kinds.add(left[name][0])
    return problems, kinds == {"strings"}


def parse_path(text):
    left, sep, right = text.partition("=")
    if not sep or not left or not right:
        raise argparse.ArgumentTypeError(f"expected LEFT=RIGHT, got {text!r}")
    pair = []
    for folder in (left, right):
        folder = folder.rstrip("/")
        if not folder.startswith("/") or os.path.normpath(folder) != folder:
            raise argparse.ArgumentTypeError(
                f"expected two absolute folders, without '..' or '//', got {text!r}")
        pair.append(os.fsencode(folder))
    if pair[0] == pair[1]:
        raise argparse.ArgumentTypeError(f"the two folders are the same: {text!r}")
    return tuple(pair)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("left")
    ap.add_argument("right")
    scope = ap.add_mutually_exclusive_group()
    scope.add_argument("--complete", action="store_true",
                       help="the whole build, each folder checked against its own build.ninja")
    scope.add_argument("--under", default="",
                       help="only the objects under this subfolder; the others are counted")
    ap.add_argument("--path", type=parse_path, action="append", default=[],
                    help="LEFT=RIGHT: the folder LEFT of the left build is RIGHT in the right one")
    args = ap.parse_args(argv[1:])
    sys.stdout.reconfigure(errors="backslashreplace")     # a name need not be valid text
    for side in (0, 1):
        folders = [pair[side] for pair in args.path]
        if len(set(folders)) != len(folders):
            ap.error("a folder is declared by two --path on the same side: ambiguous")
    left_paths, right_paths = (Paths([pair[side] for pair in args.path]) for side in (0, 1))
    try:
        left, left_out = objects(args.left, args.under, args.complete, left_paths)
        right, right_out = objects(args.right, args.under, args.complete, right_paths)
        only, pairs = sorted(set(left) ^ set(right)), sorted(set(left) & set(right))
        differing, strings_only = {}, 0
        for key in pairs:
            problems, just_strings = compare(left[key], right[key], left_paths, right_paths)
            if problems:
                differing[key] = problems
                strings_only += just_strings
    except CannotTell as exc:
        print(f"CANNOT TELL: {exc}")
        return 2

    if args.under:
        print(f"scope: only {args.under}; NOT looked at: {left_out} object(s) on the left, "
              f"{right_out} on the right")
    else:
        print("scope: the whole build folder" +
              (", complete by its own build.ninja on both sides" if args.complete else ""))
    targets = {}
    for key in pairs:
        targets[target_of(key)] = targets.get(target_of(key), 0) + 1
    for target, count in sorted(targets.items()):
        print(f"   {count} pair(s) in {target}")
    unjustified = []
    for n in range(len(args.path)):
        counts = [(p.in_strings[n], p.in_names[n]) for p in (left_paths, right_paths)]
        print(f"--path {n + 1}: found in {counts[0][0]} string(s) and {counts[0][1]} object "
              f"name(s) on the left, {counts[1][0]} and {counts[1][1]} on the right")
        if (0, 0) in counts:
            unjustified.append(n + 1)
    for key in pairs:
        if b"\0" in key:
            print(f"paired through a declared folder: {shown(key)}")

    for key in only[:SHOWN]:
        print(f"only {'left' if key in left else 'right'}: {shown(key)}")
    for key in list(differing)[:SHOWN]:
        print(f"differs: {shown(key)}")
        for problem in differing[key][:SHOWN]:
            print(f"   {problem}")
    if only or differing:
        print(f"DIFFERENT: {len(only)} object(s) on one side only, {len(differing)} of "
              f"{len(pairs)} pair(s) differ")
        if differing and strings_only == len(differing):
            print("   every differing pair differs in its strings only: if they are the builds' "
                  "folders, give them with --path LEFT=RIGHT")
        if only:
            print("   objects are paired by name alone. If a name holds the absolute path of a "
                  "source outside the project (the SDK's), give that folder with --path")
        return 1
    if unjustified:
        print(f"CANNOT TELL: nothing in the builds justifies --path "
              f"{', '.join(map(str, unjustified))}: the folder is in no string and no object "
              f"name. Correct it, or leave it out")
        return 2
    print(f"IDENTICAL: {len(pairs)} object(s), the same code, data, relocations and symbols on "
          f"both sides (debug information, .comment and file symbols set aside; "
          f"{len(args.path)} declared path(s))"
          + (f" -- WITHIN {args.under} ONLY" if args.under else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
