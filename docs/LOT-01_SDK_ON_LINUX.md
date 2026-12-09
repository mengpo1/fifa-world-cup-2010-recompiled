# LOT-01 — The pinned SDK on Linux: the exact test accounting, and the five failures

Measured 2026-12-06 on the build that produced
`/nix/store/2r8ydzhksx4yv7x7cp6kja0xl5yf9pp0-rexglue-sdk-0.10.1`. Nothing was run from the game.

That was the pin with **nine** patches, before the builds were told apart by name. The accounting
below holds unchanged for the nine- and ten-patch reference builds (1 677 tests). The current
build carries patch 0011 and five more tests, all passed: 1 682 tests, 1 673 passed, the same five
failures, the same four skipped (`docs/DECISIONS.md` F-031, F-032).

## 1. The counts, exactly

Parsed from every per-test result line of the ctest log, not from its summary sentence.

| | `ppc.*` | `unit.*` | **total** |
|---|---|---|---|
| Passed | 1 462 | 206 | **1 668** |
| Failed | 0 | 5 | **5** |
| Skipped | 0 | 4 | **4** |
| **Total** | **1 462** | **215** | **1 677** |

ctest's own sentence is `99% tests passed, 5 tests failed out of 1677`. Its "out of" figure counts
the skipped tests, which it then lists separately under *The following tests did not run*; so
`1677 − 5 = 1672` is **not** the number that passed.

> **Correction.** An earlier report said *1 672 of 1 677 pass*. That was 1677 − 5, and it silently
> counted the four skipped tests as passing. The right figures are **1 668 passed, 5 failed, 4
> skipped**.

All 1 462 PowerPC instruction tests pass, from the 164 assembly fixtures the build assembles itself
(see F-008 for why that needed work at all).

The four skipped tests are `BitStream Write preserves surrounding bits`, `BitStream Write 16-bit
value`, `BitStream Write byte-aligned` and `BitStream Write non-byte-aligned`. They are skipped by
the suite itself, not by us. Recorded, not acted on.

## 2. The depfile failure: a bug in the test, with the upstream fix identified

`unit.Depfile escapes characters make treats as syntax`, `tests/unit/codegen/output_stamp_test.cpp`.

At our pinned commit the test reads:

```cpp
CHECK(content.find("has\ space.toml") != std::string::npos);
CHECK(content.find("hash\#.toml") != std::string::npos);
```

`"\ "` and `"\#"` are not escapes in C++: they are a space and a `#`. The depfile writer correctly
emits `has\ space.toml`, with a real backslash, so the test looks for the wrong string.

Upstream fixed exactly that, in the test alone:

| | |
|---|---|
| Commit | `b9318caba862b0bcb793d3f7a343063737100bee` |
| Author | Tom <1568512+tomcl7@users.noreply.github.com> |
| Date | **2026-09-30**, the day *before* our pin |
| Subject | `test(codegen): fix backslash escaping in the depfile test` |
| Change | two lines, `"has\ space"` → `"has\\ space"` |

It is **not an ancestor of `bd833a2`** (verified with `git merge-base --is-ancestor`): it landed on a
side branch and reached the main line after our pin. So the buggy lines are present at our commit
by accident of merge order, not by choice.

**Provenance: upstream, pre-dating our pin, fixed in the test. Incidence on the port: none** — the
depfile writer is correct; only its test is wrong.

## 3. The four time failures: a Linux-only overflow, reproduced independently

`calendar decomposition: NT epoch (1601-01-01)`, `calendar recomposition: decompose then recompose
round-trips`, `calendar recomposition: known dates produce correct FILETIMEs`, and `from_sys then
to_sys round-trips for whole-second values` — all four in `tests/unit/core/chrono_test.cpp`.

### 3.1 None of our patches can be the cause

The nine patches touch 23 files. **None** is `include/rex/chrono/chrono.h`, `tests/unit/core/*` or
`tests/unit/codegen/output_stamp_test.cpp`. Checked by listing every `+++ b/` line of the series.

### 3.2 The mechanism, measured

`NtSystemClock` keeps time in **100 ns** ticks, like a Windows FILETIME. `to_sys` converts to
`std::chrono::system_clock::time_point` and `from_sys` converts back.

`std::chrono::system_clock::duration` is **not the same type on every platform**:

| | tick | int64 span around 1970 |
|---|---|---|
| libstdc++ / libc++ (Linux, macOS) | **1 ns** | **± 292 years** |
| MSVC (Windows) | 100 ns | ± 29 000 years |

The NT epoch, 1601-01-01, is **369 years** before 1970. On Linux it therefore **cannot be
represented** in the intermediate `system_clock` value at all, and the cast overflows.

### 3.3 Reproduced outside the SDK, to the digit

A twenty-line standalone program performing the same arithmetic as the header, compiled with the
same clang and run outside the SDK's build and test framework:

```
host system_clock tick: 1/1000000000 s   FILETIME tick: 1/10000000 s
representable span of int64 ticks at that resolution: +/- 292 years
unix_epoch_delta = -11644473600 s

FILETIME                    0 -> round trip   184467440737095516  DIFFERS
FILETIME   116444736000000000 -> round trip   116444736000000000  same   (1970-01-01)
FILETIME   132223104000000000 -> round trip   132223104000000000  same   (2021-01-01)
```

`184467440737095516` is **the exact value the failing test reported**. The reproduction is
independent of the SDK, of its build and of Catch2, and it also shows that real dates round-trip
**exactly**.

### 3.4 What this changes about the diagnosis

- The failures are **platform-specific to Linux and macOS**, not generic bugs. The reference Windows
  build, on this same SDK commit, does not have them: MSVC's `system_clock` tick is 100 ns.
- They bite only for FILETIME values **outside roughly 1678–2262**. Every date the game can
  plausibly hold is far inside that window.
- The sign and the epoch delta in the header are **correct**. My earlier description of a "sign
  error" was wrong; the defect is a representable-range overflow, and it is measured above.

### 3.5 The incidence on the port, bounded

The two conversions are reachable from guest code through two kernel exports, and this game
**imports both**:

| Export | Call sites in the generated code | What it does |
|---|---|---|
| `RtlTimeToTimeFields` | 8 | decomposes a FILETIME into year, month, day, … |
| `RtlTimeFieldsToTime` | 8 | the reverse, and it calls the overflowing `from_sys` |
| `KeQuerySystemTime` | 13 | the current time; goes through `from_file_time`, which is unaffected |

So the incidence is **real and reachable, and confined to extreme values**. The realistic case is a
sentinel: a title that passes `0` — an unset timestamp — through `RtlTimeToTimeFields` gets a wrong
date (the test shows **2185-07** where the console gives 1601-01-01) instead of a refusal. Dates in
the 2010s are converted correctly.

**No path from this to absent players or to a failed draw.** It is a date defect, and it belongs on
the watch list rather than in the critical path.

### 3.6 What is not done, and why

No fix is proposed here. A correct version has to stop routing NT time through
`std::chrono::system_clock` on a 1 ns platform, which is a change to shared SDK code on behalf of a
problem that affects dates only. Upstream has already reworked this area (`0134d55 feat(kernel):
format XAM dates and times from a filetime on POSIX`, `993bfb4 fix(xam): store and compare FILETIME
with the high word first`), so the better route is the SDK move, once a match runs.

Until then the five failures stay listed by name and compared as a set (F-009), so the day one of
them changes, the build says so.
