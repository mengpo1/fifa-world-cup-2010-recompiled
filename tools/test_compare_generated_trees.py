#!/usr/bin/env python3
"""Tests for tools/compare_generated_trees.py, on synthetic trees.

Each of the four verdicts is reached by its own cases, and the cases that must NOT be called
"the same functions" are checked harder than the one that may: a body that differs, a function on
one side only, a file that differs where no function moved.

    python3 tools/test_compare_generated_trees.py
"""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "compare_generated_trees.py"
failures = []


def function(name, body=None):
    return f"DEFINE_REX_FUNC({name}) {{\n    // {body or name}\n    ctx.r3.u64 = 0;\n}}\n\n"


def source(index, *names, bodies=None):
    text = f'#include "fifawc10_funcs.{index}.h"\n\n'
    return text + "".join(function(n, (bodies or {}).get(n)) for n in names)


def header(*names):
    return "".join(f"DECLARE_REX_FUNC({n});\n" for n in names)


def base():
    return {
        "rexglue.cmake": "# top level\n",
        "default/fifawc10_recomp.0.cpp": source(0, "a1", "a2"),
        "default/fifawc10_init.cpp": "// no function here\nvoid init();\n",
        "default/module_registry.cpp": "// registry\n",
        "default/codegen.stamp": "run 1\n",
        "default/codegen.build.stamp": "aaaa\nbbbb\n",
        "default/codegen.d": "stamp: /first/pc/manifest.toml\n",
        "fifadllzf/fifawc10_recomp.0.cpp": source(0, "f1", "f2", "f3"),
        "fifadllzf/fifawc10_recomp.1.cpp": source(1, "f4", "f5"),
        "fifadllzf/fifawc10_funcs.0.h": header("f1", "f2", "f3"),
        "fifadllzf/fifawc10_funcs.1.h": header("f4", "f5"),
        "fifadllzf/codegen.partition.json": '{"f1": 0, "f2": 0, "f3": 0, "f4": 1, "f5": 1}\n',
        "fifadllzf/codegen.stamp": "run 1\n",
        "fifadllzf/sources.cmake": "set(SOURCES recomp.0 recomp.1)\n",
    }


def redistributed(tree):
    """f3 goes from file 0 to file 1: the same functions, the same bodies, another distribution."""
    tree = dict(tree)
    tree["fifadllzf/fifawc10_recomp.0.cpp"] = source(0, "f1", "f2")
    tree["fifadllzf/fifawc10_recomp.1.cpp"] = source(1, "f3", "f4", "f5")
    tree["fifadllzf/fifawc10_funcs.0.h"] = header("f1", "f2")
    tree["fifadllzf/fifawc10_funcs.1.h"] = header("f3", "f4", "f5")
    tree["fifadllzf/codegen.partition.json"] = '{"f1": 0, "f2": 0, "f3": 1, "f4": 1, "f5": 1}\n'
    return tree


def write(root, tree):
    if root.exists():
        shutil.rmtree(root)
    for rel, text in tree.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return root


def snapshot(*roots):
    h = hashlib.sha256()
    for root in roots:
        for folder, subs, names in os.walk(root):
            subs.sort()
            h.update(repr(sorted(subs)).encode())
            for name in sorted(names):
                path = os.path.join(folder, name)
                stat = os.stat(path)
                h.update(repr((path, stat.st_mtime_ns, stat.st_size, stat.st_mode)).encode())
                h.update(open(path, "rb").read())
    return h.hexdigest()


def run(first, second, *args):
    r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(first), str(second), *args],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, result, want_code, *needles, absent=()):
    code, out = result
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      "
                        + out.strip().replace("\n", "\n      "))
        return
    for needle in needles:
        if needle not in out:
            failures.append(f"{name}: the output does not say '{needle}'\n      "
                            + out.strip().replace("\n", "\n      "))
    for needle in absent:
        if needle in out:
            failures.append(f"{name}: the output says '{needle}' and should not")


