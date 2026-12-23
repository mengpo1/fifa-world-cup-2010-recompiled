#!/usr/bin/env python3
"""Checks a CTest run whose suite gives one name to more than one test, from two records.

It is tools/check_ctest.py's check, made for a suite where a name is not an identity. ReXGlue
v0.14.0 has two different tests called "unit.a text prompt returns the accepted text" (one in
tests/unit/ui/prompt_dialog_test.cpp, one in tests/unit/ui/ui_system_test.cpp). check_ctest.py
keys the JUnit report by name, so it sees one case fewer than ran and refuses a complete run.
check_ctest.py itself cannot change: nix/rexglue-sdk.nix names it, so its bytes are part of the
recorded store paths of the nine-, ten- and eleven-patch SDKs. This tool is a separate file, used
by the B-candidate's derivation (nix/rexglue-sdk-candidate-b.nix) only.

    check_ctest_runs.py --junit ctest-junit.xml --log ctest.log --exit-code 0 \
        --total 4522 --passed 4508 --skipped 14 \
        --shared-name "unit.a text prompt returns the accepted text=2" \
        [--expect-failure "name" ...] [--emit-verdicts PATH]

What it requires, on top of everything check_ctest.py requires:

  * the two records hold the **same multiset** of names: every name as many times in the log as
    in the JUnit report;
  * every name held by more than one test is declared with --shared-name NAME=N, with exactly that
    N, and no declared name is held by any other number of tests. A new duplicate, or one that
    went away, is refused;
  * the two records give each name the same verdicts, as many times each;
  * the JUnit report is counted case by case, never by name.

--emit-verdicts writes one "verdict<TAB>name" line per test, sorted. A name held by several tests
gets its ctest number appended, " [ctest #N]", so that each line names one test and
tools/check_test_verdicts.py, which refuses a name listed twice, can read the list.

Exit 0 when the run is what was expected, 1 when it is not, 2 when a record cannot be read.
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

# The same console line as tools/check_ctest.py reads.
LINE = re.compile(
    r"^\s*(?:\S+>\s*)?(\d+)/(\d+)\s+Test\s+#(\d+):\s+(.*?)\s+\.*\s*"
    r"(Passed|Failed|Skipped|\*\*\*Failed|\*\*\*Skipped|\*\*\*Exception[^ ]*|\*\*\*Timeout)\s"
)


def from_log(path):
    """({ctest number: (name, verdict)}, declared total) from the console log."""
    seen, declared = {}, None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            m = LINE.match(line)
            if m:
                declared = int(m.group(2))
                verdict = m.group(5).lstrip("*")
                if verdict.startswith(("Exception", "Timeout")):
                    verdict = "Failed"
                seen[int(m.group(3))] = (m.group(4), verdict)
    return seen, declared


def from_junit(path):
    """(declared total, failures, skipped, errors, [(name, verdict)] case by case)."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    total = failures = skipped = errors = 0
    cases = []
    for suite in suites:
        total += int(suite.get("tests", 0))
        failures += int(suite.get("failures", 0))
        skipped += int(suite.get("skipped", 0))
        errors += int(suite.get("errors", 0))
        for case in suite.iter("testcase"):
            name = case.get("name", "")
            if case.find("failure") is not None or case.find("error") is not None:
                cases.append((name, "Failed"))
            elif case.find("skipped") is not None:
                cases.append((name, "Skipped"))
            else:
                cases.append((name, "Passed"))
    return total, failures, skipped, errors, cases


