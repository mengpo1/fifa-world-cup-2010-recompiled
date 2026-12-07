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
| F-007 | Acquire the European En/Es/Nl disc the project was built from, rather than re-derive 17 024 addresses against ours | **Superseded** (2026-12-06) by **F-020** |
| F-008 | The pinned SDK's prebuilt PowerPC binutils are made runnable in the Nix build instead of being replaced | **Accepted** (2026-12-06), a build fact |
| F-009 | The five tests this SDK version fails on Linux are listed by name, not excluded | **Accepted** (2026-12-06) |
| F-010 | The four time failures are a Linux nanosecond-range overflow, not a sign error, and are left unfixed | **Accepted** (2026-12-06), measured |
| F-011 | The request to the upstream author about his disc edition is drafted and awaits the owner's word | **Proposed** (2026-12-06) |
| F-012 | A test run is checked for completeness against two independent records and ctest's exit code, not trusted | **Accepted** (2026-12-06) |
| F-013 | Every verification tool carries tests that prove it refuses what it must | **Accepted** (2026-12-06) |
| F-014 | The SDK output installs a normalised verdict list instead of ctest's timing-bearing logs, so the build is bit reproducible | **Accepted** (2026-12-06), **verified** |
| F-015 | A second Vulkan backport is prepared and **not** registered: the pinned SDK skips requesting the shared memory range for a vertex fetch whose address and size are unchanged | **Proposed** (2026-12-06), awaiting the owner |
| F-016 | The reference edition is version 0.0.0.2, Media ID 24473D52; ours is 0.0.0.3, 6CCD3565 — the same PAL release, built twice | **Established** (2026-12-06) |
| F-017 | Re-deriving the pointer configuration costs 1.4 seconds with upstream's own tools, not days; `default.xex`'s transfers exactly, `fifadllzf.xex`'s does not | **Measured** (2026-12-06) |
| F-018 | F-015 is corroborated independently by the third port, on the other renderer | **Measured** (2026-12-06); the arbitrage is still the owner's |
| F-019 | CalinGraphics remains the reference project; the third port contributes identity, method and corroboration, not a base | **Proposed** (2026-12-06) |
| F-020 | **Replaces F-007**: our own 0.0.0.3 copy is kept and its configuration rebuilt; the search for another disc is abandoned | **Accepted** (2026-12-06) by the owner |
| F-021 | Patch 0010 is registered, extended to the Direct3D side as upstream did, with a build-time check and a nine-patch reference kept buildable | **Accepted** (2026-12-06) |
| F-022 | `setjmp` and `longjmp` for our edition are derived from our own image: `0x8283D260` and `0x8283D530` | **Measured** (2026-12-06) |
| F-023 | `function_table_base` carries over because the quantities it is derived from were measured identical, not because it is upstream's | **Reasoned** (2026-12-06) |
| F-024 | Ten function boundaries declared one by one with their evidence; a seed is never added to silence a diagnostic | **Accepted** (2026-12-06) |
| F-025 | `luaD_throw` for our edition is `0x82965DC8`, found through the callers of our own `longjmp` | **Measured** (2026-12-06) |
| F-026 | Upstream's boot fix gets **no** hook in our edition: its target is not a function here and nobody knows whether we fault there | **Accepted** (2026-12-06) |
| F-027 | A first Linux executable for our edition exists, with zero undefined symbols | **Done** (2026-12-06) |
| F-028 | **The first playable match under Linux**, validated by the owner on 2026-12-07; the state is snapshotted as a milestone | **Validated** (2026-12-07) |
| F-029 | Route A: a correctly named link beside the executable and `LD_LIBRARY_PATH` for the game process only | **Accepted** (2026-12-07) |
| F-030 | Route B is prepared as patch 0011 with its own tests and is **not** integrated | **Proposed** (2026-12-07) |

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

