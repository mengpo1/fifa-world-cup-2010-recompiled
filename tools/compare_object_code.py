#!/usr/bin/env python3
"""Compares the code and data of the object files of two builds, the debug information excepted.

tools/compare_generated_trees.py proves that two trees of generated SOURCE are the same. That is
not the same thing as the same compiled code (reserve R-45): the objects also depend on the
compiler, its flags, the definitions and on every header the sources include -- the SDK's
installed headers among them, through the precompiled header. This tool answers the second
question, for two build folders of the port built from identical generated sources:

    compare_object_code.py BUILD_A BUILD_B [--under SUBFOLDER]

It pairs the *.o files of the two folders by their path relative to each (optionally only those
under SUBFOLDER, e.g. the generated code's target), and for each pair compares, section by
section, everything the linker takes into the program:

  * every section's bytes -- .text*, .rodata*, .data*, .bss* sizes, .init_array, .rela.* and the
    rest -- by name and in order;
  * the symbol table entry by entry: name, value, size, type, binding, visibility and section.

What is set aside, because it holds the build's own paths or the compiler's identity rather than
code: the .debug* sections and their relocations (.rela.debug*/.rel.debug*), .comment, the raw
.strtab (names are compared through the symbols), and STT_FILE symbols (the source file's name as
the build spelt it). Two trees in different folders therefore compare equal when their code is.

Verdicts, as the exit status:
  0  IDENTICAL      every object is on both sides, and every pair is the same, debug info excepted
  1  DIFFERENT      an object is on one side only, or a pair differs: the differing sections and
                    symbols are listed for the first few
  2  cannot tell    a folder is unreadable, holds no object, or an object is not ELF64 little-endian

ELF64 little-endian only (x86_64 and aarch64 Linux, the builds this project compares). A Mach-O
(macOS) or COFF (Windows) object is "cannot tell", never "identical".
"""

import argparse
import hashlib
import struct
import sys
from pathlib import Path

SET_ASIDE_PREFIXES = (".debug", ".rela.debug", ".rel.debug", ".zdebug")
SET_ASIDE_NAMES = {".comment", ".strtab"}
SHT_SYMTAB, SHT_NOBITS = 2, 8
STT_FILE = 4
SHOWN = 5


class CannotTell(Exception):
    pass


def read_object(path):
    """{section name (numbered if repeated): digest} and the list of symbols, from an ELF64 LE
    relocatable or other ELF64 LE file."""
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

        sections, symbols, seen = {}, [], {}
        names = [cstr(names_at + h[0]) for h in headers]
        for index, (h, name) in enumerate(zip(headers, names)):
            sh_type, sh_flags, sh_offset, sh_size, sh_link, sh_entsize = (h[1], h[2], h[4], h[5],
                                                                          h[6], h[9])
            if index == 0:
                continue
            if name.startswith(SET_ASIDE_PREFIXES) or name in SET_ASIDE_NAMES:
                continue
            if sh_type == SHT_SYMTAB:
                strtab = headers[sh_link][4]
                for at in range(sh_offset, sh_offset + sh_size, sh_entsize or 24):
                    st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from(
                        "<IBBHQQ", data, at)
                    if st_info & 0xF == STT_FILE:
                        continue
                    section = names[st_shndx] if 0 < st_shndx < len(names) else st_shndx
                    symbols.append((cstr(strtab + st_name), st_value, st_size, st_info, st_other,
                                    section))
                continue
            body = b"" if sh_type == SHT_NOBITS else data[sh_offset:sh_offset + sh_size]
            digest = hashlib.sha256(struct.pack("<IQQ", sh_type, sh_flags, sh_size) + body)
            seen[name] = seen.get(name, 0) + 1
            key = name if seen[name] == 1 else f"{name}#{seen[name]}"
            sections[key] = digest.hexdigest()
    except (struct.error, IndexError, ValueError) as exc:
        raise CannotTell(f"{path}: malformed ELF: {exc}") from exc
    return sections, symbols


def objects(folder, under):
    root = Path(folder)
    if not root.is_dir():
        raise CannotTell(f"not a folder: {folder}")
    base = root / under if under else root
    found = {str(p.relative_to(root)): p for p in base.rglob("*.o") if p.is_file()}
    if not found:
        raise CannotTell(f"no *.o under {base}")
    return found


def compare(a, b):
    """A list of differences between two objects, empty when they are the same."""
    sections_a, symbols_a = read_object(a)
    sections_b, symbols_b = read_object(b)
    problems = []
    if list(sections_a) != list(sections_b):
        problems.append(f"sections differ in name or order: "
                        f"{sorted(set(sections_a) ^ set(sections_b)) or 'same names, other order'}")
    for name in sections_a:
        if name in sections_b and sections_a[name] != sections_b[name]:
            problems.append(f"section {name} differs")
    if symbols_a != symbols_b:
        only_a = sorted(set(symbols_a) - set(symbols_b))[:SHOWN]
        only_b = sorted(set(symbols_b) - set(symbols_a))[:SHOWN]
        problems.append(f"symbols differ: first only on the left {only_a}, "
                        f"first only on the right {only_b}"
                        if only_a or only_b else "symbols differ in order")
    return problems


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("left")
    ap.add_argument("right")
    ap.add_argument("--under", default="", help="compare only the objects under this subfolder")
    args = ap.parse_args(argv[1:])
    try:
        left, right = objects(args.left, args.under), objects(args.right, args.under)
        only = sorted(set(left) ^ set(right))
        differing = {}
        for rel in sorted(set(left) & set(right)):
            problems = compare(left[rel], right[rel])
            if problems:
                differing[rel] = problems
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
              "pair(s) differ")
        return 1
    print(f"IDENTICAL: {both} object(s), the same code, data, relocations and symbols on both "
          "sides (debug information, .comment and file symbols set aside)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
