#!/usr/bin/env python3
"""Tests for tools/check_ctest_runs.py, on synthetic records.

As for check_ctest.py, the point is to refuse: each case perturbs one thing about a run that
would otherwise pass. The cases specific to this checker are the shared names: a run where two
tests share a name must pass when that is declared and be refused in every other way.

    python3 tools/test_check_ctest_runs.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_ctest_runs.py"
failures = []

SHARED = "unit.shared name"
# (name, verdict) in ctest order: 8 tests, one name held twice, 1 failure, 1 skip.
RUN = [
    ("unit.case 1", "Passed"),
    (SHARED, "Passed"),
    ("unit.case 3", "Failed"),
    ("unit.case 4", "Passed"),
    (SHARED, "Passed"),
    ("unit.case 6", "Skipped"),
    ("ppc.case 7", "Passed"),
    ("ppc.case 8", "Passed"),
]


def write(root, log_run=RUN, junit_run=RUN, declared=None, junit_declared=None):
    declared = declared if declared is not None else len(log_run)
    lines = [f"\t{i}/{declared} Test  #{i}: {n} ....................   "
             f"{'***Failed' if v == 'Failed' else v}    0.01 sec\n"
             for i, (n, v) in enumerate(log_run, start=1)]
    (root / "ctest.log").write_text("".join(lines), encoding="utf-8")
    cases = []
    for n, v in junit_run:
        inner = '<failure message="x"/>' if v == "Failed" else "<skipped/>" if v == "Skipped" else ""
        cases.append(f'<testcase name="{n}">{inner}</testcase>')
    total = junit_declared if junit_declared is not None else len(junit_run)
    fails = sum(v == "Failed" for _, v in junit_run)
    skips = sum(v == "Skipped" for _, v in junit_run)
    (root / "junit.xml").write_text(
        f'<testsuite tests="{total}" failures="{fails}" skipped="{skips}" errors="0">'
        + "".join(cases) + "</testsuite>", encoding="utf-8")


def run(root, *extra, exit_code=8, total=8, passed=6, skipped=1,
        failing=("unit.case 3",), shared=(f"{SHARED}=2",), verdicts=None):
    args = [sys.executable, str(SCRIPT), "--junit", str(root / "junit.xml"),
            "--log", str(root / "ctest.log"), "--exit-code", str(exit_code),
            "--total", str(total), "--passed", str(passed), "--skipped", str(skipped)]
    for f in failing:
        args += ["--expect-failure", f]
    for s in shared:
        args += ["--shared-name", s]
    if verdicts:
        args += ["--emit-verdicts", str(verdicts)]
    r = subprocess.run(args + list(extra), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def case(name, want, needle=None, **kw):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        write(root, **{k: kw.pop(k) for k in list(kw) if k in ("log_run", "junit_run",
                                                              "declared", "junit_declared")})
        code, out = run(root, **kw)
        if code != want:
            failures.append(f"{name}: expected exit {want}, got {code}\n      {out.strip()}")
        elif needle and needle not in out:
            failures.append(f"{name}: the message does not say {needle!r}\n      {out.strip()}")


# The run as it is: accepted.
case("a complete run with its shared name declared", 0, "1 name(s) shared as declared")

# The verdict list names each test once, the shared ones by their ctest number.
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    write(root)
    code, out = run(root, verdicts=root / "v.txt")
    lines = (root / "v.txt").read_text(encoding="utf-8").splitlines()
    want = sorted(["Passed\tunit.case 1", f"Passed\t{SHARED} [ctest #2]", "Failed\tunit.case 3",
                   "Passed\tunit.case 4", f"Passed\t{SHARED} [ctest #5]", "Skipped\tunit.case 6",
                   "Passed\tppc.case 7", "Passed\tppc.case 8"])
    if code != 0 or lines != want:
        failures.append(f"the verdict list: exit {code}, lines {lines}")

# Shared names.
case("a shared name not declared", 1, "that is not declared", shared=())
case("a shared name declared with the wrong number", 1, "declared 3", shared=(f"{SHARED}=3",))
case("a declared shared name no longer shared", 1, "was declared as held by 2 tests",
     log_run=[(n if i != 4 else "unit.case 5", v) for i, (n, v) in enumerate(RUN)],
     junit_run=[(n if i != 4 else "unit.case 5", v) for i, (n, v) in enumerate(RUN)])
case("a malformed declaration", 2, None, shared=(SHARED,))

# The two records must hold the same tests, as many times each.
case("the JUnit report holds the shared name once and another test instead", 1,
     "do not hold the same tests",
     junit_run=[(n if i != 4 else "unit.other", v) for i, (n, v) in enumerate(RUN)])
case("the JUnit report misses one case", 1, "holds 7 cases", junit_run=RUN[:-1], junit_declared=8)
case("the JUnit report declares one more", 1, "declares 9 tests", junit_declared=9)
case("the log misses one test", 1, "carries 7 test results", log_run=RUN[:-1], declared=8)
case("the log declares another total", 1, "one of 9", declared=9)

# Figures and failures, as check_ctest.py.
case("one passed fewer than expected", 1, "expected 7", passed=7, skipped=0)
case("an unexpected failure", 1, "unexpected: ppc.case 8",
     log_run=RUN[:-1] + [("ppc.case 8", "Failed")], junit_run=RUN[:-1] + [("ppc.case 8", "Failed")],
     passed=5, failing=("unit.case 3",))
case("an expected failure that passed", 1, "no longer failing",
     failing=("unit.case 3", "unit.case 4"), passed=5)
case("the records disagree on a verdict", 1, "skipped",
     junit_run=RUN[:5] + [("unit.case 6", "Passed")] + RUN[6:])
case("ctest returned 0 with a failure expected", 1, "ctest returned 0", exit_code=0)
case("no failure expected and ctest returned nonzero", 1, "returned 8",
     log_run=[(n, "Passed" if v == "Failed" else v) for n, v in RUN],
     junit_run=[(n, "Passed" if v == "Failed" else v) for n, v in RUN],
     failing=(), passed=7)
case("figures that do not add up", 1, "do not add up", total=8, passed=6, skipped=2,
     log_run=RUN, junit_run=RUN)

# Two verdicts swapped between the records: the counts agree, the tests do not.
SWAPPED = list(RUN)
SWAPPED[3] = ("unit.case 4", "Skipped")
SWAPPED[5] = ("unit.case 6", "Passed")
case("two verdicts swapped between the log and the JUnit report", 1, "different verdicts",
     junit_run=SWAPPED)

with tempfile.TemporaryDirectory() as d:
    code, out = run(Path(d))
    if code != 2:
        failures.append(f"missing records: expected exit 2, got {code}")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: check_ctest_runs.py accepts the complete run and refuses every case above")
