# Roadmap

Ordered by what stands between us and a **first playable match on Linux**. Every lot says what it
depends on, what it costs, and what proves it done. Nothing after LOT-00 starts without the owner's
go-ahead.

## The critical path

```
LOT-00 feasibility  ──►  LOT-01 the disc question  ──►  LOT-02 SDK under Nix
                                                          │
                            LOT-03 the platform seam  ◄───┤
                                                          │
                            LOT-04 first Vulkan run   ◄───┘
                                     │
                            LOT-05 first match on Linux
                                     │
                     ┌───────────────┴───────────────┐
            LOT-06 macOS/MoltenVK            LOT-07 launcher and packaging
```

`LOT-01` is on the critical path and nothing technical removes it.

## LOT-00 — Feasibility *(this mandate, done)*

The reference commit is pinned, the project is read file by file, the Windows coupling is counted,
the two GPU settings are checked on the Vulkan path at both SDK versions, our XEX hashes are
measured against the expected ones, and the five documents exist.

**Outcome**: feasible. Two findings decide the rest — the pinned SDK's Vulkan exponent-bias bug, and
the disc mismatch. See `docs/FEASIBILITY.md` §0.

## LOT-01 — The disc question  *(route C done; the arbitrage is the owner's)*

**Depends on**: LOT-00. **Blocks**: everything downstream that generates code.

> Route C — measure first — is **done**: `docs/LOT-01_EXECUTABLE_COMPARISON.md`. Verdict:
> **adaptation substantielle**, and F-007 recommends route A (acquire the edition) over route B.

Our two XEX hashes differ from the ones this project was built from, and its 17 027 lines of code
pointers are tied to its image. The technical referential's own audit already ruled that such a
configuration *"cannot be assumed valid"*, and the referential's state is what happens when it is
used anyway: 5 373 extra function seeds, 1 146 one-instruction function fragments.

Three ways out, for the owner to choose:

| | Route | Cost | Risk |
|---|---|---|---|
| A | Obtain the exact disc the project was built from (Europe, En/Es/Nl, the published hashes) | the price of a disc, plus ripping | **lowest**: everything downstream is then validated work |
| B | Revalidate the configuration against our image with the project's own tools | **measured at 1.4 s** for the pointers (F-017); the real cost was `setjmp`/`longjmp`, the hook addresses and the ten boundaries | **this is the route that was taken**, and it worked |
| C | Measure first how far apart the two images really are: compare section layout, entry point, import tables and a sample of function starts | 1–2 days | none; it is only a measurement, and it tells us whether B is small or large |

**Recommendation: C, then A or B with the answer in hand.** C is cheap and it turns the choice from
a guess into a decision. If the two images share their code sections and differ only in data or
language resources, B is hours; if the code moved, A becomes worth the price of a disc.

**Done when**: the owner has chosen, and either the hashes match or the configuration is known
valid against our image.

## LOT-02 — The SDK under Nix, with the Vulkan fix  *(done)*

**Depends on**: nothing. Ran in parallel with LOT-01. **Blocks**: LOT-04.

> Done: `flake.nix` pins `bd833a2` with submodules, `nix/rexglue-sdk.nix` applies the project's
> eight patches and the backported `0009-spirv-fetch-exp-adjust-word`, and the build found and
> fixed one real Linux defect (F-008). The pinned tree is **identical to the `v0.10.1` tag**.

A Nix derivation that pins `bd833a2`, applies the project's eight patches in order, cherry-picks
`71275d3` (the SPIR-V exponent-bias word), and builds with the Vulkan backend. The ordered-patch-list
derivation from the technical referential is the starting point.

**Done when**: the SDK builds under `nix build` with its own test suite green, and the fetch
exponent adjust reads word 3 (checked by reading the built source, not assumed).

## LOT-03 — The platform seam  *(done, and smaller than planned)*

**Depends on**: nothing. **Blocks**: LOT-04.

> Upstream already guards `crash_handler.cpp` and `debug_watch.cpp` with `#ifdef _WIN32` and a
> no-op `#else`, so only **three** changes were needed: the data folder (XDG on Linux,
> `~/Library/Application Support` on macOS), the launcher hand-off (a message instead of
> `ShellExecute`), and CMake (the `RC` language and the icon resource inside `if(WIN32)`, plus
> `linux-x64` presets). The Windows presets are untouched and now carry a host condition so a
> Linux shell does not list them.

Four small platform files and one CMake change (`docs/ARCHITECTURE.md` §3): the data folder, the
crash handler, the launcher hand-off, the guest write watch; `RC` and the icon resource move inside
`if(WIN32)`; `linux-x64` presets are added. The Windows build must still configure and build
unchanged — that is part of done.

**Done when**: the executable links on Linux, and the Windows presets are untouched.

## LOT-04 — First Vulkan run  *(done)*

**Depends on**: LOT-01 (a valid configuration), LOT-02, LOT-03.

Generate, build and start the game on Linux. Expect to spend the time here, not in the previous
lots: `ApplyGameGpuDefaults()` has to take effect under the renamed or original setting names, and
`FEASIBILITY.md` §7 R3 is the open risk.

**Done when**: a window, a rendered menu, and the log line this project already prints —
*unclipped draws on CPU=…, invalid fetch constants=…* — showing both settings on.

## LOT-05 — First playable match on Linux  *(DONE, 2026-12-07)*

**Depends on**: LOT-04. **This was the goal, and it is reached.**

> Validated by the owner after the second trial, in their words: *"tout fonctionne parfaitement"*.
> The state is snapshotted as a read-only milestone and recorded in `docs/DECISIONS.md` F-028, with
> what the log measured, what it could not measure, and the two imprecisions of the trial script
> that came out of it.

Kick off and play a match: players visible, the pitch drawn, input working, no stall.

**Done when**: the owner says they played a match.

## LOT-06 — macOS Apple Silicon

**Depends on**: LOT-05.

Build the SDK's Vulkan backend under MoltenVK and read what it refuses. The largest unknown of the
whole plan (`FEASIBILITY.md` §7 R2) and the reason it comes after Linux: it must not delay the first
match. The ARM64 code path itself is less of a worry — the SDK builds `mac-arm64` and the generated
code goes through SIMDe.

## LOT-07 — Launcher and distribution

**Depends on**: LOT-05, and LOT-06 for the macOS half.

Avalonia UI as the WPF replacement, then packaging. Nothing before a match runs.

## Arbitrages the owner needs to make

| | Question | Our recommendation |
|---|---|---|
| 1 | **LOT-01**: disc A, revalidation B, or measure first C? | **C**, then decide with the answer |
| 2 | Keep the SDK at `bd833a2` or move to v0.11.0+? | **keep**, and cherry-pick `71275d3`; move only once a match runs (`FEASIBILITY.md` §4) |
| 3 | Make the GitHub fork now or after LOT-01? | **now**: it costs nothing and it is where this work lands |
| 4 | Carry the Nix machinery and the data protections across? | **yes**, both; they are the referential's real assets |
| 5 | Keep the Windows build working? | **yes**. It was the only build known to play matches when this was written; since 2026-12-07 the Linux one plays too, which makes Windows a comparison rather than the sole reference |
| 6 | Integrate patch 0011 (F-030) now or after LOT-02 closes? | **after**: it changes the SDK's test totals, so it deserves its own step rather than riding along |