The two copies are **the same game built twice**. Of the **thirteen** instructions the other
project published from its own image, **eleven are identical in ours** at a displacement of `+0x600`
and the remaining two are the same branch instruction with a different target — and those two
targets give the second measurement: one drifts by **`+0x600`** like the stream around it, the other,
into the import thunk region, by **`+0x20`**. So the displacement is **measured at two values in two
regions**, not inferred from one.

Supporting content: the XAM ordinal `0x279` occurs exactly once in each image, and the database
object's `0x6C6D0` size occurs exactly once in ours, in `r3`, as an allocation size.

Against that, seven entry points those projects name in prose — seeded by neither configuration, so
the test is clean — all land 48 to 680 bytes **inside** our function bodies, none at a start.

**What this does and does not establish.** It establishes that the *code* is the same build of the
same source and that the *addresses* are displaced by amounts that vary by region. It does **not**
establish that any function, structure layout or configuration entry is compatible: thirteen
matching instructions out of roughly 4.8 million, however distinctive their constants, are a sample.
Compatibility of the configuration is settled only by the acceptance test of
`docs/LOT-02_PROTOCOL.md` §1.2, on a disc in hand.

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

With the assembler fixed (F-008) the pinned SDK's suite runs on Linux. Of **1 677** tests,
**1 668 pass, 5 fail and 4 are skipped** — the skipped ones are not passes, and ctest's
`5 tests failed out of 1677` counts them inside its "out of" figure, so `1677 − 5` overstates what
passed. All 1 462 PowerPC instruction tests pass, from the 164 fixtures the build assembles itself.

The five failures are upstream bugs in host time and depfile handling rather than anything to do
with this port:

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

## F-012 — A test run is counted, not trusted

**Decided 2026-12-06**, in answer to the independent review's R-02 and R-06.

A green suite is not evidence on its own. ctest can report success having run a fraction of its
tests, and its summary sentence counts the skipped ones inside its "out of" figure — which is
exactly how an earlier report of mine turned `1677 − 5` into a claim that 1 672 tests passed, when
1 668 did and 4 were skipped.

`tools/check_ctest.py` therefore reads **two independent records** of the same run — the console log
and the JUnit report — requires them to agree with each other, and compares both to figures given on
the command line, together with ctest's own exit code. The build fails if the log and the report
disagree, if either is short of 1 677 results, if the counts are not 1 668 / 5 / 4, if the failing
tests are not the five known ones **by name**, if one of those five starts passing, or if ctest's
exit code contradicts the expectation.

Verified end to end on the build of 2026-12-06: `ctest exited with 8`, and the checker reports
*1677 tests, 1668 passed, 5 failed as expected, 4 skipped; the log and the JUnit report agree*.

**The five failures are never counted as passes**, here or anywhere in these documents.

## F-013 — A verification tool without tests is not a verification

**Decided 2026-12-06**, in answer to R-05.

Each tool now carries a suite that proves it **refuses** what it must, because a guard that only ever
accepts cannot be told apart from no guard:

| Tool | Its tests |
|---|---|
| `check_no_game_data.py` | every rule has a case it refuses and a case it accepts; a throwaway git repository with a tracked XEX, and another with a tracked symlink, are both refused by the real script; outside a repository the script reports an error instead of success |
| `check_ctest.py` | an honest run is accepted, and **twelve** perturbations of it are each refused — a missing result, a wrong declared total, one failure too many or too few, a different test failing, wrong pass or skip counts, figures that do not add up, an exit code that contradicts, a JUnit report that disagrees with the log, and an unreadable record |
| `check_edition.py` | a synthetic XEX header is read back field by field; five malformed headers are refused; a matching pair is accepted and a one-byte change flips the verdict; a missing module is an error, not a verdict |

Two rules came out of this, both as code rather than intention:

1. **A read error is a refusal.** A check that cannot see a file must not report that file as clean.
2. **Sizes come from the index, never from HEAD.** The first version read `HEAD:<path>`, so every
   file tracked but not yet committed was refused for want of a size it was looking for in the wrong
   place — found by running the guard on this very commit, and pinned by a test.

