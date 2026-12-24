#!/usr/bin/env python3
"""Reduces the frame-rate lines of a game log to figures decided before the trial.

With FIFAWC10_PERF_LOG=1 the application logs one line a second (pc/src/perf_log.cpp):

    perf: 59.9 fps (16.69 ms/frame, 412 draws)

A trial leaves hundreds of them. This script turns them into the same few numbers every time,
so that what "the frame rate held" means is fixed in advance and not chosen after looking:

    summarise_perf_log.py LOG [--segment NAME=FIRST:LAST ...] [--below FPS ...]

  * samples are numbered from 1 in the order they appear. Whatever stands before "perf:" on a
    line -- a timestamp, a level, a thread -- is ignored, so the script does not depend on the
    log's prefix format, which this repository does not fix.
  * --segment NAME=FIRST:LAST summarises samples FIRST to LAST inclusive (LAST may be empty for
    "to the end"). Without it, one segment "all" covers the whole log. Which sample a phase of
    the trial starts at is decided by whoever runs the trial, from the log's own timestamps.
  * --below FPS (repeatable; default 55 and 28) reports the share of samples under that rate
    and the longest run of consecutive samples under it, in samples, i.e. roughly in seconds.
  * percentiles are nearest-rank on the sorted samples: the 1st percentile of 300 samples is
    the 3rd lowest.

It measures what the application says about itself. It does not see the screen: a steady
60 fps of black frames summarises exactly like a match.

Exit 0 when every segment asked for holds at least one sample; 1 when a perf line could not be
read or a segment is empty; 2 when the log cannot be read or holds no perf line at all -- a log
without perf lines is not a frame rate of zero, it is a trial that was not instrumented.
"""

import argparse
import math
import re
import sys
from pathlib import Path

PERF = re.compile(r"\bperf:\s+(\S+)\s+fps\s+\((\S+)\s+ms/frame,\s+(\S+)\s+draws\)")


def read_samples(text):
    """([(fps, ms, draws)], [malformed lines]) in log order."""
    samples, malformed = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if "perf:" not in line:
            continue
        match = PERF.search(line)
        try:
            fps, ms, draws = float(match.group(1)), float(match.group(2)), int(match.group(3))
            if not (math.isfinite(fps) and math.isfinite(ms)) or fps < 0 or ms < 0 or draws < 0:
                raise ValueError
        except (AttributeError, ValueError):
            malformed.append(f"line {number}: {line.strip()[:120]}")
            continue
        samples.append((fps, ms, draws))
    return samples, malformed


def percentile(sorted_values, p):
    """Nearest-rank percentile of an ascending list."""
    rank = max(1, math.ceil(p / 100 * len(sorted_values)))
    return sorted_values[rank - 1]


def median(sorted_values):
    n = len(sorted_values)
    middle = n // 2
    return sorted_values[middle] if n % 2 else (sorted_values[middle - 1] + sorted_values[middle]) / 2


def longest_run(values, threshold):
    best = current = 0
    for value in values:
        current = current + 1 if value < threshold else 0
        best = max(best, current)
    return best


def summarise(name, first, samples, thresholds):
    fps = [s[0] for s in samples]
    ms = [s[1] for s in samples]
    draws = [s[2] for s in samples]
    by_fps, by_ms, by_draws = sorted(fps), sorted(ms), sorted(draws)
    lines = [
        f"segment {name}: samples {first} to {first + len(samples) - 1} ({len(samples)} samples, "
        "about one a second)",
        f"   fps        median {median(by_fps):.1f}   mean {sum(fps) / len(fps):.1f}   "
        f"min {by_fps[0]:.1f}   max {by_fps[-1]:.1f}",
        f"   fps lows   5th percentile {percentile(by_fps, 5):.1f}   "
        f"1st percentile {percentile(by_fps, 1):.1f}",
        f"   ms/frame   median {median(by_ms):.2f}   max {by_ms[-1]:.2f}",
        f"   draws      median {median(by_draws):.0f}   max {by_draws[-1]}",
    ]
    for threshold in thresholds:
        under = sum(1 for value in fps if value < threshold)
        lines.append(f"   below {threshold:g} fps: {under} of {len(fps)} samples "
                     f"({100 * under / len(fps):.1f} %), longest run {longest_run(fps, threshold)}")
    return lines


def parse_segment(text):
    match = re.fullmatch(r"([^=]+)=(\d+):(\d*)", text)
    if not match:
        raise argparse.ArgumentTypeError(f"not NAME=FIRST:LAST: {text}")
    first, last = int(match.group(2)), (int(match.group(3)) if match.group(3) else None)
    if first < 1 or (last is not None and last < first):
        raise argparse.ArgumentTypeError(f"samples are numbered from 1, and LAST is not before FIRST: {text}")
    return match.group(1), first, last


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--segment", action="append", type=parse_segment, default=[],
                    metavar="NAME=FIRST:LAST")
    ap.add_argument("--below", action="append", type=float, default=[], metavar="FPS")
    args = ap.parse_args(argv[1:])
    thresholds = sorted(set(args.below), reverse=True) or [55.0, 28.0]

    try:
        text = Path(args.log).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"ERROR: the log could not be read: {exc}")
        return 2
    samples, malformed = read_samples(text)
    if not samples:
        print("ERROR: the log holds no perf line that can be read. Was FIFAWC10_PERF_LOG=1 set for "
              "the game process? This is not a frame rate of zero")
        for line in malformed[:5]:
            print(f"   unreadable: {line}")
        return 2

    print(f"{len(samples)} perf samples in {args.log}")
    code = 0
    for name, first, last in args.segment or [("all", 1, None)]:
        chosen = samples[first - 1:last]
        if not chosen:
            print(f"segment {name}: EMPTY -- the log has {len(samples)} samples and the segment "
                  f"starts at {first}")
            code = 1
            continue
        if last is not None and last > len(samples):
            print(f"segment {name}: asked for samples up to {last}, the log ends at {len(samples)}")
            code = 1
        for line in summarise(name, first, chosen, thresholds):
            print(line)
    if malformed:
        print(f"UNREADABLE: {len(malformed)} perf line(s) could not be read and are in no figure above")
        for line in malformed[:10]:
            print(f"   {line}")
        code = 1
    print("OK: every segment summarised" if code == 0 else "INCOMPLETE: see above")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
