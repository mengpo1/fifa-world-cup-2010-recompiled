#!/usr/bin/env python3
"""Counts the presentation REQUESTS the game's own log records, second by second.

FIFAWC10_PERF_LOG=1 writes nothing on a Release build against the pinned SDK (docs/DECISIONS.md
F-051), so tools/summarise_perf_log.py has nothing to read there. What a log at debug level does
hold is one line for every swap the title asks for, with a timestamp to the millisecond:

    [2026-12-09 10:42:07.318] [debug] [gpu] [t...] XELOG_GPU PRESENT: swap_texture_view=0x...
        packet_size=1280x720 src_size=1280x720 ...

WHAT THAT LINE IS, AND IS NOT. It is written in the Vulkan command processor's IssueSwap, once per
guest swap command and BEFORE the presenter is asked to refresh the guest output -- a refresh that
can itself decline (docs/LOT-05B_VALIDATION.md section 9.1, C4b, read from the pinned SDK's source).
So a counted line is a presentation REQUEST: it is not an image on the screen, and it is not even
proof that the guest output was refreshed. Between the line and the display lie the presenter, the
compositor and the screen, and no log of this port records any of them. Sixty black requests a
second summarise exactly like a match. It counts no draws either: nothing in a Release log does.

THE WORDS OF THE OUTPUT. The output says "frames", "fps", "seconds with no frame" and "interval
between frames". Those words are kept as they were, so that the records already made with this tool
stay comparable line for line; EACH OF THEM COUNTS REQUESTS, in the sense above, and a figure taken
from this tool is to be labelled "requests", never "images displayed".

This script counts those lines in each second of the log's own clock and reduces the counts to
the figures fixed before the trials (docs/LOT-05B_VALIDATION.md, section 9):

    summarise_present_log.py LOG [--segment NAME=FROM..TO ...] [--below FPS ...]

  * a sample is one whole second, and its value is the number of requests logged in it. A second
    with no request is a sample of 0, not a missing sample: a stall is what this is for.
  * only the seconds strictly between the first and the last request of the log are measured. The
    second in which the first falls and the one in which the last falls are partial, and what
    precedes the first or follows the last is not a rate. The header says when the first and the
    last were, and when the log itself starts and ends, so that a log which goes on long after
    its last request is seen for what it is.
  * --segment NAME=FROM..TO summarises the seconds FROM <= s < TO. FROM and TO are HH:MM:SS on
    the log's clock; either may be empty for "from the first measured second" and "to the last".
    A time of day earlier than the log's first line is taken to be on the following day. Without
    --segment, one segment "all" covers every measured second.
  * --below FPS (repeatable; default 55 and 28) reports the share of seconds under that rate and
    the longest run of consecutive seconds under it.
  * percentiles are nearest-rank on the sorted samples, as in summarise_perf_log.py.
  * AN INTERVAL BELONGS TO A SEGMENT ONLY WHEN BOTH OF ITS TWO REQUESTS FALL INSIDE IT. The median
    and the longest interval of a segment are taken over those intervals alone, from the timestamps
    themselves. (Until 2026-12-11 an interval was attributed to a segment on its first request
    alone, so the gap from a segment's last request to the first one AFTER it was counted inside
    the segment: a pause at a final whistle could have read as a stall in active play. Corrected
    in F-075; tools/test_summarise_present_log.py holds the case.)
  * the interval that CROSSES a segment's end -- its first request inside, its second at or after
    the end -- is not dropped: it is printed on a line of its own, "interval CROSSING this
    segment's end", and it is in no figure of the segment. A stall at a boundary stays visible
    without being charged to either side.

The three lines by which the renderer says a request was certainly NOT presented ("NO PRESENTER",
"BeginSubmission FAILED", "swap_texture_view=NULL") are counted apart and are in no figure.

Exit 0 when every segment asked for was summarised whole; 1 when a presentation line could not be
read, or a segment is empty or reaches beyond the measured seconds; 2 when the log cannot be
read or holds no presentation line at all -- which is not a rate of zero: the log was not
written at debug level, or it is not a log of the game.
"""

import argparse
import math
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

