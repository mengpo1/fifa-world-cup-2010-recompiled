#!/usr/bin/env python3
"""Tests for tools/check_ctest.py, on synthetic records.

The point of the checker is to refuse, so each case below perturbs one thing about a run
that would otherwise pass and requires the checker to notice. A checker that only ever
accepts is indistinguishable from no checker at all.

    python3 tools/test_check_ctest.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_ctest.py"
failures = []

NAMES = [f"unit.case {i}" for i in range(1, 11)]          # 10 tests
FAILING = ["unit.case 3", "unit.case 7"]                   # 2 fail
SKIPPED = ["unit.case 9"]                                  # 1 skipped, so 7 pass


def write_records(root, names=NAMES, failing=FAILING, skipped=SKIPPED, declared=None):
    declared = declared if declared is not None else len(names)
    log = root / "ctest.log"
    lines = []
    for i, name in enumerate(names, start=1):
        verdict = "Failed" if name in failing else "Skipped" if name in skipped else "Passed"
        lines.append(f"\t{i}/{declared} Test  #{i}: {name} ....................   {verdict}    0.01 sec\n")
    log.write_text("".join(lines))

    junit = root / "ctest-junit.xml"
    cases = []
    for name in names:
        if name in failing:
            cases.append(f'<testcase name="{name}"><failure message="x"/></testcase>')
        elif name in skipped:
            cases.append(f'<testcase name="{name}"><skipped/></testcase>')
        else:
            cases.append(f'<testcase name="{name}"/>')
    junit.write_text(
        f'<?xml version="1.0"?><testsuite tests="{len(names)}" failures="{len(failing)}" '
        f'errors="0" skipped="{len(skipped)}">{"".join(cases)}</testsuite>')
    return log, junit


def run(root, *, total=10, passed=7, skipped=1, expect=FAILING, exit_code=8):
    log, junit = root / "ctest.log", root / "ctest-junit.xml"
    cmd = [sys.executable, str(SCRIPT), "--junit", str(junit), "--log", str(log),
           "--exit-code", str(exit_code), "--total", str(total), "--passed", str(passed),
           "--skipped", str(skipped)]
    for name in expect:
        cmd += ["--expect-failure", name]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def case(name, setup, expect_code, **kwargs):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        setup(root)
        code, out = run(root, **kwargs)
        if code != expect_code:
            failures.append(f"{name}: expected exit {expect_code}, got {code}\n      {out.strip()}")


# The honest run passes.
case("a run that matches is accepted", lambda r: write_records(r), 0)

# Each perturbation must be refused.
case("a missing test result", lambda r: write_records(r, names=NAMES[:-1], skipped=[]), 1,
     total=10, passed=7, skipped=1)
case("the log declaring a different total", lambda r: write_records(r, declared=99), 1)
case("one more failure than expected",
     lambda r: write_records(r, failing=FAILING + ["unit.case 5"]), 1)
case("one fewer failure than expected", lambda r: write_records(r, failing=FAILING[:1]), 1)
case("a different test failing",
     lambda r: write_records(r, failing=["unit.case 3", "unit.case 8"]), 1)
case("a wrong passed count", lambda r: write_records(r), 1, passed=8)
case("a wrong skipped count", lambda r: write_records(r), 1, skipped=0)
case("figures that do not add up", lambda r: write_records(r), 1, total=11)
case("ctest returning 0 while failures were expected", lambda r: write_records(r), 1, exit_code=0)
case("ctest returning nonzero while none were expected",
     lambda r: write_records(r, failing=[]), 1, passed=9, expect=[], exit_code=8)
case("no failure expected and none seen",
     lambda r: write_records(r, failing=[]), 0, passed=9, expect=[], exit_code=0)


# A JUnit report that disagrees with the log must be refused.
def junit_disagrees(root):
    write_records(root)
    j = root / "ctest-junit.xml"
    j.write_text(j.read_text().replace('failures="2"', 'failures="1"'))


case("the JUnit report disagreeing with the log", junit_disagrees, 1)


# An unreadable record is an error, not a pass.
def missing_junit(root):
    write_records(root)
    (root / "ctest-junit.xml").unlink()


case("a missing JUnit report", missing_junit, 2)

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the checker accepts an honest run and refuses every perturbation of it")
