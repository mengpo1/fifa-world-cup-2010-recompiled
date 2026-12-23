#!/usr/bin/env python3
"""Tests of fault_offset_to_address.py (reserve R-42), and the reproducible check that its answer
is what a symboliser needs.

Part one builds ELF headers by hand (ELF64 and ELF32, both byte orders) and checks the
conversion, the refusals and the reading of a saved report.

Part two is the end-to-end example the reserve asks for. A small C program computes the file
offset of one of its own functions exactly as patch 0101's handler computes the PC's -- the
address, minus the start of the /proc/self/maps line holding it, plus that line's file offset --
and prints it in the report's own format. The tool converts it, and addr2line (and
llvm-symbolizer when it is installed) must name that function. The program is built twice: as a
position-independent executable, and as a fixed-address one, where the file offset and the
address differ by 0x400000 and the unconverted offset names nothing. Needs a C compiler and
addr2line (binutils); without them the test fails rather than passing unchecked.
"""

import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "fault_offset_to_address.py"
failures = []


def run(args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the output does not say '{needle}'\n      {out.strip()}")


def fake_elf(path, segments, elf_class=2, big_endian=False):
    """An ELF file with only a header and program headers. segments: (type, flags, offset,
    vaddr, filesz)."""
    end = ">" if big_endian else "<"
    if elf_class == 2:
        phoff, phentsize = 64, 56
        header = bytearray(64)
        struct.pack_into(end + "Q", header, 0x20, phoff)
        struct.pack_into(end + "HH", header, 0x36, phentsize, len(segments))
    else:
        phoff, phentsize = 52, 32
        header = bytearray(52)
        struct.pack_into(end + "I", header, 0x1C, phoff)
        struct.pack_into(end + "HH", header, 0x2A, phentsize, len(segments))
    header[:4] = b"\x7fELF"
    header[4] = elf_class
    header[5] = 2 if big_endian else 1
    table = b""
    for p_type, flags, offset, vaddr, filesz in segments:
        if elf_class == 2:
            table += struct.pack(end + "IIQQQQQQ", p_type, flags, offset, vaddr, vaddr, filesz,
                                 filesz, 0x1000)
        else:
            table += struct.pack(end + "IIIIIIII", p_type, offset, vaddr, vaddr, filesz, filesz,
                                 flags, 0x1000)
    Path(path).write_bytes(bytes(header) + table)
    return path


# A layout like lld's: code at the same offset and address, data shifted by 0x22000.
LAYOUT = [
    (6, 4, 0x40, 0x40, 0x1F8),                    # PT_PHDR: not a load segment
    (1, 4, 0x000000, 0x000000, 0x052800),          # R
    (1, 5, 0x053000, 0x053000, 0x2B0B29),          # R E
    (1, 4, 0x377390, 0x399390, 0x0393AE),          # R, shifted
]

REPORT = (
    "noise before\n"
    "[unclaimed-fault] first unclaimed fault of the process: SIGSEGV read of host "
    "0x0000100000000004 at host pc 0x00007f0000055234 = game file offset 0x00055234 (mapping "
    "0x00007f0000053000-0x00007f0000304000); host sp 0x00007ffc00000000; host tid 7; thread "
    "0xf800002c\n"
    "[unclaimed-fault] host stack above sp: module+0x00053010 0x1122334455667788 "
    "module+0x00380000\n"
)

with tempfile.TemporaryDirectory() as d:
    root = Path(d)

    # ------------------------------------------------------------------ part one: by hand
    elf = fake_elf(root / "lld-like", LAYOUT)
    code, out = run(["--elf", str(elf), "0x55234"])
    expect("an offset in the code segment keeps its value", code, out, 0,
           "0x00055234 -> 0x0000000000055234  (PT_LOAD 2, R E)")
    code, out = run(["--elf", str(elf), "380000"])
    expect("an offset in a shifted segment is moved by p_vaddr - p_offset", code, out, 0,
           "0x00380000 -> 0x00000000003a2000")
    code, out = run(["--elf", str(elf), "0x3c0000"])
    expect("an offset past every segment's file bytes is refused", code, out, 1, "in no segment")
    code, out = run(["--elf", str(elf), "0x52900"])
    expect("an offset in the gap between two segments is refused", code, out, 1, "in no segment")
    code, out = run(["--elf", str(elf), "0x40"])
    expect("an offset is converted through a load segment, never a PT_PHDR", code, out, 0,
           "(PT_LOAD 1, R  )")

    overlap = fake_elf(root / "overlap", [(1, 5, 0x0, 0x400000, 0x2000),
                                          (1, 4, 0x1000, 0x600000, 0x2000)])
    code, out = run(["--elf", str(overlap), "0x1800"])
    expect("an offset in two overlapping segments is refused as ambiguous", code, out, 1,
           "ambiguous")

    fixed = fake_elf(root / "fixed", [(1, 5, 0, 0x400000, 0x2000)])
    code, out = run(["--elf", str(fixed), "0x1234"])
    expect("a fixed-address executable adds its base", code, out, 0, "-> 0x0000000000401234")

    for elf_class, big in ((1, False), (1, True), (2, True)):
        other = fake_elf(root / f"class{elf_class}-{big}", [(1, 5, 0x1000, 0x8201000, 0x2000)],
                         elf_class=elf_class, big_endian=big)
        code, out = run(["--elf", str(other), "0x1800"])
        expect(f"ELF{32 * elf_class} {'big' if big else 'little'}-endian is read", code, out, 0,
               "-> 0x0000000008201800")

    report = root / "stderr.txt"
    report.write_text(REPORT, encoding="utf-8")
    code, out = run(["--elf", str(elf), "--report", str(report)])
    expect("a saved report gives the PC's offset", code, out, 0, "(host pc in game)")
    expect("a saved report gives its stack words", code, out, 0,
           "0x00380000 -> 0x00000000003a2000")
    expect("each answer comes with its symboliser command", code, out, 0,
           f"llvm-symbolizer --obj={elf} 0x55234")
    spaced = root / "spaced.txt"
    spaced.write_text(REPORT.replace("= game file offset", "= my game file offset"),
                      encoding="utf-8")
    code, out = run(["--elf", str(elf), "--report", str(spaced)])
    expect("a module name with a space is read whole", code, out, 0, "(host pc in my game)")
    quiet = root / "quiet.txt"
    quiet.write_text("no fault today\n", encoding="utf-8")
    code, out = run(["--elf", str(elf), "--report", str(quiet)])
    expect("a report without a fault line is refused", code, out, 1, "no [unclaimed-fault]")

    notelf = root / "notelf"
    notelf.write_text("#!/bin/sh\n" * 10, encoding="utf-8")
    code, out = run(["--elf", str(notelf), "0x10"])
    expect("a file that is not ELF cannot be read", code, out, 2, "not an ELF file")
    code, out = run(["--elf", str(root / "nowhere"), "0x10"])
    expect("a missing file cannot be read", code, out, 2, "cannot read")
    code, out = run(["--elf", str(elf)])
    expect("neither offsets nor a report is a usage error", code, out, 2)

    # ------------------------------------------------------------ part two: end to end
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    addr2line = shutil.which("addr2line")
    symbolizer = shutil.which("llvm-symbolizer")
    if not cc or not addr2line:
        failures.append("the end-to-end example needs a C compiler and addr2line (binutils); "
                        f"found cc={cc} addr2line={addr2line}")
    else:
        source = root / "self_offset.c"
        source.write_text(r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* The function whose offset is reported; noinline and used so it keeps its own symbol. */
__attribute__((noinline, used)) int fault_offset_target(int x) { return x * 3 + 1; }

int main(void) {
  /* An address inside the function, as a PC inside it would be. */
  uintptr_t pc = (uintptr_t)&fault_offset_target + 4;
  FILE* maps = fopen("/proc/self/maps", "r");
  if (!maps) return 2;
  char line[512];
  while (fgets(line, sizeof line, maps)) {
    unsigned long start, end, offset;
    char perms[8];
    if (sscanf(line, "%lx-%lx %7s %lx", &start, &end, perms, &offset) != 4) continue;
    if (pc < start || pc >= end) continue;
    /* What patch 0101 computes: pc - mapping start + the mapping's file offset. */
    printf("[unclaimed-fault] first unclaimed fault of the process: SIGSEGV read of host "
           "0x0000000000000000 at host pc 0x%016lx = self file offset 0x%08lx (mapping "
           "0x%016lx-0x%016lx); host sp 0x0; host tid 0; thread 0x00000000\n",
           (unsigned long)pc, (unsigned long)(pc - start + offset), start, end);
    return fault_offset_target(0) == 1 ? 0 : 3;
  }
  return 4;
}
""", encoding="utf-8")
        for label, flags in (("position-independent", ["-fPIE", "-pie"]),
                             ("fixed-address", ["-fno-pie", "-no-pie"])):
            binary = root / f"self_offset_{label}"
            build = subprocess.run([cc, "-O1", "-g", *flags, "-o", str(binary), str(source)],
                                   capture_output=True, text=True)
            if build.returncode != 0:
                failures.append(f"{label}: the example does not build\n      {build.stderr.strip()}")
                continue
            ran = subprocess.run([str(binary)], capture_output=True, text=True)
            if ran.returncode != 0:
                failures.append(f"{label}: the example exited {ran.returncode}")
                continue
            saved = root / f"stderr_{label}.txt"
            saved.write_text(ran.stdout, encoding="utf-8")
            code, out = run(["--elf", str(binary), "--report", str(saved)])
            expect(f"{label}: the example's report is converted", code, out, 0, "-> 0x")
            if code != 0:
                continue
            address = out.split("-> ")[1].split()[0]
            offset = out.split()[0]
            named = subprocess.run([addr2line, "-f", "-e", str(binary), address],
                                   capture_output=True, text=True).stdout
            if "fault_offset_target" not in named:
                failures.append(f"{label}: addr2line names {named.split()[:1]} at {address}, "
                                "not fault_offset_target")
            if symbolizer:
                named = subprocess.run([symbolizer, f"--obj={binary}", address],
                                       capture_output=True, text=True).stdout
                if "fault_offset_target" not in named:
                    failures.append(f"{label}: llvm-symbolizer names {named.split()[:1]} at "
                                    f"{address}, not fault_offset_target")
            if label == "fixed-address":
                # The point of the reserve: here the raw offset is not the address.
                if int(offset, 16) == int(address, 16):
                    failures.append("fixed-address: the offset equals the address, so the "
                                    "example shows nothing")
                naive = subprocess.run([addr2line, "-f", "-e", str(binary), offset],
                                       capture_output=True, text=True).stdout
                if "fault_offset_target" in naive:
                    failures.append("fixed-address: the raw offset also names the function, so "
                                    "the example shows nothing")
        print(f"end to end: checked with addr2line{' and llvm-symbolizer' if symbolizer else ''}"
              f"{'' if symbolizer else ' (llvm-symbolizer is not installed here)'}")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for failure in failures:
        print(f"   {failure}")
    sys.exit(1)
print("OK: file offsets become the addresses a symboliser needs, and the example names its "
      "function only through the conversion")