`check_edition.py` was also validated against the owner's own copy: it re-derives, from the plaintext
headers alone, every figure the J0 identification report recorded — title id, media id, version,
both load addresses, both image sizes, the end of each image and the region flags.

## F-014 — The SDK build is reproducible once the clock is out of its output

**Decided 2026-12-06**, on a measurement asked for by the LOT-01 mandate.

`nix build .#rexglue-sdk --rebuild` reported the output as **not deterministic**. Running it again
with `--keep-failed` and diffing the two builds of the **same derivation** — the first diff of mine
compared two *different* derivations and so measured nothing — gives the whole answer:

```
first/share/rexglue-sdk/test-results/ctest-junit.xml  differs
first/share/rexglue-sdk/test-results/ctest.log        differs
2 differences in the whole output
```

**Two files, both of them the record of the test run.** Every binary, every library, every header
and every CMake file is **bit identical** between two independent builds. ctest's log and JUnit
report carry a duration for each test and the order a parallel runner happened to finish in, so they
cannot be reproducible, by construction.

Keeping them would mean `--rebuild` always fails, and a check that is always red cannot report a
regression. So what is installed is a **normalised verdict list**: one sorted line per test, its
verdict and its name, with the durations gone. That is the part which is evidence — which tests ran
and what each one did — and it is reproducible. The install refuses to continue if the list does not
hold exactly 1 677 lines, so the record cannot silently shrink.

**Verified 2026-12-06**: with the verdict list installed in place of the raw logs,
`nix build .#rexglue-sdk --rebuild` returns **0** and the log carries no determinism complaint. The
installed list holds exactly 1 677 lines — 1 668 `Passed`, 5 `Failed`, 4 `Skipped` — and names the
five failures.

Getting there took one more correction. The first version of the list came from a `sed` of my own
and was **short by nine lines**: ctest prefixes failures and skips with `***`, which the pattern did
not match, so the install refused itself with *"holds 1668 tests, expected 1677"* — the check working
as intended on its author. The list now comes from `check_ctest.py`'s parser, the one its twelve
perturbation tests already cover, rather than from a second regular expression.

**What this does and does not say.** It says the compiler, the linker and this derivation produce
the same bytes twice on this machine. It does **not** say the build is reproducible across machines
or across nixpkgs revisions; that is a different claim and has not been measured.

## F-015 — A stale cache on the Vulkan vertex path, prepared and not applied

**Proposed 2026-12-06.** Awaiting the owner. **Not registered** in the patch list: the file is
`patches/rexglue-sdk/0010-request-the-range-when-a-vertex-fetch-goes-out-of-sync.patch.prepared`,
named so that no glob and no build picks it up.

Reading the four upstream Vulkan fixes that `docs/FEASIBILITY.md` §4 listed from their subjects
alone found one that matters and corrected the list:

| Upstream commit | What it actually is |
|---|---|
| `cf75b89` *request the shared memory range when a vertex fetch goes out of sync* | **a real defect on the Vulkan path at our pin** — see below |
| `11539bc` *skip render targets for draws whose depth test never passes* | Vulkan, plus a new `draw_state.h` and tests; a correctness and performance fix for a symptom we have not seen |
| `8f83821` *bind the Vulkan tessellation system constants correctly* | a 197-line refactor into a new file, plus tests; only reachable if the title uses tessellation |
| `0d5178c` *write the SV_SampleIndex semantic for sample rate memexport pixel shaders* | **touches the DXBC translator only.** Direct3D, not Vulkan. My §4 list was wrong to include it |

### The defect

At our pin, `src/graphics/vulkan/command_processor.cpp` keeps a per-fetch `VertexBufferState` and,
when a vertex fetch constant's address and size are unchanged, marks the buffer in sync and
`continue`s — **skipping `shared_memory_->RequestRange(...)` entirely**:

