#!/usr/bin/env python3
"""Runs every test of the tools, and refuses a run in which one of them did not really run.

CI used to name four test files by hand. A fifth one existed, was in no list, and when it was
run by hand without a compiler it printed "SKIPPED" and returned 0. Both are the same defect:
a test that does not run looks exactly like a test that passes. This runner closes both ends.

    python3 tools/run_tool_tests.py

  1. Every tools/test_*.py on disk must be in EXPECTED below, and every name in EXPECTED must
     be on disk. A new test that nobody listed fails the run; so does a listed one that is
     gone. Adding a test means adding its name here, in the same change.
  2. Each test must exit 0.
  3. Each test must *say* it passed: the last line it prints starts with "OK:". Silence, or a
     trailing line that says anything else, is not a pass.
  4. No test may announce a skip. These tests need Python; two need a C compiler as well
     (test_compare_object_code.py, and test_fault_offset_to_address.py with binutils'
     addr2line) and one bubblewrap (test_rebuild_milestone.py). If one of them cannot do its
     work it must fail, and a line starting with "skip", "skipped" or "skipping" (any case), or
     the word SKIPPED anywhere, is refused even with exit 0.

Exit 0 only when all of that holds; 1 otherwise; 2 on a usage error.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

EXPECTED = [
    "test_check_candidate_a.py",
    "test_check_ctest.py",
    "test_check_ctest_runs.py",
    "test_check_depth_fix.py",
    "test_check_edition.py",
    "test_check_no_game_data.py",
    "test_check_sdk_variant.py",
    "test_check_test_verdicts.py",
    "test_check_vertex_fetch_sync.py",
    "test_compare_generated_trees.py",
    "test_compare_object_code.py",
    "test_fault_offset_to_address.py",
    "test_rebuild_milestone.py",
    "test_run_tool_tests.py",
    "test_stage_edition.py",
    "test_summarise_perf_log.py",
    "test_summarise_present_log.py",
]

SKIP_LINE = re.compile(r"^\s*skip(?:ped|ping)?\b", re.IGNORECASE)
SKIP_WORD = re.compile(r"\bSKIPPED\b")


def announces_skip(output):
    """The first line of `output` that announces a skip, or None."""
    for line in output.splitlines():
        if SKIP_LINE.search(line) or SKIP_WORD.search(line):
            return line.strip()
    return None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent,
                    help="the folder holding the test_*.py files (default: this script's)")
    ap.add_argument("--expected", action="append", metavar="NAME",
                    help="replace the built-in list of expected test files (repeatable); "
                         "used by this runner's own tests")
    ap.add_argument("--timeout", type=int, default=600, help="seconds allowed per test file")
    args = ap.parse_args(argv[1:])

    expected = sorted(args.expected if args.expected is not None else EXPECTED)
    if len(set(expected)) != len(expected):
        print("ERROR: the expected list names a test twice")
        return 2
    if not args.dir.is_dir():
        print(f"ERROR: not a folder: {args.dir}")
        return 2
    found = sorted(p.name for p in args.dir.glob("test_*.py"))

    problems = []
    for name in found:
        if name not in expected:
            problems.append(f"{name}: on disk but in no list, so nothing would ever run it")
    for name in expected:
        if name not in found:
            problems.append(f"{name}: expected, and not on disk")

    ran = passed = 0
    for name in expected:
        if name not in found:
            continue
        ran += 1
        try:
            r = subprocess.run([sys.executable, str(args.dir / name)], capture_output=True,
                               text=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            problems.append(f"{name}: still running after {args.timeout} s")
            print(f"FAIL  {name}  (timeout)")
            continue
        output = r.stdout + r.stderr
        lines = [line for line in output.splitlines() if line.strip()]
        last = lines[-1].strip() if lines else ""
        skip = announces_skip(output)
        reason = None
        if r.returncode != 0:
            reason = f"exit {r.returncode}"
        elif skip is not None:
            reason = f"announced a skip: {skip!r}"
        elif not last.startswith("OK:"):
            reason = ("printed nothing" if not lines
                      else f"did not end by stating a pass; its last line is {last!r}")
        if reason:
            problems.append(f"{name}: {reason}")
            print(f"FAIL  {name}  ({reason})")
            for line in lines[-15:]:
                print(f"        {line}")
        else:
            passed += 1
            print(f"ok    {name}  {last}")

    if problems:
        print(f"REFUSED: {len(problems)} problem(s); {len(expected)} test file(s) expected, "
              f"{len(found)} on disk, {ran} run, {passed} passed")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print(f"OK: {len(expected)} test files expected, {len(found)} on disk, {ran} run, "
          f"{passed} passed, none omitted")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