MARK = "XELOG_GPU PRESENT:"
PRESENTED = re.compile(r"XELOG_GPU PRESENT: swap_texture_view=(?!NULL)\S+ packet_size=")
FAILED = ("XELOG_GPU PRESENT: NO PRESENTER", "XELOG_GPU PRESENT: BeginSubmission FAILED",
          "XELOG_GPU PRESENT: swap_texture_view=NULL")
STAMP = re.compile(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\.(\d{3})\]")
SECOND = "%Y-%m-%d %H:%M:%S"


def stamp_of(line):
    """(the second as text, the milliseconds) of a line that starts with a timestamp, or None."""
    match = STAMP.match(line)
    return (match.group(1), int(match.group(2))) if match else None


def read_log(path):
    """What the log holds: the frames, the failures, the unreadable lines, and its own extent."""
    frames = []                 # (second as text, milliseconds)
    failed, unreadable = Counter(), []
    first_line = last_line = None
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            stamp = stamp_of(line) if line.startswith("[") else None
            if stamp:
                if first_line is None:
                    first_line = stamp
                last_line = stamp
            if MARK not in line:
                continue
            reason = next((text for text in FAILED if text in line), None)
            if reason:
                failed[reason[len(MARK) + 1:]] += 1
            elif PRESENTED.search(line) and stamp:
                frames.append(stamp)
            else:
                unreadable.append(f"line {number}: {line.strip()[:120]}")
    return frames, failed, unreadable, first_line, last_line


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


def clock(moment):
    return moment.strftime("%H:%M:%S")


def summarise(name, start, counts, gaps, thresholds):
    """The lines for one segment: `counts` are its seconds in order, `gaps` its intervals in ms."""
    ordered = sorted(counts)
    end = start + timedelta(seconds=len(counts))
    lines = [
        f"segment {name}: {clock(start)} to {clock(end)} ({len(counts)} seconds, "
        f"{sum(counts)} frames)",
        f"   fps        median {median(ordered):.1f}   mean {sum(counts) / len(counts):.1f}   "
        f"min {ordered[0]}   max {ordered[-1]}",
        f"   fps lows   5th percentile {percentile(ordered, 5)}   "
        f"1st percentile {percentile(ordered, 1)}",
    ]
    for threshold in thresholds:
        under = sum(1 for value in counts if value < threshold)
        lines.append(f"   below {threshold:g} fps: {under} of {len(counts)} seconds "
                     f"({100 * under / len(counts):.1f} %), longest run {longest_run(counts, threshold)}")
    empty = sum(1 for value in counts if value == 0)
    lines.append(f"   seconds with no frame: {empty} of {len(counts)}, "
                 f"longest run {longest_run(counts, 1)}")
    if gaps:
        by_gap = sorted(gaps)
        lines.append(f"   interval between frames   median {median(by_gap):.0f} ms   "
                     f"longest {by_gap[-1]:.0f} ms")
    else:
        lines.append("   interval between frames   none: no frame in this segment")
    return lines


def parse_segment(text):
    match = re.fullmatch(r"([^=]+)=(\d{2}:\d{2}:\d{2})?\.\.(\d{2}:\d{2}:\d{2})?", text)
    if not match:
        raise argparse.ArgumentTypeError(f"not NAME=HH:MM:SS..HH:MM:SS: {text}")
    for part in match.group(2, 3):
        if part:
            try:
                datetime.strptime(part, "%H:%M:%S")
            except ValueError:
                raise argparse.ArgumentTypeError(f"not a time of day: {part}") from None
    return match.group(1), match.group(2), match.group(3)