```cpp
VertexBufferState& state = vertex_buffer_states_[vfetch_index];
if (state.address == vfetch_constant.address && state.size == vfetch_constant.size) {
  vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;
  continue;                     // the range is never requested again
}
```

The address and the size are not what goes stale: the **contents** are. If the guest wrote to that
range and the shared memory was invalidated, nothing re-uploads it, and the draw reads what the GPU
side happens to hold. Upstream's fix deletes the cache so the range is always requested; it closes
issue #510.

### Why it is prepared rather than applied

The mechanism has a plausible path to **geometry that is not drawn**, which is the symptom this
whole project exists to avoid. But nothing has been observed: no Vulkan run has been made with this
configuration, and F-003 authorised **one** backport, not a programme of them. So the patch is
written, adapted to the pinned tree's paths and member names, and verified to apply cleanly — and it
is one line in the derivation away from being active, the day the owner wants it or the day a first
launch shows missing geometry.

`11539bc` and `8f83821` are **not** prepared. Their contents have now been read, which is more than
§4 could say, and neither matches an observed symptom.

## F-016 — The two editions are the same release, built twice

**Established 2026-12-06** from `RamiChaaben8/Fifa_World_Cup_2010_PC_Port` (MIT), which publishes
what CalinGraphics never did — and whose two module hashes are character for character
CalinGraphics' expected values, so both are built from the same disc.

| | Reference | Ours |
|---|---|---|
| Title ID | `454108E4` | `454108E4` |
| Media ID | `24473D52` | `6CCD3565` |
| Version | **0.0.0.2** | **0.0.0.3** |
| Region | PAL | PAL |

Not another region, not another SKU: **a later build of the same PAL release**. Measured
consequences, with `tools/check_edition.py` extended to read the entry point:

- `default.xex`: identical load address, image size, `.text` base, `.text` size **and entry point**.
- `fifadllzf.xex`: `.text` grew by **`0x20`** and the entry point moved by **`0xBE0`**.

That settles why no global drift could be found: net growth of `0x20` across a module where one
neighbourhood drifts `+0x600` means insertions **and** removals. And it explains the hashes
differing while the geometry matches — the Media ID and the version live in the header, which the
digests and the signature cover.

## F-017 — The adaptation costs seconds, not days

**Measured 2026-12-06.** This corrects `LOT-01_EXECUTABLE_COMPARISON.md` §5.1, which priced
re-deriving at *"days to weeks"*, an estimate inherited from the technical referential's audit.

The SDK already reads the game's own function table — `phase_register.cpp` logs *"added N functions
from PDATA"* — so starts and sizes are not what has to be found. What has to be found is the
residue, and upstream's own `find_code_pointers.py` finds it. Run on **our** modules, on Linux,
after building `tools/lzxdec/lzxdec.c` against the libmspack the SDK already vendors:

| | Upstream's | Re-derived from our copy | Overlap |
|---|---|---|---|
| `default_pointers.toml` | 659 | **659** | **all 659** |
| `fifadllzf_pointers.toml` | 17 024 | 17 025 | **5 360 (31 %)** |

In **1.4 seconds**. So `default.xex`'s configuration transfers exactly — and non-circularly, since
the tool never saw their file — and the game module's does not.

**What is still open**, and where the real cost sits: `setjmp`/`longjmp` (upstream's finder finds
**no** candidate in our module, and their declared address holds something else entirely), the
`function_table_base` value, the boot fix's hook address, and the autofix residue, which is unknown
until a generation runs. The 31 % figure is **not** a measure of incompatibility: it measures that
their list is not ours.

## F-018 — The stale vertex buffer, corroborated independently

**Measured 2026-12-06.** The third port reached F-015's mechanism on its own, on the **other**
renderer, as its last open lead on a HUD that stops being drawn:

> `D3D12CommandProcessor::IssueDraw` calls `SharedMemory::RequestRange` for a vertex buffer only
> when its address or size changed … A missed invalidation keeps a stale copy on the host.