with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()
    first = write(root / "one" / "generated", base())

    # ---- 0: identical
    second = write(root / "two" / "generated", base())
    before = snapshot(first, second)
    expect("two identical trees", run(first, second), 0,
           "VERDICT: IDENTICAL -- 10 file(s), the same on both sides",
           "4 bookkeeping file(s) set aside, of which 0 differ",
           "default: 2 function(s) in the first, 2 in the second",
           "fifadllzf: 5 function(s) in the first, 5 in the second",
           absent=("differs",))
    if snapshot(first, second) != before:
        failures.append("comparing two trees changed one of them")
    if sorted(os.listdir(root)) != ["one", "two"] or (SCRIPT.parent / "__pycache__" / "x").exists():
        failures.append("the comparison left something behind")

    tree = base()
    tree["default/codegen.stamp"] = "run 2\n"
    tree["default/codegen.build.stamp"] = "cccc\ndddd\n"
    tree["default/codegen.d"] = "stamp: /second/somewhere/else/pc/manifest.toml\n"
    tree["fifadllzf/codegen.stamp"] = "run 2\n"
    second = write(root / "two" / "generated", tree)
    expect("two trees that differ in their bookkeeping only", run(first, second), 0,
           "VERDICT: IDENTICAL", "4 bookkeeping file(s) set aside, of which 4 differ",
           "codegen.d: the dependency list of that run", "codegen.build.stamp: a digest of the run",
           "default/codegen.build.stamp, default/codegen.d, default/codegen.stamp",
           absent=("differs   ",))
    # Three names, four files: the bookkeeping is counted by file.
    expect("the bookkeeping is counted by file", run(first, second), 0,
           "set aside 4 bookkeeping file(s), by name; 4 differ")

    # ---- 3: the same functions, another distribution
    second = write(root / "two" / "generated", redistributed(base()))
    expect("one function moved to another file", run(first, second), 3,
           "VERDICT: SAME FUNCTIONS, ANOTHER DISTRIBUTION -- the same 7 function(s), every body "
           "identical; 1 of them are in another file",
           "5 file(s) differ in the folder(s) where functions moved",
           "3 of them hold no function and were NOT analysed",
           "fifadllzf/fifawc10_funcs.N.h x2", "fifadllzf/codegen.partition.json",
           "ok        default: 3 file(s), all identical",
           "differs   fifadllzf: 6 file(s); 5 differ, 0 only in the first, 0 only in the second",
           "0 with another body; 1 in another file",
           absent=("another body:", "only in the first:"))

    tree = redistributed(base())
    del tree["fifadllzf/fifawc10_recomp.1.cpp"]
    tree["fifadllzf/fifawc10_recomp.1.cpp"] = source(1, "f4", "f5")
    tree["fifadllzf/fifawc10_recomp.2.cpp"] = source(2, "f3")
    second = write(root / "two" / "generated", tree)
    expect("a distribution over one file more", run(first, second), 3,
           "SAME FUNCTIONS, ANOTHER DISTRIBUTION", "1 only in the second",
           "only in the second: fifadllzf/fifawc10_recomp.2.cpp")

    tree = redistributed(base())
    tree["fifadllzf/fifawc10_recomp.0.cpp"] = source(0, "f2", "f1")
    tree["default/fifawc10_recomp.0.cpp"] = source(0, "a1", "a2")
    second = write(root / "two" / "generated", tree)
    first_reordered = write(root / "one" / "generated", {
        **base(), "fifadllzf/fifawc10_recomp.0.cpp": source(0, "f1", "f2", "f3")})
    expect("a file whose functions are in another order beside a move", run(first_reordered, second), 3,
           "SAME FUNCTIONS, ANOTHER DISTRIBUTION")
    first = write(root / "one" / "generated", base())

    tree = base()
    tree["fifadllzf/fifawc10_recomp.0.cpp"] = source(0, "f1", "f2", "f3").replace(
        '#include "fifawc10_funcs.0.h"', '#include "fifawc10_funcs.0.h"\n#include "other.h"')
    tree["fifadllzf/fifawc10_recomp.1.cpp"] = source(1, "f4", "f5")
    moved = redistributed(tree)
    moved["fifadllzf/fifawc10_recomp.2.cpp"] = source(2, "f9")
    first_extra = write(root / "one" / "generated", {**base(), "fifadllzf/fifawc10_recomp.2.cpp": source(2, "f9")})
    moved["fifadllzf/fifawc10_recomp.2.cpp"] = source(2, "f9").replace("#include", "// note\n#include")
    second = write(root / "two" / "generated", moved)
    expect("a file that differs before its first function, beside a move", run(first_extra, second), 3,
           "1 hold the same functions on both sides and differ outside them or in their order, "
           "NOT analysed (fifadllzf/fifawc10_recomp.N.cpp)")
    first = write(root / "one" / "generated", base())

    # ---- 1: different
    tree = redistributed(base())
    tree["fifadllzf/fifawc10_recomp.1.cpp"] = source(1, "f3", "f4", "f5", bodies={"f5": "something else"})
    second = write(root / "two" / "generated", tree)
    expect("a body that differs, beside a move", run(first, second), 1,
           "VERDICT: DIFFERENT -- 0 function(s) only in the first, 0 only in the second, 1 with "
           "another body", "another body: fifadllzf:f5",
           absent=("SAME FUNCTIONS",))

    tree = base()
    tree["fifadllzf/fifawc10_recomp.0.cpp"] = source(0, "f1", "f3")
    second = write(root / "two" / "generated", tree)
    expect("a function on one side only", run(first, second), 1,
           "VERDICT: DIFFERENT -- 1 function(s) only in the first, 0 only in the second",
           "only in the first: fifadllzf:f2")
    expect("the same, the other way round", run(second, first), 1,
           "0 function(s) only in the first, 1 only in the second", "only in the second: fifadllzf:f2")

    tree = base()
    tree["default/fifawc10_init.cpp"] = "// no function here\nvoid init(int);\n"
    second = write(root / "two" / "generated", tree)
    expect("a file without functions that differs, nothing moved", run(first, second), 1,
           "VERDICT: DIFFERENT -- 1 file(s) differ where no function moved: default/fifawc10_init.cpp")

    tree = redistributed(base())
    tree["default/module_registry.cpp"] = "// another registry\n"
    second = write(root / "two" / "generated", tree)
    expect("a move in one folder and a difference in another", run(first, second), 1,
           "1 file(s) differ where no function moved: default/module_registry.cpp",
           absent=("SAME FUNCTIONS",))

    tree = redistributed(base())
    tree["rexglue.cmake"] = "# another top level\n"
    second = write(root / "two" / "generated", tree)
    expect("a move and a difference at the top level", run(first, second), 1,
           "differ where no function moved: rexglue.cmake")

    tree = base()
    tree["default/extra.h"] = "// only here\n"
    second = write(root / "two" / "generated", tree)
    expect("a file on one side only, nothing moved", run(first, second), 1,
           "only in the second: default/extra.h", "1 file(s) differ where no function moved")

    tree = base()
    tree["fifadllzf/codegen.partition.json"] = '{"f1": 1}\n'
    second = write(root / "two" / "generated", tree)
    expect("the partition file alone differs: it is not set aside", run(first, second), 1,
           "differ where no function moved: fifadllzf/codegen.partition.json")

    tree = base()
    del tree["fifadllzf/fifawc10_recomp.0.cpp"], tree["fifadllzf/fifawc10_recomp.1.cpp"]
    tree["fifadllzf/notes.txt"] = "x\n"
    del tree["default/fifawc10_recomp.0.cpp"]
    one = write(root / "plain-one", tree)
    two = write(root / "plain-two", {**tree, "fifadllzf/notes.txt": "y\n"})
    expect("trees in which no function is recognised", run(one, two), 1,
           "no function definition was recognised", "VERDICT: DIFFERENT")

    tree = base()
    tree["default/fifawc10_recomp.0.cpp"] = source(0, "a1", "a2").replace(
        "DEFINE_REX_FUNC(a2)", "// DEFINE_REX_FUNC(a2)")
    second = write(root / "two" / "generated", tree)
    expect("a marker that does not begin its line is not a function", run(first, second), 1,
           "default: 2 function(s) in the first, 1 in the second")

    # ---- 2: cannot compare
    tree = base()
    tree["fifadllzf/fifawc10_recomp.1.cpp"] = source(1, "f4", "f5", "f1")
    second = write(root / "two" / "generated", tree)
    expect("a function defined twice", run(first, second), 2,
           "VERDICT: CANNOT COMPARE -- 1 function(s) are defined twice", "f1 (in fifadllzf/")
    second = write(root / "two" / "generated", base())
    expect("a folder that does not exist", run(first, root / "nowhere"), 2, "is not a folder")
    expect("a file given as a folder", run(first, first / "rexglue.cmake"), 2, "is not a folder")
    expect("the same folder twice", run(first, first), 2, "the two folders are the same")
    expect("a folder and one inside it", run(first, first / "default"), 2, "one is inside the other")
    os.symlink(first, root / "alias")
    expect("the same folder under another name", run(first, root / "alias"), 2,
           "the two folders are the same")
    os.symlink("fifawc10_init.cpp", second / "default" / "linked.cpp")
    expect("a link where a file should be", run(first, second), 2, "is not a regular file")
    os.remove(second / "default" / "linked.cpp")
    os.symlink("default", second / "linked")
    expect("a link where a folder should be", run(first, second), 2, "is a link, not a folder")
    os.remove(second / "linked")
    empty = root / "empty"
    empty.mkdir()
    expect("a tree with no file", run(first, empty), 2, "holds no file at all")

    # ---- the list is cut where asked, and the count is given
    tree = base()
    for i in range(6):
        tree[f"default/extra{i}.h"] = "// only here\n"
    second = write(root / "two" / "generated", tree)
    expect("a long list is cut and counted", run(first, second, "--list", "2"), 1,
           "default/extra0.h, default/extra1.h, ... (6 in all)", absent=("default/extra2.h",))

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: identical trees, bookkeeping set aside by name, the same functions in another "
      "distribution, and every way of being different or impossible to compare are each given "
      "their own verdict, and nothing is written")
