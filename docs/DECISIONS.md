# Decisions

One row per decision, one section per row. Decisions of the technical referential (`fifa2010wc`,
D-001 to D-045) are not repeated here; this register starts fresh with the fork.

| | Decision | State |
|---|---|---|
| F-001 | The reference project becomes CalinGraphics' port; independent recompilation is suspended, not deleted | **Accepted** (2026-12-06) by the owner |
| F-002 | Fork preserving history, the BSD 3-Clause licence and the credits; upstream read-only | **Accepted** (2026-12-06) |
| F-003 | Keep the SDK pinned at `bd833a2`, cherry-pick the SPIR-V exponent-bias fix | **Proposed**, awaiting the owner |
| F-004 | The disc version mismatch is the first blocker; measure the distance between the two images before choosing | **Proposed**, awaiting the owner |
| F-005 | Nix is the Linux build path; the Windows build is kept working as the reference | **Proposed**, awaiting the owner |
| F-006 | The launcher and packaging come after a playable match; Avalonia UI is a candidate, not a commitment | **Proposed**, awaiting the owner |
| F-007 | Acquire the European En/Es/Nl disc the project was built from, rather than re-derive 17 024 addresses against ours | **Proposed**, awaiting the owner |
| F-008 | The pinned SDK's prebuilt PowerPC binutils are made runnable in the Nix build instead of being replaced | **Accepted** (2026-12-06), a build fact |
| F-009 | The five tests this SDK version fails on Linux are listed by name, not excluded | **Accepted** (2026-12-06) |
| F-010 | The four time failures are a Linux nanosecond-range overflow, not a sign error, and are left unfixed | **Accepted** (2026-12-06), measured |
| F-011 | The request to the upstream author about his disc edition is drafted and awaits the owner's word | **Proposed** (2026-12-06) |

## F-001 — The reference project changes

**Decided 2026-12-06 by the owner.**

Independent recompilation of the title is suspended. The reference becomes
`CalinGraphics/fifa-world-cup-2010-recompiled`, and the goal is to carry that project to Linux and
macOS rather than to redo its work.

### What this rests on

The comparative study of the existing projects, done the same day, found a port of the **same game**
that plays matches at 60 fps with **eight** small SDK patches and **thirteen** function-start seeds,
where the referential had accumulated 55 patches and 5 373 seeds. The host code specific to the game
is 16 files, three of which touch a Windows API.

### What is preserved and not touched

The `fifa2010wc` repository, PR 43 unmerged, the eight restorable milestones, the private generated
trees, the diagnostics, the SDK patches, the documentation and the experimental results. That
repository becomes the technical referential this fork draws from.

## F-002 — Fork, licence and attribution

**Decided 2026-12-06 by the owner.**

A clone carrying the whole original history, `LICENSE` and its copyright notice unchanged,
`upstream` configured read-only, `origin` under `mengpo1`. The reference commit `498d18a` is tagged
`upstream-pin-498d18a`. See `docs/UPSTREAM.md`.

## F-003 — Keep the pinned SDK, carry the Vulkan fix onto it

**Proposed 2026-12-06.** Awaiting the owner.

The project pins ReXGlue at `bd833a2` and ships Direct3D 12. Linux and macOS must use Vulkan, and at
that commit the SPIR-V translator reads a texture fetch's exponent adjust from fetch-constant **word
4** instead of **word 3**, scaling every fetch by `2^(LOD-bias bits)`. Another project with a Vulkan
renderer hit it and reported *"the practice-ground player rendered black and the court lines
vanished"*. Upstream fixed it in `71275d3`, two weeks after the pinned commit.

So: keep the pin, because it is the only configuration known to play matches, and cherry-pick the
fix. A 334-commit move to v0.11.0 buys nothing towards a first match and risks the one validated
configuration. `docs/FEASIBILITY.md` §4 carries the comparison.

**Reserve to hold**: that the Vulkan bug *exists* at the pin is read from the source. That it *would
produce* absent or black players in this game is **inferred** from another title's report, not
measured here. The fix is cheap enough that the inference does not need to be settled first, but it
must not be written down as a measurement.