def shared_name(text):
    name, sep, count = text.rpartition("=")
    if not sep or not name or not count.isdigit() or int(count) < 2:
        raise argparse.ArgumentTypeError(f"expected NAME=N with N >= 2, got {text!r}")
    return name, int(count)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--junit", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--exit-code", type=int, required=True)
    ap.add_argument("--total", type=int, required=True)
    ap.add_argument("--passed", type=int, required=True)
    ap.add_argument("--skipped", type=int, required=True)
    ap.add_argument("--expect-failure", action="append", default=[])
    ap.add_argument("--shared-name", action="append", default=[], type=shared_name,
                    metavar="NAME=N")
    ap.add_argument("--emit-verdicts", metavar="PATH")
    args = ap.parse_args(argv[1:])

    try:
        log_tests, log_declared = from_log(args.log)
        j_total, j_failures, j_skipped, j_errors, j_cases = from_junit(args.junit)
    except (OSError, ET.ParseError) as exc:
        print(f"ERROR: a record could not be read: {exc}")
        return 2

    declared_shared = dict(args.shared_name)
    if len(declared_shared) != len(args.shared_name):
        print("ERROR: a name is declared twice with --shared-name")
        return 2

    log_names = Counter(name for name, _ in log_tests.values())
    j_names = Counter(name for name, _ in j_cases)

    if args.emit_verdicts:
        lines = []
        for number, (name, verdict) in log_tests.items():
            shown = f"{name} [ctest #{number}]" if log_names[name] > 1 else name
            lines.append(f"{verdict}\t{shown}\n")
        with open(args.emit_verdicts, "w", encoding="utf-8") as out:
            out.writelines(sorted(lines))

    problems = []
    expected_failures = sorted(args.expect_failure)

    # 1. Each record is complete, counted test by test.
    if log_declared != args.total:
        problems.append(f"the log says each test is one of {log_declared}, expected {args.total}")
    if len(log_tests) != args.total:
        problems.append(f"the log carries {len(log_tests)} test results, expected {args.total}")
    if j_total != args.total:
        problems.append(f"the JUnit report declares {j_total} tests, expected {args.total}")
    if len(j_cases) != args.total:
        problems.append(f"the JUnit report holds {len(j_cases)} cases, expected {args.total}")

    # 2. The same names, as many times each, in both records.
    if log_names != j_names:
        only_log = sorted((log_names - j_names).elements())
        only_junit = sorted((j_names - log_names).elements())
        problems.append("the two records do not hold the same tests:\n"
                        + "".join(f"      in the log only: {n}\n" for n in only_log)
                        + "".join(f"      in the JUnit report only: {n}\n" for n in only_junit))

    # 3. A name held by several tests is declared, with its exact number, and only then.
    held = {name: n for name, n in log_names.items() if n > 1}
    for name, n in sorted(held.items()):
        if name not in declared_shared:
            problems.append(f"{n} tests are named {name!r}, and that is not declared")
        elif declared_shared[name] != n:
            problems.append(f"{n} tests are named {name!r}, declared {declared_shared[name]}")
    for name, n in sorted(declared_shared.items()):
        if name not in held:
            problems.append(f"{name!r} was declared as held by {n} tests, and "
                            f"{log_names.get(name, 0)} hold it")

    # 4. The records agree on each test's outcome -- the same (name, verdict) pairs, as many
    #    times each -- and the outcome is the expected one.
    log_pairs = Counter(log_tests.values())
    j_pairs = Counter(j_cases)
    if log_names == j_names and log_pairs != j_pairs:
        problems.append("the two records give some tests different verdicts:\n"
                        + "".join(f"      log: {v} {n}\n" for n, v in sorted((log_pairs - j_pairs).elements()))
                        + "".join(f"      JUnit: {v} {n}\n" for n, v in sorted((j_pairs - log_pairs).elements())))
    log_counts = Counter(verdict for _, verdict in log_tests.values())
    j_counts = Counter(verdict for _, verdict in j_cases)
    if log_counts["Failed"] != j_failures + j_errors or log_counts["Failed"] != j_counts["Failed"]:
        problems.append(f"the log counts {log_counts['Failed']} failures, the JUnit report "
                        f"{j_failures + j_errors} declared and {j_counts['Failed']} listed")
    if log_counts["Skipped"] != j_skipped or log_counts["Skipped"] != j_counts["Skipped"]:
        problems.append(f"the log counts {log_counts['Skipped']} skipped, the JUnit report "
                        f"{j_skipped} declared and {j_counts['Skipped']} listed")
    if log_counts["Passed"] != args.passed:
        problems.append(f"{log_counts['Passed']} tests passed, expected {args.passed}")
    if log_counts["Skipped"] != args.skipped:
        problems.append(f"{log_counts['Skipped']} tests skipped, expected {args.skipped}")
    if args.passed + len(expected_failures) + args.skipped != args.total:
        problems.append("the expected figures do not add up to the expected total")

    # 5. The failures are exactly the expected ones, by name, in both records.
    log_failed = sorted(n for n, v in log_tests.values() if v == "Failed")
    if log_failed != expected_failures:
        problems.append("the failing tests of the log are not the expected set:\n"
                        + "".join(f"      unexpected: {n}\n" for n in log_failed
                                  if n not in expected_failures)
                        + "".join(f"      no longer failing: {n}\n" for n in expected_failures
                                  if n not in log_failed))
    j_failed = sorted(n for n, v in j_cases if v == "Failed")
    if j_failed != expected_failures:
        problems.append(f"the failing tests of the JUnit report are not the expected set: {j_failed}")

    # 6. ctest's own exit code.
    if expected_failures and args.exit_code == 0:
        problems.append("failures were expected but ctest returned 0")
    if not expected_failures and args.exit_code != 0:
        problems.append(f"no failure was expected but ctest returned {args.exit_code}")

    if problems:
        print(f"REFUSED: {len(problems)} anomaly(ies) in the test run")
        for p in problems:
            print(f"   {p}")
        return 1
    print(f"OK: {args.total} tests, {args.passed} passed, {len(expected_failures)} failed as "
          f"expected, {args.skipped} skipped, {len(held)} name(s) shared as declared; the log "
          f"and the JUnit report hold the same tests with the same verdicts")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
