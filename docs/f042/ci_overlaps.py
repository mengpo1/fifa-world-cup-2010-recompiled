#!/usr/bin/env python3
"""Reads the public CI logs and says, for each test run of the pinned SDK, whether test cases that
share a temporary file name ran at the same time, and whether one of them failed.

    gh api repos/OWNER/REPO/actions/runs?per_page=100 ...      the runs, and each attempt's jobs
    ci_overlaps.py --jobs jobs.json --logs DIR --out runs.csv

`jobs.json` is a list of [run number, attempt, job name, job id, ...]; DIR holds one JOB_ID.txt per
job (GET /actions/jobs/JOB_ID/logs). "At the same time" is read from the log: the second case's
Start line comes before the first case's result line.
"""

import argparse
import csv
import datetime
import json
import os
import re
from collections import Counter

START = re.compile(r"^(\S+Z) \S*> +Start +(\d+): (.*?)\s*$")
END = re.compile(r"^(\S+Z) \S*> *\d+/(\d+) Test +#(\d+): (.*?) \.*\s*(?:\*\*\*)?(Passed|Failed|Skipped)")
GROUPS = {"open": ("unit.OpenExisting", 5), "vfs": ("unit.VFS overwrite", 2)}


def seconds(stamp):
    return datetime.datetime.fromisoformat(stamp[:26]).timestamp()


def test_runs(path):
    """[({number: (time, name)}, {number: (time, verdict)}, [start order])], one per ctest run."""
    runs, start, end, order = [], {}, {}, []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            m = START.match(line)
            if m:
                number = int(m[2])
                if number in start:
                    runs.append((start, end, order))
                    start, end, order = {}, {}, []
                start[number] = (seconds(m[1]), m[3])
                order.append(number)
                continue
            m = END.match(line)
            if m and int(m[3]) in start:
                end[int(m[3])] = (seconds(m[1]), m[5])
    if start:
        runs.append((start, end, order))
    return runs


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--logs", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows, orders = [], set()
    with open(args.jobs, encoding="utf-8") as handle:
        jobs = json.load(handle)
    for run, attempt, job, job_id, *_ in sorted(jobs, key=lambda j: (j[0], j[1], j[2])):
        path = os.path.join(args.logs, f"{job_id}.txt")
        if not os.path.exists(path):
            continue
        for start, end, order in test_runs(path):
            row = {"run": run, "attempt": attempt, "job": job, "tests": len(start)}
            for key, (prefix, size) in GROUPS.items():
                cases = [n for n in start if start[n][1].startswith(prefix)]
                if len(cases) != size:
                    break  # not the pinned SDK's suite (the B- and C-candidates)
                where = sorted(order.index(n) for n in cases)
                pairs = [(a, b) for a in cases for b in cases
                         if a != b and start[a][0] <= start[b][0] < end[a][0]]
                row[f"{key}_gap"] = min(y - x for x, y in zip(where, where[1:]))
                row[f"{key}_overlap"] = " + ".join(
                    f"{start[a][1][len(prefix) + 1:]} / {start[b][1][len(prefix) + 1:]}"
                    for a, b in pairs)
                row[f"{key}_failed"] = sum(end[n][1] == "Failed" for n in cases)
                if key == "open":
                    orders.add(tuple(where))
            else:
                rows.append(row)

    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} test runs of the pinned suite, {len(orders)} different placements")
    for key in GROUPS:
        over = [r for r in rows if r[f"{key}_overlap"]]
        failed = [r for r in rows if r[f"{key}_failed"]]
        print(f"{key}: overlap in {len(over)}, failure in {len(failed)}, "
              f"failure without overlap in {len([r for r in failed if r not in over])}")
    print("smallest distance between two OpenExisting starts:",
          dict(sorted(Counter(r["open_gap"] for r in rows).items())[:5]))


if __name__ == "__main__":
    main()
