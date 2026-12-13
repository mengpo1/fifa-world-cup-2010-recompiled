#!/usr/bin/env python3
"""Turns the file offsets of an unclaimed-fault report into addresses a symboliser understands.

Patch 0101 of the A-candidate reports the faulting host PC as `<module> file offset 0x<N>`, and
host stack words that fall in the same mapping as `module+0x<N>`. Both are offsets into the ELF
FILE (pc - mapping start + the mapping's file offset, from /proc/self/maps), which is what a
process can compute safely inside a signal handler. llvm-symbolizer and addr2line take something
else: a virtual address as the linker laid the file out (reserve R-42). The two differ by the
p_vaddr - p_offset of the PT_LOAD segment that holds the offset:

    address = file_offset - p_offset + p_vaddr

They are equal in some segments of some files (often the code of a position-independent
executable linked by GNU ld) and not in others (a non-PIE executable, where p_vaddr starts at
0x400000; the later segments of files linked by lld), so the offset must never be passed to a
symboliser as it is.

    fault_offset_to_address.py --elf MODULE 0x5234 [0x5800 ...]
    fault_offset_to_address.py --elf MODULE --report STDERR_FILE

The first form converts each offset. The second reads the `[unclaimed-fault]` lines of a saved
stderr (or log) and converts the PC's offset and every `module+` stack word. Each answer is
printed with the command that symbolises it:

    0x00005234 -> 0x0000000000405234  (PT_LOAD 1, R E)  llvm-symbolizer --obj=MODULE 0x405234

MODULE must be the very file the process mapped -- the same build, not a rebuild -- and an
offset is converted only through a segment the file has bytes for (p_offset <= offset <
p_offset + p_filesz). The tool reads the ELF header and program headers itself (ELF32 and
ELF64, either byte order); it needs nothing installed, and runs no symboliser.

Exit 0 when every offset was converted, 1 when one lies in no PT_LOAD segment of the file, or in
two overlapping ones that give different addresses (or a report names no offset), 2 when the file
is not a readable ELF file.
"""

import argparse
import re
import struct
import sys
from pathlib import Path

PT_LOAD = 1
PF_X, PF_W, PF_R = 1, 2, 4

PC_OFFSET = re.compile(r"\[unclaimed-fault\] first unclaimed fault.* at host pc 0x[0-9A-Fa-f]+ = "
                       r"(.+?) file offset 0x([0-9A-Fa-f]+)")
STACK_WORD = re.compile(r"module\+0x([0-9A-Fa-f]+)")


class NotElf(Exception):
    pass


def load_segments(path):
    """The PT_LOAD segments of an ELF file: (index, p_offset, p_vaddr, p_filesz, p_flags)."""
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise NotElf(f"cannot read {path}: {exc}") from exc
    if len(data) < 52 or data[:4] != b"\x7fELF":
        raise NotElf(f"{path} is not an ELF file")
    elf_class, byte_order = data[4], data[5]
    if elf_class not in (1, 2) or byte_order not in (1, 2):
        raise NotElf(f"{path}: unknown ELF class {elf_class} or byte order {byte_order}")
    end = "<" if byte_order == 1 else ">"
    try:
        if elf_class == 2:
            phoff, = struct.unpack_from(end + "Q", data, 0x20)
            phentsize, phnum = struct.unpack_from(end + "HH", data, 0x36)
            layout, need = end + "IIQQQQQQ", 56
        else:
            phoff, = struct.unpack_from(end + "I", data, 0x1C)
            phentsize, phnum = struct.unpack_from(end + "HH", data, 0x2A)
            layout, need = end + "IIIIIIII", 32
        if phnum and phentsize < need:
            raise NotElf(f"{path}: program header entries of {phentsize} bytes, expected {need}")
        segments = []
        for i in range(phnum):
            fields = struct.unpack_from(layout, data, phoff + i * phentsize)
            if elf_class == 2:
                p_type, p_flags, p_offset, p_vaddr, _, p_filesz, _, _ = fields
            else:
                p_type, p_offset, p_vaddr, _, p_filesz, _, p_flags, _ = fields
            if p_type == PT_LOAD:
                segments.append((i, p_offset, p_vaddr, p_filesz, p_flags))
    except struct.error as exc:
        raise NotElf(f"{path}: truncated program headers: {exc}") from exc
    return segments


def flags_text(flags):
    return "".join(c if flags & bit else " " for c, bit in (("R", PF_R), ("W", PF_W), ("E", PF_X)))


def to_address(segments, offset):
    """[(address, segment)] for a file offset: one when the file is well formed, none when no
    segment has bytes there, several when segments overlap in the file (then it is ambiguous)."""
    return [(offset - p_offset + p_vaddr, segment)
            for segment in segments
            for _, p_offset, p_vaddr, p_filesz, _ in [segment]
            if p_offset <= offset < p_offset + p_filesz]


def offsets_from_report(text):
    """[(label, offset)] from the [unclaimed-fault] lines of a saved stderr or log."""
    found = []
    for line in text.splitlines():
        m = PC_OFFSET.search(line)
        if m:
            found.append((f"host pc in {m.group(1)}", int(m.group(2), 16)))
        elif "[unclaimed-fault] host stack above sp:" in line:
            for i, word in enumerate(STACK_WORD.findall(line)):
                found.append((f"stack word {i}", int(word, 16)))
    return found


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--elf", required=True, help="the module the report names, as it was mapped")
    ap.add_argument("--report", help="a saved stderr or log holding [unclaimed-fault] lines")
    ap.add_argument("offsets", nargs="*", help="file offsets, hexadecimal (0x optional)")
    args = ap.parse_args(argv[1:])
    if bool(args.report) == bool(args.offsets):
        ap.error("give either offsets or --report, not both and not neither")

    try:
        segments = load_segments(args.elf)
    except NotElf as exc:
        print(f"ERROR: {exc}")
        return 2
    if args.report:
        try:
            text = Path(args.report).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"ERROR: cannot read {args.report}: {exc}")
            return 2
        wanted = offsets_from_report(text)
        if not wanted:
            print(f"REFUSED: {args.report} has no [unclaimed-fault] file offset")
            return 1
    else:
        try:
            wanted = [(f"offset {i}", int(o, 16)) for i, o in enumerate(args.offsets)]
        except ValueError as exc:
            ap.error(f"not a hexadecimal offset: {exc}")

    missing = ambiguous = 0
    for label, offset in wanted:
        hits = to_address(segments, offset)
        if not hits:
            missing += 1
            print(f"0x{offset:08x} -> none: in no PT_LOAD segment of {args.elf} ({label})")
            continue
        if len({address for address, _ in hits}) > 1:
            ambiguous += 1
            print(f"0x{offset:08x} -> ambiguous: in {len(hits)} overlapping PT_LOAD segments, at "
                  f"{', '.join(f'0x{a:x}' for a, _ in hits)} ({label})")
            continue
        address, (index, _, _, _, flags) = hits[0]
        print(f"0x{offset:08x} -> 0x{address:016x}  (PT_LOAD {index}, {flags_text(flags)})  "
              f"llvm-symbolizer --obj={args.elf} 0x{address:x}   ({label})")
    if missing or ambiguous:
        print(f"REFUSED: {missing} offset(s) in no segment, {ambiguous} ambiguous: is this the "
              "file the process mapped?")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
