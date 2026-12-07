#!/usr/bin/env python3
"""Checks a verdict list by name: which tests must have passed, and which were skipped.

tools/check_ctest.py counts a run. Counting is not enough to say that a *particular* test
ran: a run with the expected totals can still be missing the one test that mattered, as long
as another took its place, and a test that was skipped is in the total without having tested
anything. This script reads the verdict list check_ctest.py emits (one "verdict<TAB>name"
line per test) and answers the questions a count cannot:

    check_test_verdicts.py --verdicts verdicts.txt \
        --require-passed "unit.some test" [--require-passed ...] \
        --expect-skipped "unit.a test the suite skips itself" [--expect-skipped ...] \
        --count ppc.=1462 --count unit.=220

  --require-passed NAME   the test is in the list, once, and its verdict is Passed.
                          Absent, skipped or failed are all refusals.
  --expect-skipped NAME   the skipped tests are *exactly* the ones named. With none named,
                          no test may be skipped. A skip nobody named is an omission.
  --count PREFIX=N        N tests have a name starting with PREFIX. When any is given, every
                          test must fall under one of the prefixes, so a family nobody
                          counted cannot go unnoticed.

Exit 0 when everything holds, 1 when anything does not, 2 when the list cannot be read or is
not a verdict list -- a check that cannot read its input must not report success.
"""

import argparse
import sys

VERDICTS = ("Passed", "Failed", "Skipped")


def read_verdicts(path):
    """[(verdict, name)] in file order. Raises ValueError on anything that is not a verdict line."""
    entries = []
    with open(path, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, start=1):
            line = raw.rstrip("\n")
            if not line:
                raise ValueError(f"line {number} is empty")
            verdict, tab, name = line.partition("\t")
            if not tab or not name:
                raise ValueError(f"line {number} is not 'verdict<TAB>name': {line!r}")
            if verdict not in VERDICTS:
                raise ValueError(f"line {number} has the unknown verdict {verdict!r}")
            entries.append((verdict, name))
    return entries


def parse_count(text):
    prefix, sep, number = text.rpartition("=")
    if not sep or not prefix or not number.isdigit():
        raise argparse.ArgumentTypeError(f"expected PREFIX=N, got {text!r}")
    return prefix, int(number)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verdicts", required=True)
    ap.add_argument("--require-passed", action="append", default=[], metavar="NAME")
    ap.add_argument("--expect-skipped", action="append", default=[], metavar="NAME")
    ap.add_argument("--count", action="append", default=[], type=parse_count, metavar="PREFIX=N")
    args = ap.parse_args(argv[1:])

    try:
        entries = read_verdicts(args.verdicts)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"ERROR: the verdict list could not be read: {exc}")
        return 2
    if not entries:
        print("ERROR: the verdict list is empty")
        return 2

    problems = []

    # A name that appears twice makes "this test passed" ambiguous, so it is refused outright.
    by_name = {}
    for verdict, name in entries:
        by_name.setdefault(name, []).append(verdict)
    for name, verdicts in sorted(by_name.items()):
        if len(verdicts) > 1:
            problems.append(f"the test is listed {len(verdicts)} times: {name}")

    for name in args.require_passed:
        verdicts = by_name.get(name)
        if verdicts is None:
            problems.append(f"a required test did not run at all: {name}")
        elif verdicts != ["Passed"]:
            problems.append(f"a required test did not pass ({', '.join(verdicts)}): {name}")
    for name in sorted(set(args.require_passed)):
        if args.require_passed.count(name) > 1:
            problems.append(f"the same test is required twice on the command line: {name}")

    skipped = sorted(name for verdict, name in entries if verdict == "Skipped")
    expected_skipped = sorted(args.expect_skipped)
    for name in skipped:
        if name not in expected_skipped:
            problems.append(f"a test was skipped and nobody named it: {name}")
    for name in expected_skipped:
        if name not in skipped:
            state = ", ".join(by_name[name]) if name in by_name else "absent"
            problems.append(f"a test expected to be skipped was not ({state}): {name}")
    for name in sorted(set(args.expect_skipped) & set(args.require_passed)):
        problems.append(f"the same test is both required to pass and expected skipped: {name}")

    if args.count:
        prefixes = [prefix for prefix, _ in args.count]
        if len(set(prefixes)) != len(prefixes):
            problems.append("the same prefix is counted twice on the command line")
        for prefix, expected in args.count:
            found = sum(1 for name in by_name if name.startswith(prefix))
            if found != expected:
                problems.append(f"{found} tests are named '{prefix}*', expected {expected}")
        strays = sorted(name for name in by_name
                        if not any(name.startswith(prefix) for prefix in prefixes))
        for name in strays[:10]:
            problems.append(f"a test belongs to no counted family: {name}")
        if len(strays) > 10:
            problems.append(f"... and {len(strays) - 10} more outside the counted families")

    if problems:
        print(f"REFUSED: {len(problems)} anomaly(ies) in the verdict list")
        for problem in problems:
            print(f"   {problem}")
        return 1
    counted = ", ".join(f"{expected} '{prefix}*'" for prefix, expected in args.count)
    print(f"OK: {len(entries)} verdicts; {len(args.require_passed)} required test(s) passed; "
          f"the {len(skipped)} skipped test(s) are the ones named"
          + (f"; {counted}" if counted else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
