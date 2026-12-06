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
