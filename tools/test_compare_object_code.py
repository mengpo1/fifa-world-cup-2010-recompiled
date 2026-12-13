#!/usr/bin/env python3
"""Tests of compare_object_code.py (reserve R-45).

Real objects, compiled here from one source in two folders, with debug information, so that the
two builds differ in their paths exactly as two trees of the port do. Same source, same header,
same flags: IDENTICAL. Then one thing at a time -- a header the source includes, a definition, an
optimisation flag, a constant, an object on one side only -- each must be DIFFERENT. Needs a C
compiler; without one the test fails rather than passing unchecked.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "compare_object_code.py"
failures = []

SOURCE = """#include "sdk.h"
static const int table[4] = {1, 2, 3, SDK_VALUE};
int generated_function(int x) {
#ifdef EXTRA
  x += 7;
#endif
  return table[x & 3] * x + sdk_helper(x);
}
"""
HEADER = "#define SDK_VALUE 4\nint sdk_helper(int);\n"


def run(args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the output does not say '{needle}'\n      {out.strip()}")


def build(cc, folder, source=SOURCE, header=HEADER, flags=(), extra_object=False):
    """A build folder: src/ with the sources, obj/gen/ with the objects, compiled by absolute
    path so the debug information holds the folder's own path."""
    src = folder / "src"
    src.mkdir(parents=True)
    (src / "sdk.h").write_text(header, encoding="utf-8")
    (src / "gen.c").write_text(source, encoding="utf-8")
    names = ["gen"]
    if extra_object:
        (src / "more.c").write_text("int more(void) { return 1; }\n", encoding="utf-8")
        names.append("more")
    obj = folder / "obj" / "gen"
    obj.mkdir(parents=True)
    for name in names:
        r = subprocess.run([cc, "-c", "-g", "-O2", "-ffunction-sections", *flags,
                            "-I", str(src), "-o", str(obj / f"{name}.o"), str(src / f"{name}.c")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            failures.append(f"the fixture does not compile: {r.stderr.strip()}")
    return folder


cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
if not cc:
    failures.append("a C compiler is needed to make the fixtures")
else:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        left = build(cc, root / "tree-one")
        right = build(cc, root / "a-longer-name-for-the-other-tree")
        code, out = run([str(left), str(right)])
        expect("the same source in two folders is identical, its debug paths aside", code, out,
               0, "IDENTICAL: 1 object(s)")
        code, out = run([str(left), str(right), "--under", "obj/gen"])
        expect("--under limits the comparison to a subfolder", code, out, 0, "IDENTICAL")

        header = build(cc, root / "header", header=HEADER.replace("4", "5"))
        code, out = run([str(left), str(header)])
        expect("identical sources over another SDK header are different", code, out, 1,
               "section .rodata")

        define = build(cc, root / "define", flags=("-DEXTRA",))
        code, out = run([str(left), str(define)])
        expect("identical sources under another definition are different", code, out, 1,
               "DIFFERENT")

        optimised = build(cc, root / "optimised", flags=("-O0",))
        code, out = run([str(left), str(optimised)])
        expect("identical sources under another optimisation level are different", code, out, 1,
               "DIFFERENT")

        constant = build(cc, root / "constant", source=SOURCE.replace("{1, 2, 3", "{1, 9, 3"))
        code, out = run([str(left), str(constant)])
        expect("a changed constant is different", code, out, 1, "differs: obj/gen/gen.o")

        more = build(cc, root / "more", extra_object=True)
        code, out = run([str(left), str(more)])
        expect("an object on one side only is different", code, out, 1,
               "only right: obj/gen/more.o")

        empty = root / "empty"
        empty.mkdir()
        code, out = run([str(left), str(empty)])
        expect("a folder without objects cannot be compared", code, out, 2, "no *.o")
        code, out = run([str(left), str(root / "nowhere")])
        expect("a missing folder cannot be compared", code, out, 2, "not a folder")

        foreign = root / "foreign" / "obj" / "gen"
        foreign.mkdir(parents=True)
        (foreign / "gen.o").write_bytes(b"\xcf\xfa\xed\xfe" + bytes(60))   # a Mach-O magic
        code, out = run([str(left), str(root / "foreign")])
        expect("an object that is not ELF64 cannot be compared, never passes", code, out, 2,
               "not an ELF64")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for failure in failures:
        print(f"   {failure}")
    sys.exit(1)
print("OK: objects compare equal across folders only when their code, data and symbols are, and "
      "a header, a definition or a flag that changes them is caught")
