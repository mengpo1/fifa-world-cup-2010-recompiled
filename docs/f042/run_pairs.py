#!/usr/bin/env python3
"""Runs every ordered pair of the given test cases side by side, N times, and counts the failures.

    run_pairs.py UNIT_TESTS N OUT.json CASE CASE [CASE ...]

The second process starts 0, 1, ... 10 ms after the first, in turn. A failure is recorded with the
source lines whose assertion failed.
"""

import collections
import itertools
import json
import re
import subprocess
import sys
import time

exe, count, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]


def start(case):
    return subprocess.Popen([exe, case], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)


results = {}
for a, b in itertools.permutations(sys.argv[4:], 2):
    failed, pairs, lines = [0, 0], 0, collections.Counter()
    for i in range(count):
        first = start(a)
        until = time.perf_counter() + (i % 11) * 0.001
        while time.perf_counter() < until:
            pass
        ended = []
        for which, process in enumerate((first, start(b))):
            text = process.communicate()[0]
            ended.append(process.returncode != 0)
            if process.returncode != 0:
                failed[which] += 1
                where = ",".join(re.findall(r"_test\.cpp:(\d+): FAILED", text))
                lines[f"{('first', 'second')[which]}:{where}"] += 1
        pairs += any(ended)
    results[f"{a} | {b}"] = {"run": count, "pairs_failed": pairs, "first_failed": failed[0],
                             "second_failed": failed[1], "lines": dict(lines)}
with open(out, "w", encoding="utf-8") as handle:
    json.dump(results, handle, indent=1)
print(out, sum(r["run"] for r in results.values()), "pairs,",
      sum(r["pairs_failed"] for r in results.values()), "with a failure")
