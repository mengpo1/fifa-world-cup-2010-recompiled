#!/usr/bin/env python3
"""Checks a CTest run against what it is expected to do, from two independent records.

A suite that "passes" is not evidence on its own: ctest can report success while having run
far fewer tests than it should, and its summary sentence counts skipped tests inside its
"out of" figure, so subtracting the failures from it overstates what passed. This script
therefore reads **both** records -- the JUnit report and the console log -- requires them to
agree, and compares the result to figures given on the command line.

    check_ctest.py --junit ctest-junit.xml --log ctest.log --exit-code 8 \
        --total 1677 --passed 1668 --skipped 4 --expect-failure "name" [--expect-failure ...]

Anything that does not match is reported and the exit code is 1. Expected failures must
match exactly: one more, one fewer, or a different name all fail. Exit 2 on a usage or
read error, because a check that cannot read its inputs must not report success.
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET

LINE = re.compile(
    r"^\s*(?:\S+>\s*)?(\d+)/(\d+)\s+Test\s+#(\d+):\s+(.*?)\s+\.*\s*"
    r"(Passed|Failed|Skipped|\*\*\*Failed|\*\*\*Skipped|\*\*\*Exception[^ ]*|\*\*\*Timeout)\s"
)


def from_log(path):
    """({id: (name, verdict)}, declared_total) parsed from the console log."""
    seen, declared = {}, None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            m = LINE.match(line)
            if m:
                declared = int(m.group(2))
                seen[int(m.group(3))] = (m.group(4), m.group(5).lstrip("*"))
    return seen, declared


def from_junit(path):
    """(total, failures, skipped, errors, {name: verdict}) parsed from the JUnit report."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    total = failures = skipped = errors = 0
    verdicts = {}
    for suite in suites:
        total += int(suite.get("tests", 0))
        failures += int(suite.get("failures", 0))
        skipped += int(suite.get("skipped", 0))
        errors += int(suite.get("errors", 0))
        for case in suite.iter("testcase"):
            name = case.get("name", "")
            if case.find("failure") is not None or case.find("error") is not None:
                verdicts[name] = "Failed"
            elif case.find("skipped") is not None:
                verdicts[name] = "Skipped"
            else:
                verdicts[name] = "Passed"
    return total, failures, skipped, errors, verdicts


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--junit", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--exit-code", type=int, required=True,
                    help="what ctest returned; nonzero is expected when failures are expected")
    ap.add_argument("--total", type=int, required=True)
    ap.add_argument("--passed", type=int, required=True)
    ap.add_argument("--skipped", type=int, required=True)
    ap.add_argument("--expect-failure", action="append", default=[])
    ap.add_argument("--emit-verdicts", metavar="PATH",
                    help="write one sorted 'verdict<TAB>name' line per test, for an installable "
                         "record that carries no duration and so is reproducible")
    args = ap.parse_args(argv[1:])

    try:
        log_tests, log_declared = from_log(args.log)
        j_total, j_failures, j_skipped, j_errors, j_verdicts = from_junit(args.junit)
    except (OSError, ET.ParseError) as exc:
        print(f"ERROR: a record could not be read: {exc}")
        return 2

    if args.emit_verdicts:
        with open(args.emit_verdicts, "w", encoding="utf-8") as out:
            for name, verdict in sorted((n, v) for n, v in log_tests.values()):
                out.write(f"{verdict}\t{name}\n")

    problems = []
    expected_failures = sorted(args.expect_failure)

    # 1. Each record is internally complete.
    if log_declared != args.total:
        problems.append(f"the log says each test is one of {log_declared}, expected {args.total}")
    if len(log_tests) != args.total:
        problems.append(f"the log carries {len(log_tests)} test results, expected {args.total}")
    if j_total != args.total:
        problems.append(f"the JUnit report declares {j_total} tests, expected {args.total}")
    if len(j_verdicts) != args.total:
        problems.append(f"the JUnit report holds {len(j_verdicts)} cases, expected {args.total}")

    # 2. The two records agree with each other.
    log_counts = {v: 0 for v in ("Passed", "Failed", "Skipped")}
    for _, verdict in log_tests.values():
        log_counts[verdict] = log_counts.get(verdict, 0) + 1
    if log_counts.get("Failed", 0) != j_failures + j_errors:
        problems.append(f"the log counts {log_counts.get('Failed', 0)} failures, "
                        f"the JUnit report {j_failures + j_errors}")
    if log_counts.get("Skipped", 0) != j_skipped:
        problems.append(f"the log counts {log_counts.get('Skipped', 0)} skipped, "
                        f"the JUnit report {j_skipped}")

    # 3. The figures are the expected ones.
    if log_counts.get("Passed", 0) != args.passed:
        problems.append(f"{log_counts.get('Passed', 0)} tests passed, expected {args.passed}")
    if log_counts.get("Skipped", 0) != args.skipped:
        problems.append(f"{log_counts.get('Skipped', 0)} tests skipped, expected {args.skipped}")
    if args.passed + len(expected_failures) + args.skipped != args.total:
        problems.append("the expected figures do not add up to the expected total")

    # 4. The failures are exactly the expected ones, by name, in both records.
    log_failed = sorted(n for n, v in log_tests.values() if v == "Failed")
    if log_failed != expected_failures:
        problems.append("the failing tests of the log are not the expected set:\n"
                        + "".join(f"      unexpected: {n}\n" for n in log_failed
                                  if n not in expected_failures)
                        + "".join(f"      no longer failing: {n}\n" for n in expected_failures
                                  if n not in log_failed))
    j_failed = sorted(n for n, v in j_verdicts.items() if v == "Failed")
    if j_failed != expected_failures:
        problems.append(f"the failing tests of the JUnit report are not the expected set: {j_failed}")

    # 5. ctest's own verdict must match: failures expected means a nonzero exit, and none
    #    expected means zero.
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
          f"expected, {args.skipped} skipped; the log and the JUnit report agree")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
