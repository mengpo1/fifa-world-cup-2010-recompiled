#!/usr/bin/env python3
"""Tests for tools/run_tool_tests.py, on synthetic test folders.

The runner exists to refuse a run in which a test did not really run. Each case builds a
folder of tiny test files and requires the runner to notice the one thing wrong with it.

    python3 tools/test_run_tool_tests.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "run_tool_tests.py"
failures = []

PASSING = 'print("OK: fine")\n'


def run(files, expected, extra=()):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for name, body in files.items():
            (root / name).write_text(body, encoding="utf-8")
        cmd = [sys.executable, str(SCRIPT), "--dir", str(root), *extra]
        for name in expected:
            cmd += ["--expected", name]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def case(name, files, expected, expect_code, needle=None, extra=()):
    code, out = run(files, expected, extra)
    if code != expect_code:
        failures.append(f"{name}: expected exit {expect_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


two = {"test_a.py": PASSING, "test_b.py": PASSING}

case("two passing tests, both listed", two, ["test_a.py", "test_b.py"], 0,
     needle="2 run, 2 passed, none omitted")

# The two ends of an omission.
case("a test on disk that no list names", {**two, "test_c.py": PASSING},
     ["test_a.py", "test_b.py"], 1, needle="in no list")
case("a listed test that is not on disk", two, ["test_a.py", "test_b.py", "test_c.py"], 1,
     needle="expected, and not on disk")
case("an empty folder with tests expected", {}, ["test_a.py"], 1, needle="not on disk")

# A test that does not really run.
case("a test that says SKIPPED and exits 0",
     {**two, "test_b.py": 'print("SKIPPED: no compiler on the path")\n'},
     ["test_a.py", "test_b.py"], 1, needle="announced a skip")
case("a test that skips in lower case and then says OK",
     {**two, "test_b.py": 'print("skipping the slow half")\nprint("OK: the rest")\n'},
     ["test_a.py", "test_b.py"], 1, needle="announced a skip")
case("a test that mentions SKIPPED inside a line and then says OK",
     {**two, "test_b.py": 'print("3 cases, 1 SKIPPED")\nprint("OK: done")\n'},
     ["test_a.py", "test_b.py"], 1, needle="announced a skip")
case("a test that prints nothing", {**two, "test_b.py": "pass\n"},
     ["test_a.py", "test_b.py"], 1, needle="printed nothing")
case("a test whose last line is not a pass",
     {**two, "test_b.py": 'print("OK: first half")\nprint("3 cases")\n'},
     ["test_a.py", "test_b.py"], 1, needle="did not end by stating a pass")

# A test that fails.
case("a test that exits 1",
     {**two, "test_b.py": 'import sys\nprint("FAILED: 1 case(s)")\nsys.exit(1)\n'},
     ["test_a.py", "test_b.py"], 1, needle="exit 1")
case("a test that says OK and exits 3",
     {**two, "test_b.py": 'import sys\nprint("OK: fine")\nsys.exit(3)\n'},
     ["test_a.py", "test_b.py"], 1, needle="exit 3")
case("a test that raises", {**two, "test_b.py": 'raise RuntimeError("boom")\n'},
     ["test_a.py", "test_b.py"], 1, needle="exit 1")
case("a test that never ends",
     {**two, "test_b.py": 'import time\ntime.sleep(30)\nprint("OK: fine")\n'},
     ["test_a.py", "test_b.py"], 1, needle="still running", extra=["--timeout", "1"])

# The word in an innocent place is not a skip: only a line that starts with it, or the
# capitalised verdict, counts.
case("a pass whose message talks about skipping",
     {**two, "test_b.py": 'print("OK: refuses a run in which a test was skipped")\n'},
     ["test_a.py", "test_b.py"], 0)

# The command line contradicting itself.
case("the same test expected twice", two, ["test_a.py", "test_a.py", "test_b.py"], 2,
     needle="names a test twice")

# The built-in list must be what is on disk, here, now -- without running the tests again.
sys.path.insert(0, str(SCRIPT.parent))
import run_tool_tests  # noqa: E402

on_disk = sorted(p.name for p in SCRIPT.parent.glob("test_*.py"))
if sorted(run_tool_tests.EXPECTED) != on_disk:
    failures.append("the built-in list is not the set of test files on disk:\n"
                    f"      listed only: {sorted(set(run_tool_tests.EXPECTED) - set(on_disk))}\n"
                    f"      on disk only: {sorted(set(on_disk) - set(run_tool_tests.EXPECTED))}")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the runner runs what is listed and refuses every way a test can fail to run")