Upstream's `cf75b89` fixes **both** command processors in one commit, after both projects' pins.
Their symptom is the shape this project fears: identical draw state, shader, texture, blend state,
render target and resolve chain between a working frame and a broken one, the pause menu from the
same shader rendering perfectly, and the failure **cumulative across a session**. Identical state,
geometry absent.

**This does not establish causation** — their own notes keep it as a lead, and nothing has been run
here. It establishes that two projects, independently, on two renderers, on the same SDK era and
the same game, arrived at the same caching mechanism. F-015 is no longer proposed on a code reading
alone, and the arbitrage remains the owner's.

Two cautions adopted from them, both already reflected in our protocols: at `log_level = "info"` the
GPU resource path is uninstrumented, so log silence is not evidence; and a config file that fails to
parse is **silently ignored**, because `LoadConfig` logs the failure before logging exists — which
is why the first-launch protocol reads the settings back from the app's own log line.

## F-019 — The reference project does not change

**Proposed 2026-12-06.** CalinGraphics remains the base: it reaches a match, its host surface is 16
files of which three touch a Windows API, its eight SDK patches are small and local, its
configuration method is static tooling this study has just run successfully, and its launcher
validates the copy by hash — which the third port does not do at all.

The third port's contribution is real and has been folded in: the **reference edition's identity**
(F-016), the **method** for auditing function boundaries (its 291-override audit, taken as method
and not as addresses), the **corroboration** of F-015 (F-018), and two cautions about trusting logs
and configuration files. Its 7 879 lines of notes are the best documentation in the corpus.

Also recorded: its README claims the build takes an ISO *"of any region"*, nothing in its launcher or
installer validates the ISO or either module, and its own notes pin one Media ID and one version
while its 291 overrides are addresses from that image. F-017 measures the cost of taking that claim
at face value: 31 % overlap for a different **version** of the **same** region. The claim is
unsupported as written, and the lesson for this fork is the opposite of it.

## F-020 — Our own copy is kept, and F-007 is withdrawn

**Decided 2026-12-06 by the owner.** This **replaces F-007**, which proposed buying the edition
CalinGraphics was built from.

F-007 rested on an estimate of what re-deriving would cost. **F-017 measured it instead: 1.4
seconds**, with upstream's own tools, on our own modules. `default.xex` re-derives to exactly
upstream's 659 entries; `fifadllzf.xex` to 17 025 of our own. Once the cost of adaptation collapsed,
buying a second disc bought nothing, and F-007 fell with its premise.

So: the reference edition remains **identified** (F-016) and is no longer **sought**. Our edition is
version `0.0.0.3`, media id `6CCD3565`, PAL, and the configuration is rebuilt for it.

**What does not change.** Upstream's `pc/config/` and `pc/fifawc10_manifest.toml` stay **untouched**
in this repository as the reference. Ours lives in the private environment, because every path in it
names the owner's copy of the game. And `tools/check_edition.py` keeps its purpose: it now tells our
copy and the reference apart, which is what makes a configuration traceable to an image.

## F-021 — Patch 0010, and the reference it is measured against

**Decided 2026-12-06**, following the owner's validation of F-015.

Registered as the tenth patch. **Extended to the Direct3D 12 side**, which upstream's `cf75b89` also
fixes and where the pinned tree carries the identical cache: a half backport would have made the
Windows reference build and ours differ on a behaviour we had just decided matters.

Two things keep it honest:

| | |
|---|---|
| A build-time check | the cache must be gone from all four files and both command processors must use the plain fetch count. **No test exercises a stale shared-memory range**, so a rebase that reintroduced the cache would pass every test; this assertion is the only thing that would see it. It reports *"both command processors request the range unconditionally"* |
| A nine-patch reference | `nix build .#rexglue-sdk-nine` builds the state before 0010, with the **inverse** check — it requires the cache to be present. So the effect of 0010 is comparable, and the state the owner validated earlier stays reproducible |