## F-004 — The disc version mismatch comes first

**Proposed 2026-12-06.** Awaiting the owner.

Our two XEX fingerprints differ from the ones the project publishes, and padding does not explain
it. The project's launcher refuses a differing copy by design, and its 17 027 lines of code-pointer
seeds are tied to its own image.

The referential's own audit had already ruled that in this case the configuration *"cannot be
assumed valid"*. It was used anyway, and the measurable consequence is in the referential: 5 373
extra function-start seeds, 1 045 of them four bytes from their neighbour, and 1 146 generated
functions that are a single instruction tail-calling the address four bytes later — function bodies
cut at arbitrary points.

Three routes, in `docs/ROADMAP.md` LOT-01. The recommendation is to **measure the distance between
the two images first** (1–2 days, no risk), because it turns the choice between buying the exact
disc and revalidating the configuration into a decision instead of a guess.

## F-005 — Nix for Linux, Windows kept working

**Proposed 2026-12-06.** Awaiting the owner.

Nix replaces `setup_sdk.ps1` and the SDK build on Linux: the pin, the eight patches and the
cherry-pick become one reproducible expression. The Windows presets and `build.ps1` stay untouched,
because the Windows build is the only one known to play matches and is therefore our reference when
something looks wrong on Linux.

## F-006 — The launcher waits

**Proposed 2026-12-06.** Awaiting the owner.

The game needs the launcher only when no copy is set up. A first match on Linux can read a
configuration file the user wrote. Avalonia UI is the candidate to replace WPF — cross-platform,
XAML, so the two `.xaml` files are a starting point and the C# moves with little change — but
nothing is to be built until a match runs.

## F-007 — Acquire the edition rather than re-derive the addresses

**Proposed 2026-12-06.** Awaiting the owner. Rests on `docs/LOT-01_EXECUTABLE_COMPARISON.md`.

The two copies are **the same game built twice**: nine published instructions of the other
project's image are identical in ours at a uniform `+0x600`, the XAM ordinal `0x279` occurs exactly
once in each, and the database object's `0x6C6D0` size occurs exactly once in ours. But seven entry
points those projects name in prose — seeded by nobody, so the test is clean — all land 48 to 680
bytes **inside** our function bodies. The addresses do not transfer; the code does.

Re-deriving means re-finding the 17 024 code pointers, the function starts, `setjmp`/`longjmp`,
`function_table_base` and the boot fix's hook address. That is the work that left the technical
referential with 5 373 unvalidated seeds and 1 146 one-instruction function fragments. Acquiring the
disc costs the price of a used copy and leaves upstream's configuration valid as it stands, which is
the whole point of the pivot.

The edition is identified in §5.2 of the comparison: Xbox 360 XGD2, Europe, sleeve languages **En,
Es, Nl**, with the two published SHA-256 values as the only certain test. The media id and the
executable version are **not published**, so a cheap intermediate step is to ask the upstream author
for them.

## F-008 — The shipped PowerPC binutils are patched, not replaced

**Decided 2026-12-06**, as a build fact rather than a preference.

At the pinned SDK the PPC instruction tests assemble their fixtures with the `powerpc-none-elf`
binutils the SDK ships in `tools/binutils`. Those are generic Linux binaries: they name
`/lib64/ld-linux-x86-64.so.2` and want `libz.so.1`, so on NixOS they do not start, and the build
fails at `[1010/1542] Assembling instr_add.s` with *cannot execute: required file not found*. The
assembler's path is hard coded at this version, with no variable to override it — v0.11.0 added
`REXGLUE_PPC_BINUTILS_DIR` and a configure-time check precisely because of this.

They are a **custom binutils build with VMX128 support**, which stock binutils does not have, so
replacing them is not an option. The Nix build therefore calls `autoPatchelf` on that directory in
`postPatch` — before the binaries have to work, rather than in the fixup phase that comes too late —
and then refuses to continue if the assembler still does not run.

This is the first concrete Linux portability defect of the pinned SDK, and it is in the build, not
in the game.

