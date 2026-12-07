#!/usr/bin/env python3
"""Tests for tools/summarise_perf_log.py, on synthetic logs.

The figures are checked against values worked out by hand, and the refusals are checked harder:
a log with no perf line, an unreadable perf line and an empty segment must each fail to pass.

    python3 tools/test_summarise_perf_log.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "summarise_perf_log.py"
failures = []


def perf(fps, ms=None, draws=400, prefix="[2026-01-01 10:00:00.000] [info] "):
    ms = 1000 / fps if ms is None else ms
    return f"{prefix}perf: {fps:.1f} fps ({ms:.2f} ms/frame, {draws} draws)"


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

    # Ten samples whose statistics are easy to do by hand: 60 x6, 50, 40, 30, 20.
    values = [60, 60, 60, 50, 60, 40, 30, 20, 60, 60]
    log = root / "ten.log"
    log.write_text("\n".join(
        ["[info] fifawc10: unclipped draws on CPU=true, invalid fetch constants=true, frame limit=0"]
        + [perf(v, draws=100 + i) for i, v in enumerate(values)]
        + ["[error] something else entirely", "a line that mentions performance but is not one"])
        + "\n", encoding="utf-8")
    expect("ten samples, the whole log", run(log), 0,
           "10 perf samples", "segment all: samples 1 to 10 (10 samples",
           "median 60.0", "mean 50.0", "min 20.0", "max 60.0",
           "5th percentile 20.0", "1st percentile 20.0",
           "draws      median 104   max 109",        # (104 + 105) / 2 = 104.5, shown as 104
           "below 55 fps: 4 of 10 samples (40.0 %), longest run 3",
           "below 28 fps: 1 of 10 samples (10.0 %), longest run 1",
           "OK: every segment summarised")

    # Segments are inclusive and numbered from 1.
    expect("two segments", run(log, "--segment", "start=1:3", "--segment", "dip=6:8"), 0,
           "segment start: samples 1 to 3 (3 samples", "segment dip: samples 6 to 8 (3 samples",
           "min 20.0   max 40.0", "below 55 fps: 3 of 3 samples (100.0 %), longest run 3")
    expect("a segment to the end", run(log, "--segment", "tail=9:"), 0,
           "segment tail: samples 9 to 10 (2 samples", "median 60.0")
    expect("thresholds of one's own", run(log, "--below", "45", "--below", "59.5"), 0,
           "below 59.5 fps: 4 of 10", "below 45 fps: 3 of 10 samples (30.0 %), longest run 3",
           absent=("below 55 fps", "below 28 fps"))

    # A hundred samples: nearest-rank percentiles are the 5th and the 1st lowest.
    hundred = root / "hundred.log"
    hundred.write_text("\n".join(perf(float(v)) for v in range(1, 101)) + "\n", encoding="utf-8")
    expect("percentiles by nearest rank", run(hundred), 0,
           "5th percentile 5.0", "1st percentile 1.0", "median 50.5")

    # The prefix does not matter, and neither does its absence.
    bare = root / "bare.log"
    bare.write_text("perf: 30.0 fps (33.33 ms/frame, 12 draws)\n"
                    "12:00:01 | INFO | T3 | perf: 30.0 fps (33.33 ms/frame, 14 draws)\n", encoding="utf-8")
    expect("no prefix, and another prefix", run(bare), 0, "2 perf samples", "median 30.0",
           "draws      median 13   max 14")

    # What must not pass.
    silent = root / "silent.log"
    silent.write_text("[info] the game started\n[info] the game stopped\n", encoding="utf-8")
    expect("a log with no perf line", run(silent), 2, "no perf line", "not a frame rate of zero")
    expect("a log that does not exist", run(root / "missing.log"), 2, "could not be read")
    empty = root / "empty.log"
    empty.write_text("", encoding="utf-8")
    expect("an empty log", run(empty), 2, "no perf line")

    broken = root / "broken.log"
    broken.write_text("\n".join([perf(60), "[info] perf: inf fps (0.00 ms/frame, 0 draws)",
                                 "[info] perf: 60.0 fps (16.67 ms/frame, many draws)",
                                 "[info] perf: sixty fps", perf(60)]) + "\n", encoding="utf-8")
    expect("perf lines that cannot be read", run(broken), 1,
           "2 perf samples", "UNREADABLE: 3 perf line(s)", "INCOMPLETE",
           absent=("OK: every segment",))
    only_broken = root / "only-broken.log"
    only_broken.write_text("[info] perf: nan fps (nan ms/frame, 0 draws)\n", encoding="utf-8")
    expect("nothing but an unreadable perf line", run(only_broken), 2, "no perf line", "unreadable:")

    expect("a segment past the end", run(log, "--segment", "late=11:20"), 1,
           "segment late: EMPTY", "INCOMPLETE")
    expect("a segment that runs past the end", run(log, "--segment", "long=8:20"), 1,
           "asked for samples up to 20, the log ends at 10", "segment long: samples 8 to 10")
    expect("a segment numbered from zero", run(log, "--segment", "zero=0:3"), 2)
    expect("a segment that ends before it starts", run(log, "--segment", "back=5:2"), 2)
    expect("a segment that is not one", run(log, "--segment", "nonsense"), 2)

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the figures are the hand-worked ones, and a log without perf lines, an unreadable "
      "line and an empty segment each fail to pass")