Both build; both report 1 677 tests, 1 668 passed, the five known failures, 4 skipped.

## F-022 — `setjmp` and `longjmp`, derived and cross-checked

**Measured 2026-12-06.** Upstream's `find_setjmp.py` finds **no** candidate in our module, and their
declared `0x8283C680` holds `7D3BE02E` in our image — so there was nothing to transpose.

What worked started from scarcity: our code section holds **no `stmw` and no `lmw` at all**, and only
**two `mtcrf` sites**. A function that restores CR is therefore in a list of two.

| | Our edition | Shape |
|---|---|---|
| `setjmp` | **`0x8283D260`** | 41 stores, 1 load, `mfcr`, `mflr`, `li r3,0` |
| `longjmp` | **`0x8283D530`** | 1 store, 43 loads, `mtcrf`, `mflr`, `mtlr` |

41 = 19 GPRs + 18 FPRs + LR + CR + SP.

**Two invariants the search never used agree with the result**: the pair is `0x2D0` apart, exactly
the separation of the reference edition's pair (`0x8283C680`, `0x8283C950`); and the displacement
from that pair is `+0xBE0`, exactly the displacement measured independently between the two editions'
entry points (F-016). Found by shape, confirmed by two quantities it did not compute.

## F-023 — `function_table_base`, and why it is not a transposition

**Reasoned 2026-12-06.**

`function_table_base` is not an address *in* the game: it is where the host places a module's
dispatch table, and it must miss both images and the other module's table. Upstream derives
`0x86100000` from `default.xex` occupying `0x82000000..0x821F0000` and `fifadllzf.xex`
`0x82300000..0x83B50000`.

Those four quantities were **measured identical** between the two editions (F-016). So the value
carries over because its premises carry over — not because upstream chose it. That is the standard
the mandate sets: no address transposed without proof.

## F-024 — Ten boundaries, each with its evidence

**Decided 2026-12-06.** The first generation stopped with **nine** unresolved tail branches; the
second succeeded but left a tenth as a Write-phase warning that would have become an undeclared
label at compile time.

**The cause, established before anything was added**: none of the ten targets is covered by `.pdata`
at all. The compiler emitted these functions with no unwind record, and each is reached by an
unconditional `b` and by nothing else — neither a pointer nor a direct call. No pointer scan can see
such a function, which is why upstream's method needs a generation-driven second step and why
upstream's own configuration carries **thirteen** of them for this module, under an
`# --- autofix ---` marker.

Nine for us against thirteen for them is itself evidence the re-derivation is sound. The technical
referential's 5 373 came from a configuration derived from the wrong image.

Every one was checked against all six criteria of the mandate, and all ten pass:

| | |
|---|---|
| last instruction | a hard terminator in every case: `bctr` ×3, `blr` ×1, `b` ×6 |
| conditional returns | **0** — no fall-through path is lost. This is the `beqlr` trap the third port documented, and it is the one that produced their only two genuine truncations |
| branches into the interior | **0** — no split body and no second entry |
| indirect calls | 0 |
| stack frame opened or restored | **0** — none can lose a frame it never makes |
| non-volatile registers | **none touched**; only r3–r11 |
| branches to the entry | one each, except `0x83357C98` which has two — two tail calls to **one** entry is not a multiple-entry function, and "0 branches into the interior" is what establishes that, not the number of callers |
| size | 4 to 72 bytes |

The mandate says a correctly emitted jump does not demonstrate that semantics survive. The argument
here does not rest on the jump: each body is 1 to 18 instructions, opens no frame and touches no
non-volatile register, so **there is no state that could fail to survive the boundary**.

Contrast with the technical referential's 1 146 one-instruction fragments that tail-called their own
next address: those were cuts **through** real bodies. These are whole functions whose unwind record
the compiler omitted.

