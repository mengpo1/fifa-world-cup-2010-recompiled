#!/usr/bin/env python3
"""Tests for tools/summarise_present_log.py, on synthetic logs.

The figures are checked against values worked out by hand, and the refusals are checked harder:
a log with no presentation line, a presentation line that cannot be read, an empty segment and a
segment that reaches beyond what the log can measure must each fail to pass. A second without a
frame must be a sample of zero, not a missing sample.

    python3 tools/test_summarise_present_log.py
"""

import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "summarise_present_log.py"
failures = []


def at(moment):
    return moment.strftime("[%Y-%m-%d %H:%M:%S.") + f"{moment.microsecond // 1000:03d}]"


def frame(moment):
    return (f"{at(moment)} [debug] [gpu] [t17] XELOG_GPU PRESENT: swap_texture_view=0x7f00dead "
            "packet_size=1280x720 src_size=1280x720 src_unscaled=1280x720 "
            "guest_output_size=1280x720 format=6")


def other(moment, text="[info] [core] something that is not a frame"):
    return f"{at(moment)} {text}"


def frames_in(second, count, first_ms=0):
    """`count` frames spread evenly over one second, the first at `first_ms`."""
    step = (1000 - first_ms) / count
    return [frame(second + timedelta(milliseconds=first_ms + round(i * step))) for i in range(count)]


def run(path, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), str(path), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, result, want_code, *needles, absent=()):
    code, out = result
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
        return
    for needle in needles:
        if needle not in out:
            failures.append(f"{name}: the output does not say '{needle}'\n      {out.strip()}")
    for needle in absent:
        if needle in out:
            failures.append(f"{name}: the output says '{needle}' and should not")