## F-009 — The five Linux failures are listed, not skipped

**Decided 2026-12-06.**

With the assembler fixed (F-008) the pinned SDK's suite runs on Linux: **1 672 of 1 677 tests pass**,
and all 164 PowerPC instruction fixtures assemble and pass. Five fail, and all five are upstream
bugs in host time and depfile handling rather than anything to do with this port:

| Test | What it shows |
|---|---|
| `calendar decomposition: NT epoch (1601-01-01)` | decomposes to **2185-07**, a 584-year error |
| `calendar recomposition: decompose then recompose round-trips` | follows from it |
| `calendar recomposition: known dates produce correct FILETIMEs` | follows from it |
| `from_sys then to_sys round-trips for whole-second values` | follows from it |
| `Depfile escapes characters make treats as syntax` | unrelated, depfile quoting |

v0.11.0 fixed them: the technical referential's 2 449 tests pass at that version.

Four `BitStream Write` tests are **skipped** at this version, not failed. Recorded, not acted on.

The comparison itself had a defect worth recording, because it failed in the direction that looks
like a result: `ctest` indents those lines with a **tab**, the first pattern expected spaces, so the
list of observed failures was empty and the build reported "not the five known ones" when they were
exactly the five. The parse now accepts any leading whitespace, and the count of parsed failures is
checked on its own -- an empty list would otherwise make the comparison pass for the wrong reason if
the expected set were ever emptied too.

They are **listed by name and compared as a set**, not passed to `ctest -E`. An exclusion would
hide a sixth failure and would also hide one of these being fixed; comparing the set of failures to
the expected set makes either change break the build. The time bugs are worth watching rather than
patching: nothing in the port's path has been shown to depend on them, and a speculative fix to
upstream's time conversion is exactly the kind of change this project is trying not to make.

## F-010 — The time failures are a range overflow, and they stay unfixed

**Decided 2026-12-06**, on a measurement that corrects an earlier description of mine.

I had called the four time failures a sign error in `from_sys`. **That was wrong.** The sign and the
epoch delta are correct. The defect is that `NtSystemClock` routes 100 ns NT time through
`std::chrono::system_clock`, whose `duration` is **1 ns on libstdc++ and 100 ns on MSVC**. An int64
of nanoseconds spans only **± 292 years** around 1970, and the NT epoch 1601-01-01 is **369 years**
before it, so the intermediate value overflows.

Reproduced outside the SDK, its build and Catch2, by a twenty-line program doing the same
arithmetic: FILETIME `0` round-trips to `184467440737095516`, **the exact value the failing test
reports**, while 1970 and 2021 round-trip exactly.

Three consequences, all of which change the diagnosis:

1. The failures are **specific to Linux and macOS**. The reference Windows build, on this same SDK
   commit, does not have them.
2. They bite only outside roughly **1678–2262**. Every date this game can hold is far inside.
3. The incidence is nonetheless **reachable**: the game imports `RtlTimeToTimeFields` (8 call sites)
   and `RtlTimeFieldsToTime` (8), so a sentinel timestamp of `0` would decompose to **2185-07**
   instead of 1601-01-01.

**Left unfixed.** A correct version has to stop routing NT time through `system_clock` on a 1 ns
platform — a change to shared SDK code, for a defect that touches dates and has no path to a draw or
to absent players. Upstream has already reworked the area, so the SDK move is the better route, after
a match runs. Until then F-009 keeps watch.

## F-011 — The request to the upstream author

**Proposed 2026-12-06.** Awaiting the owner's word before it is sent.

`docs/UPSTREAM_EDITION_REQUEST.md` asks for six things, all metadata: title id, media id, executable
version, commercial reference and barcode, region and languages, and how the two SHA-256 values were
computed. **No file is requested**, and if one is offered it will be declined and the refusal
recorded.

It is on the critical path, not a courtesy: without his media id, version and barcode, the only
field a listing can be judged on is the sleeve's language trio, so a purchase would be a gamble. The
draft also offers him the two defects this study found in the SDK he pins, which seems the least we
can do for a BSD 3-Clause licence that made the fork possible.