def on_the_logs_clock(time_of_day, log_start):
    """The first moment at or after the log's first line that has this time of day."""
    wanted = datetime.strptime(time_of_day, "%H:%M:%S").time()
    moment = datetime.combine(log_start.date(), wanted)
    return moment if moment >= log_start.replace(microsecond=0) else moment + timedelta(days=1)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--segment", action="append", type=parse_segment, default=[],
                    metavar="NAME=FROM..TO")
    ap.add_argument("--below", action="append", type=float, default=[], metavar="FPS")
    args = ap.parse_args(argv[1:])
    thresholds = sorted(set(args.below), reverse=True) or [55.0, 28.0]

    try:
        frames, failed, unreadable, first_line, last_line = read_log(Path(args.log))
    except OSError as exc:
        print(f"ERROR: the log could not be read: {exc}")
        return 2
    if not frames:
        print("ERROR: the log holds no presentation line that can be read. Was it written at "
              "debug level, and is it a log of the game? This is not a frame rate of zero")
        for line in unreadable[:5]:
            print(f"   unreadable: {line}")
        return 2

    seconds = {text: datetime.strptime(text, SECOND) for text in {second for second, _ in frames}}
    moments = sorted(seconds[second] + timedelta(milliseconds=ms) for second, ms in frames)
    per_second = Counter(seconds[second] for second, _ in frames)
    first_frame, last_frame = moments[0], moments[-1]
    log_start = datetime.strptime(first_line[0], SECOND) + timedelta(milliseconds=first_line[1])
    log_end = datetime.strptime(last_line[0], SECOND) + timedelta(milliseconds=last_line[1])
    # The measured seconds: those strictly between the second of the first frame and the second
    # of the last one. `measured_end` is exclusive.
    measured_start = first_frame.replace(microsecond=0) + timedelta(seconds=1)
    measured_end = last_frame.replace(microsecond=0)

    def stamp(moment):
        return moment.strftime("%Y-%m-%d %H:%M:%S.") + f"{moment.microsecond // 1000:03d}"

    print(f"{len(frames)} presentation lines in {args.log}")
    print(f"   first frame {stamp(first_frame)}   last frame {stamp(last_frame)}")
    print(f"   the log itself runs from {stamp(log_start)} to {stamp(log_end)}")
    if failed:
        print("   frames the renderer says it did NOT present, in no figure below: "
              + ", ".join(f"{count} x {reason}" for reason, count in sorted(failed.items())))
    if measured_end <= measured_start:
        print("ERROR: the frames of this log span less than one whole second between the second "
              "of the first and the second of the last: there is nothing to measure")
        return 1
    print(f"   measured: the {int((measured_end - measured_start).total_seconds())} whole seconds "
          f"from {clock(measured_start)} to {clock(measured_end)}")

    code = 0
    for name, wanted_from, wanted_to in args.segment or [("all", None, None)]:
        start = on_the_logs_clock(wanted_from, log_start) if wanted_from else measured_start
        end = on_the_logs_clock(wanted_to, log_start) if wanted_to else measured_end
        clipped = []
        if start < measured_start:
            clipped.append(f"asked from {clock(start)}, measured from {clock(measured_start)}")
            start = measured_start
        if end > measured_end:
            clipped.append(f"asked to {clock(end)}, measured to {clock(measured_end)}")
            end = measured_end
        if end <= start:
            print(f"segment {name}: EMPTY -- no measured second in it "
                  f"(measured: {clock(measured_start)} to {clock(measured_end)})")
            code = 1
            continue
        if clipped:
            print(f"segment {name}: reaches beyond the measured seconds -- " + "; ".join(clipped))
            code = 1
        length = int((end - start).total_seconds())
        counts = [per_second.get(start + timedelta(seconds=offset), 0) for offset in range(length)]
        # An interval belongs to a segment only when BOTH of its frames are in it. Until
        # 2026-12-11 the condition was on `earlier` alone, so the interval from the last frame of a
        # segment to the first frame AFTER it was counted inside the segment -- which, on the
        # criterion the owner made an anomaly criterion ("intervalle superieur a 500 ms pendant les
        # phases de jeu actif", C4), could have raised an anomaly in active play for a gap that is
        # really the pause at a whistle. The crossing interval is not dropped in silence either: it
        # is reported on its own line, so a real stall at a boundary is still visible. (F-075)
        gaps = [(later - earlier).total_seconds() * 1000
                for earlier, later in zip(moments, moments[1:])
                if start <= earlier < end and later < end]
        crossing = next(((later - earlier).total_seconds() * 1000
                         for earlier, later in zip(moments, moments[1:])
                         if start <= earlier < end <= later), None)
        for line in summarise(name, start, counts, gaps, thresholds):
            print(line)
        if crossing is not None:
            print(f"   interval CROSSING this segment's end: {crossing:.0f} ms -- in NO figure "
                  f"above, because only one of its two frames is in this segment")
    if unreadable:
        print(f"UNREADABLE: {len(unreadable)} presentation line(s) could not be read and are in "
              "no figure above")
        for line in unreadable[:10]:
            print(f"   {line}")
        code = 1
    print("OK: every segment summarised" if code == 0 else "INCOMPLETE: see above")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