**Third generation: 0 unresolved, 0 pending.** 86 884 functions in the game module and 4 753 in the
loader, over 343 files, in 132 s. For comparison the referential generated 103 442 for the same
module — 16 558 more, the shadow of its 5 373 seeds and the cuts they caused.

## F-025 — `luaD_throw`, through our own `longjmp`

**Measured 2026-12-06.** Upstream's `pc/fixes/lua_diagnostics.cpp` hooks `0x829655A8`, which is not
a function in our edition.

The route to ours went through F-022: our `longjmp` is `0x8283D530`, it has **23 callers**, and
exactly one is in the Lua range. Its body matches upstream's description line by line — loads
`L->errorJmp` at `+0x70`, stores the status into it, calls `longjmp(&errorJmp->b, 1)`, otherwise
falls through to the panic handler — in 27 instructions with **12 direct callers**.

**Our `luaD_throw` is `0x82965DC8`** (upstream's `0x829655A8`; displacement `+0x820`).

And it confirms F-022 a third time, functionally and from a different direction: a function that
calls `0x8283D530` with a buffer and `1` is calling `longjmp`.

## F-026 — No boot-fix hook, and why that is a decision

**Decided 2026-12-06.** Upstream hooks `sub_82CBD7E0`, the per-frame front-end update that reads
`database + 0x6C6B8` before checking whether the database exists; on their edition that read is at
guest `0x0006C6B8` on the first frame.

Our edition gets **no hook**, for three measured reasons:

1. `0x82CBD7E0` **is not a function here** — it lands 336 bytes inside one.
2. Its equivalent is **not found**. The offset `0x6C6B8` is built at **176 sites** in our module, so
   it is a common structure offset in this engine and not a signature. A narrower one is needed: the
   caller chain from the front-end update, or the `0x6C6D0` allocation at `0x82C9AC48`, whose
   enclosing function starts at `0x82C9AC20`.
3. **Nobody knows whether our edition faults there.** Upstream's fix answers a fault *their* build
   has. A hook at a guessed address would be worse than none, because it would silently replace a
   function nobody has identified.

The first launch decides it, and `fixes/boot_fixes.cpp` in the private tree says where the hook goes
if it turns out to be needed.

## F-027 — A first Linux executable for our edition

**Done 2026-12-06.** `docs/BUILDING_LINUX.md` is the procedure, including the three failures it took
to get there and what each one was.

| | |
|---|---|
| `fifawc10` | 9 747 912 bytes |
| `libfifawc10_fifadllzf.so` | 170 451 776 bytes |
| `librexgpu-xenos.so` | 6 687 144 bytes |
| undefined symbols | **0** in the executable and **0** in the game module |

**It has not been run.** The launch protocol is `docs/LOT-02_PROTOCOL.md` §2bis and it needs the
owner, who alone can answer the only question that matters: whether the players are there, whether
they animate, and whether the controls move them.

Three things this does **not** establish: that it starts; that upstream's two graphics settings take
effect (the log line is read, never assumed); and anything whatever about the technical
referential's absent players — that build has a different disc, a different configuration and
5 373 extra seeds, so the two are not an experiment with one variable.

## F-028 — The first playable match under Linux

**Validated by the owner on 2026-12-07**, in their words: *"tout fonctionne parfaitement"*. That
judgement is theirs alone and nothing below substitutes for it: the assistant never looked at the
image, and no counter can say whether the players are there, whether they animate, or whether the
controls move them.

### What the log measured, over 538 s of play

| | |
|---|---|
| The module | `Registered recompiled module: pe='fifadllzf.xex' lib='fifawc10_fifadllzf'`; **0** load failures |
| The two graphics settings | `unclipped draws on CPU=true, invalid fetch constants=true`, read from the app's own line |
| Invalid indirect calls | **0** |
| Access violations | **0** |
| Invalid fetch constants | **0** |
| Dropped draws | **0** |
| Errors | **2**, both `ResolvePath(E:\dvdini) failed - device not found` — the title probing a drive that does not exist |
| Audio | XMA MMIO handlers registered, an audio client registered, `AudioWorker` dispatching its callbacks |
| Presentation | 20 604 swap lines |

**Worth recording rather than glossing**: invalid fetch constants came to **zero**. The setting is on
and nothing exercised it in this session, so it is kept because upstream requires it and as a
precaution — not because we measured that our edition needs it. `docs/GRAPHICS_SETTINGS.md` §3.2
should be read with that in mind.

### The milestone

`$WC2010_PRIVATE_DIR/milestones-fifawc10/first-playable-match-linux-20261207`, 227 MiB, read-only:
the three binaries, the whole configuration, our two host fixes, the host config, the trial script
and its tools, the trial logs and the game's own logs, and a `MANIFEST.txt` giving the edition, the
SDK store path, the repository commit, and a hash for every input and output.

### Reproducibility, measured

| | |
|---|---|
| The SDK | bit reproducible; `nix build --rebuild` returns 0 (F-014) |
| The generated C++ | **byte identical**: a second generator run on the same inputs reported `0 written, 702 unchanged, 0 deleted` in 134 s |
| The identifier of the state | a sha256 over every generated file in path order, **excluding `codegen.stamp`** |

The exclusion is a correction of my own manifest. The stamp is rewritten on every run and its bytes
are **not** stable, so the stamp hashes I first recorded could not have identified this state. The
702 files they describe are stable, and those are what the fingerprint covers now.

### Two imprecisions of my own checks, both corrected

1. The trial reported *"the scope survives"*. The unit was `Result=timeout` — `RuntimeMaxSec`
   doing exactly its job — with **no process and no control group**. The check confused a failed
   unit record with something still running. It now inspects the control group, names the timeout
   for what it is, and clears the record.
2. The owner signalled the kick-off **in conversation** rather than through the file the script
   watches, so the mechanical guarantee of "at least 60 s after the signal" never engaged. The
   540 s budget covered it amply, but the rule did not apply and saying otherwise would be false.

## F-029 — Route A, and what it is worth

**Decided 2026-12-07 by the owner**, after the first trial ended on
`Failed to load shared library for module 'fifadllzf.xex'`.

The generated registry declares `shared_lib_name = "fifawc10_fifadllzf"` and the runtime passes it
to `dlopen` verbatim. Windows' `LoadLibrary` appends `.dll`; POSIX `dlopen` appends nothing, so the
bare name matches no file.

Route A changes no code: a link of exactly that name beside the executable, and
`LD_LIBRARY_PATH` set **through `systemd-run --setenv`, so for the game process only**. Four
preconditions check it before every launch — the link exists, it is the same inode as the built
module, the loader resolves it with both entry points present, and it does **not** resolve without
the path, which proves nothing was installed system-wide.

It fixes our launch and nothing else. Any other Linux port of this SDK will meet the same wall,
which is what F-030 is for.

## F-030 — Route B, prepared and not integrated

**Proposed 2026-12-07.** `patches/rexglue-sdk/0011-dlopen-decorates-a-bare-module-name.patch.prepared`,
named so no glob and no build picks it up.

On POSIX, a module name with **no directory and no extension** gets candidates tried in order: the
name as given, then `lib<name>.so` (or `.dylib` on Apple), then both beside the executable, which
`dlopen` does not search on its own. A name that is already a filename is passed through untouched,
so no existing caller changes behaviour.

`tools/test_dlname_candidates.py` lifts `LoadCandidates` out of the patch itself, compiles it and
checks five cases: a bare name reaches `lib<name>.so`; a full path is tried first; a name with an
extension is **not** decorated; nor is a name with a directory; and an unknown name fails rather
than lingering. All five pass.

**Integrating it would change the SDK's test totals**, which `tools/check_ctest.py` asserts exactly
(F-012), so the expected figures move with it. That is a reason to do it deliberately, not a reason
not to.
