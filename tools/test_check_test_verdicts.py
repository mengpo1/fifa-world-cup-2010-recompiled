#!/usr/bin/env python3
"""Tests for tools/check_test_verdicts.py, on synthetic verdict lists.

As with the other checkers, the point is the refusals: every case below takes a list that is
accepted and changes one thing about it.

    python3 tools/test_check_test_verdicts.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_test_verdicts.py"
failures = []

HONEST = [
    ("Passed", "ppc.add 1"),
    ("Passed", "ppc.add 2"),
    ("Passed", "unit.loads the library"),
    ("Passed", "unit.refuses the absent library"),
    ("Failed", "unit.a known upstream failure"),
    ("Skipped", "unit.a test the suite skips itself"),
]
ARGS = ["--require-passed", "unit.loads the library",
        "--require-passed", "unit.refuses the absent library",
        "--expect-skipped", "unit.a test the suite skips itself",
        "--count", "ppc.=2", "--count", "unit.=4"]


def run(lines, args):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "verdicts.txt"
        if lines is not None:
            path.write_text("".join(lines), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--verdicts", str(path), *args],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def text(entries):
    return [f"{verdict}\t{name}\n" for verdict, name in entries]


def case(name, entries, expect_code, args=ARGS, needle=None, raw=None):
    code, out = run(raw if raw is not None else (None if entries is None else text(entries)), args)
    if code != expect_code:
        failures.append(f"{name}: expected exit {expect_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


def replaced(old_name, new):
    return [new if name == old_name else (verdict, name) for verdict, name in HONEST]


def without(old_name):
    return [(verdict, name) for verdict, name in HONEST if name != old_name]


case("an honest list is accepted", HONEST, 0, needle="OK:")

# A required test: absent, skipped, failed.
case("a required test that did not run", without("unit.loads the library"), 1,
     needle="did not run at all")
case("a required test that was skipped",
     replaced("unit.loads the library", ("Skipped", "unit.loads the library")), 1,
     needle="did not pass (Skipped)")
case("a required test that failed",
     replaced("unit.loads the library", ("Failed", "unit.loads the library")), 1,
     needle="did not pass (Failed)")
# Replaced by another test: the totals are unchanged, which is exactly what a count misses.
case("a required test replaced by another, same totals",
     replaced("unit.loads the library", ("Passed", "unit.something else entirely")), 1,
     needle="did not run at all")

# Skipped tests are compared by name, both ways.
case("a skip nobody named",
     replaced("ppc.add 2", ("Skipped", "ppc.add 2")), 1, needle="nobody named it")
case("an expected skip that now passes",
     replaced("unit.a test the suite skips itself", ("Passed", "unit.a test the suite skips itself")),
     1, needle="expected to be skipped was not (Passed)")
case("an expected skip that is gone", without("unit.a test the suite skips itself"), 1,
     needle="expected to be skipped was not (absent)")
case("a different test skipped, same number of skips",
     replaced("unit.a test the suite skips itself", ("Passed", "unit.a test the suite skips itself"))[:-1]
     + [("Skipped", "unit.another one")], 1, needle="nobody named it")
case("no skip named and one present", HONEST, 1,
     args=["--require-passed", "unit.loads the library"], needle="nobody named it")

# Families.
case("a family with one test fewer", without("ppc.add 2"), 1, needle="named 'ppc.*', expected 2")
case("a test in a family nobody counted", HONEST + [("Passed", "bench.speed")], 1,
     needle="belongs to no counted family")

# The list itself.
case("a test listed twice", HONEST + [("Passed", "ppc.add 1")], 1, needle="listed 2 times")
case("an empty list", [], 2, needle="empty")
case("a missing file", None, 2, needle="could not be read")
case("a line that is not a verdict", None, 2, raw=["Passed ppc.add 1\n"], needle="not 'verdict<TAB>name'")
case("an unknown verdict", None, 2, raw=["Maybe\tppc.add 1\n"], needle="unknown verdict")
case("a blank line", None, 2, raw=["Passed\tppc.add 1\n", "\n"], needle="is empty")

# The command line contradicting itself is refused rather than resolved silently.
case("a test both required and expected skipped", HONEST, 1,
     args=ARGS + ["--require-passed", "unit.a test the suite skips itself"],
     needle="both required to pass and expected skipped")
case("a prefix counted twice", HONEST, 1, args=ARGS + ["--count", "ppc.=2"],
     needle="counted twice")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the verdict checker accepts an honest list and refuses every perturbation of it")