with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    t0 = datetime(2026, 1, 1, 10, 0, 0)

    def sec(n):
        return t0 + timedelta(seconds=n)

    # Seven seconds, the first and the last partial:
    #   :00  3 frames from .500 (partial)      :04  0 frames -- a stall
    #   :01 60   :02 60   :03 30               :05 60        :06  2 frames (partial)
    # Measured: :01 to :05, five samples 60 60 30 0 60 = 210 frames.
    lines = [other(sec(0) - timedelta(seconds=5), "[info] [core] the log starts before any frame")]
    lines += frames_in(sec(0), 3, first_ms=500)
    lines += frames_in(sec(1), 60) + frames_in(sec(2), 60) + frames_in(sec(3), 30)
    lines += [other(sec(4) + timedelta(milliseconds=500))]
    lines += frames_in(sec(5), 60) + frames_in(sec(6), 2)
    lines += [other(sec(9), "[info] [core] the log ends after the last frame")]
    log = root / "seven.log"
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # The last frame of :03 is at .967 and the first of :05 at .000: 1033 ms between them.
    expect("the whole log", run(log), 0,
           "215 presentation lines",
           "first frame 2026-01-01 10:00:00.500   last frame 2026-01-01 10:00:06.500",
           "the log itself runs from 2026-01-01 09:59:55.000 to 2026-01-01 10:00:09.000",
           "measured: the 5 whole seconds from 10:00:01 to 10:00:06",
           "segment all: 10:00:01 to 10:00:06 (5 seconds, 210 frames)",
           "median 60.0   mean 42.0   min 0   max 60",
           "5th percentile 0   1st percentile 0",
           "below 55 fps: 2 of 5 seconds (40.0 %), longest run 2",
           "below 28 fps: 1 of 5 seconds (20.0 %), longest run 1",
           "seconds with no frame: 1 of 5, longest run 1",
           "longest 1033 ms",
           "OK: every segment summarised",
           absent=("did NOT present", "UNREADABLE"))

    # FROM is inclusive and TO exclusive, on the log's own clock.
    expect("two segments by time of day",
           run(log, "--segment", "steady=10:00:01..10:00:03", "--segment", "dip=10:00:03..10:00:05"), 0,
           "segment steady: 10:00:01 to 10:00:03 (2 seconds, 120 frames)",
           "segment dip: 10:00:03 to 10:00:05 (2 seconds, 30 frames)",
           "median 15.0   mean 15.0   min 0   max 30",
           "seconds with no frame: 1 of 2, longest run 1")
    expect("a segment to the end", run(log, "--segment", "tail=10:00:05.."), 0,
           "segment tail: 10:00:05 to 10:00:06 (1 seconds, 60 frames)")
    expect("a segment from the start", run(log, "--segment", "head=..10:00:02"), 0,
           "segment head: 10:00:01 to 10:00:02 (1 seconds, 60 frames)")
    expect("thresholds of one's own", run(log, "--below", "31", "--below", "61"), 0,
           "below 61 fps: 5 of 5 seconds (100.0 %), longest run 5",
           "below 31 fps: 2 of 5 seconds (40.0 %), longest run 2",
           absent=("below 55 fps", "below 28 fps"))

    # A stall in which nothing at all is logged is still two samples of zero.
    silent = root / "silent.log"
    silent.write_text("\n".join(frames_in(sec(0), 30) + frames_in(sec(1), 30)
                                + frames_in(sec(4), 30) + frames_in(sec(5), 30)) + "\n",
                      encoding="utf-8")
    expect("seconds in which nothing was logged", run(silent), 0,
           "segment all: 10:00:01 to 10:00:05 (4 seconds, 60 frames)",
           "seconds with no frame: 2 of 4, longest run 2",
           "below 28 fps: 2 of 4 seconds (50.0 %), longest run 2")

    # A segment that reaches beyond the measured seconds is summarised, and does not pass.
    expect("a segment reaching past the last frame", run(log, "--segment", "late=10:00:04..10:00:30"), 1,
           "segment late: reaches beyond the measured seconds -- asked to 10:00:30, measured to 10:00:06",
           "segment late: 10:00:04 to 10:00:06 (2 seconds, 60 frames)", "INCOMPLETE: see above",
           absent=("OK: every segment",))
    expect("a segment reaching before the first frame", run(log, "--segment", "early=09:59:58..10:00:02"), 1,
           "segment early: reaches beyond the measured seconds", "INCOMPLETE: see above")
    expect("a segment wholly outside", run(log, "--segment", "none=10:00:20..10:00:30"), 1,
           "segment none: EMPTY", "INCOMPLETE: see above", absent=("OK: every segment",))
    expect("a segment of no length", run(log, "--segment", "nil=10:00:03..10:00:03"), 1,
           "segment nil: EMPTY", "INCOMPLETE: see above")

    # The lines by which the renderer says a frame was not presented are counted apart.
    refused = root / "refused.log"
    refused.write_text("\n".join(
        lines
        + [other(sec(2), "[error] [gpu] [t17] XELOG_GPU PRESENT: swap_texture_view=NULL"),
           other(sec(2), "[error] [gpu] [t17] XELOG_GPU PRESENT: swap_texture_view=NULL"),
           other(sec(3), "[error] [gpu] [t17] XELOG_GPU PRESENT: NO PRESENTER"),
           other(sec(3), "[error] [gpu] [t17] XELOG_GPU PRESENT: BeginSubmission FAILED")]) + "\n",
        encoding="utf-8")
    expect("frames the renderer did not present", run(refused), 0,
           "215 presentation lines",
           "did NOT present, in no figure below: 1 x BeginSubmission FAILED, 1 x NO PRESENTER, "
           "2 x swap_texture_view=NULL",
           "segment all: 10:00:01 to 10:00:06 (5 seconds, 210 frames)")

    # Two threads write out of order: the figures do not depend on the order of the lines.
    shuffled = root / "shuffled.log"
    shuffled.write_text("\n".join(lines[:1] + lines[1:-1][::-1] + lines[-1:]) + "\n", encoding="utf-8")
    expect("lines out of order", run(shuffled), 0,
           "segment all: 10:00:01 to 10:00:06 (5 seconds, 210 frames)",
           "median 60.0   mean 42.0   min 0   max 60", "longest 1033 ms")

    # A hundred measured seconds holding 1 to 100 frames: nearest-rank percentiles.
    hundred = root / "hundred.log"
    rows = frames_in(sec(0), 1)
    for n in range(1, 101):
        rows += frames_in(sec(n), n)
    rows += frames_in(sec(101), 1)
    hundred.write_text("\n".join(rows) + "\n", encoding="utf-8")
    expect("percentiles by nearest rank", run(hundred), 0,
           "(100 seconds, 5050 frames)", "5th percentile 5   1st percentile 1", "median 50.5")

    # A log that crosses midnight: a time of day before the log's first line is the next day's.
    night = root / "night.log"
    late = datetime(2026, 1, 1, 23, 59, 57)
    rows = []
    for n in range(8):                                   # 23:59:57 ... 00:00:04
        rows += frames_in(late + timedelta(seconds=n), 30)
    night.write_text("\n".join(rows) + "\n", encoding="utf-8")
    expect("across midnight", run(night, "--segment", "after=00:00:00..00:00:03",
                                  "--segment", "over=23:59:59..00:00:01"), 0,
           "measured: the 6 whole seconds from 23:59:58 to 00:00:04",
           "segment after: 00:00:00 to 00:00:03 (3 seconds, 90 frames)",
           "segment over: 23:59:59 to 00:00:01 (2 seconds, 60 frames)")

    # A presentation line that cannot be read is in no figure, and the run does not pass.
    broken = root / "broken.log"
    broken.write_text("\n".join(
        lines + ["XELOG_GPU PRESENT: swap_texture_view=0x7f00dead packet_size=1280x720 with no timestamp",
                 other(sec(2), "[debug] [gpu] [t17] XELOG_GPU PRESENT: something this script does not know")])
        + "\n", encoding="utf-8")
    expect("unreadable presentation lines", run(broken), 1,
           "215 presentation lines", "UNREADABLE: 2 presentation line(s)", "INCOMPLETE: see above",
           absent=("OK: every segment",))

    # No presentation line at all is not a frame rate of zero.
    quiet = root / "quiet.log"
    quiet.write_text("\n".join(other(sec(n)) for n in range(20))
                     + "\n[2026-01-01 10:00:05.000] [info] perf: 60.0 fps (16.67 ms/frame, 400 draws)\n",
                     encoding="utf-8")
    expect("a log with no presentation line", run(quiet), 2,
           "holds no presentation line", "not a frame rate of zero", absent=("OK:", "segment all"))
    only_failures = root / "only_failures.log"
    only_failures.write_text(
        "\n".join(other(sec(n), "[error] [gpu] [t17] XELOG_GPU PRESENT: NO PRESENTER") for n in range(5))
        + "\n", encoding="utf-8")
    expect("a log with refusals only", run(only_failures), 2, "holds no presentation line",
           absent=("OK:",))

    # Frames that do not span one whole second give nothing to measure.
    brief = root / "brief.log"
    brief.write_text("\n".join(frames_in(sec(0), 10) + frames_in(sec(1), 10)) + "\n", encoding="utf-8")
    expect("less than a whole second between first and last", run(brief), 1,
           "there is nothing to measure", absent=("OK:", "segment all"))

    expect("a log that is not there", run(root / "absent.log"), 2, "could not be read",
           absent=("OK:",))

    # THE INTERVAL RULE THE DOCSTRING STATES (F-075): an interval belongs to a segment only when
    # BOTH of its requests fall inside it, and the one that crosses the segment's end is printed on
    # its own line, in no figure of the segment.
    #   :00 partial   :01 60   :02 60, the last at .983   then NOTHING until :03.800 -- 817 ms
    #   :03 10 requests from .800, 20 ms apart   :04 60   :05 partial
    cross = root / "crossing.log"
    cl = frames_in(sec(0), 2, first_ms=500) + frames_in(sec(1), 60) + frames_in(sec(2), 60)
    cl += frames_in(sec(3), 10, first_ms=800) + frames_in(sec(4), 60) + frames_in(sec(5), 2)
    cross.write_text("\n".join(cl) + "\n", encoding="utf-8")
    expect("the gap that crosses a segment's end is not charged to the segment",
           run(cross, "--segment", "a=10:00:01..10:00:03"), 0,
           "(2 seconds, 120 frames)", "longest 17 ms",
           "interval CROSSING this segment's end: 817 ms", absent=("longest 817 ms",))
    expect("nor to the segment that follows it",
           run(cross, "--segment", "b=10:00:03..10:00:05"), 0,
           "(2 seconds, 70 frames)", "longest 20 ms", absent=("817 ms",))
    expect("and it IS an interval of a segment that holds both of its requests",
           run(cross), 0, "longest 817 ms")

    # A segment that is not NAME=HH:MM:SS..HH:MM:SS is a usage error, not a silent whole-log run.
    expect("sample numbers instead of times", run(log, "--segment", "a=1:3"), 2,
           "not NAME=HH:MM:SS..HH:MM:SS", absent=("segment all",))
    expect("a time that is not one", run(log, "--segment", "a=25:00:00..26:00:00"), 2,
           "not a time of day", absent=("segment all",))

if failures:
    print(f"FAILED: {len(failures)} check(s)")
    for failure in failures:
        print("   " + failure)
    sys.exit(1)
print("OK: the figures are the hand-worked ones; a second without a frame is a sample of zero; an "
      "interval is counted in a segment only when both of its requests are in it, and the one "
      "crossing the segment's end is reported apart; and "
      "a log without presentation lines, an unreadable line, an empty segment and a segment beyond "
      "the measured seconds each fail to pass")
