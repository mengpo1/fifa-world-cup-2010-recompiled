# Upstream

This repository is a fork of **[CalinGraphics/fifa-world-cup-2010-recompiled](https://github.com/CalinGraphics/fifa-world-cup-2010-recompiled)**,
kept to carry that project to Linux and macOS. The original work is not ours and the fork exists to
add platforms, not to replace it.

## What the fork keeps

| | |
|---|---|
| History | the whole original history; the fork is a clone, not a copy of a snapshot |
| Licence | **BSD 3-Clause**, `LICENSE`, unchanged, with its copyright notice |
| Copyright | `Copyright (c) 2026, Miertescu Stefan-Calin` stays in `LICENSE` and in every file that carries it |
| Credit | the README keeps naming the original project and its author; our additions are marked as ours |

The BSD 3-Clause licence allows redistribution in source and binary form provided the copyright
notice, the conditions and the disclaimer are kept, and provided the original author's name is not
used to endorse our build. Both are met by keeping `LICENSE` as it is and by stating plainly that
this is an unofficial port of their port.

## Remotes

```
upstream  https://github.com/CalinGraphics/fifa-world-cup-2010-recompiled   (read only, never pushed)
origin    git@github-fifawc:mengpo1/fifa-world-cup-2010-recompiled.git      (ours)
```

Nothing is ever pushed to `upstream`, and **neither upstream is contacted** — not the port's
author, not the SDK's developers. The owner decided so on 2026-12-07 (`docs/DECISIONS.md` F-043):
no issue, no pull request, no message. A fix to shared code that is not Linux or macOS specific is
therefore carried here, as a patch, and not offered there.

What was verified against both upstreams is kept as an internal record in
`docs/UPSTREAM_REPORTS.md`. Reading them, and crediting them, goes on as before.

## The reference commit

| | |
|---|---|
| Commit | `498d18ae09175d4991b24b633a9a5f2e0e1cc73e` |
| Date | 2026-10-26 |
| Subject | *Launcher: updates from GitHub Releases in one click* |
| Version | `0.3.1` (`VERSION`) |
| Tag here | `upstream-pin-498d18a` |

Every statement in `docs/FEASIBILITY.md` was read at that commit. A later upstream commit does not
invalidate the study, but it does mean the file in question has to be read again.

## The SDK the project pins

| | |
|---|---|
| Repository | https://github.com/rexglue/rexglue-sdk (BSD 3-Clause) |
| Commit | `bd833a2ab69d305f99ddf57418fc38ffec8af93d`, 2026-10-01, *feat(codegen): add sync fences for sync, lwsync, and eieio* |
| Release era | between `v0.10.1` (2026-10-01) and `v0.11.0`; the v0.10.1 tree is what it looks like |
| Patches | eight, in `patches/rexglue-sdk/`, 640 lines in total |

`docs/FEASIBILITY.md` §4 is about whether to keep that pin.

## Keeping in step

1. `git fetch upstream` and read `git log upstream-pin-498d18a..upstream/main` before merging
   anything: this project's own history is the record of why each of our changes exists.
2. Merge, never rebase onto upstream: a rebase would rewrite commits that carry their authorship.
3. After each merge, move the pin tag and say so in `docs/DECISIONS.md`.

## What may never be published here

No game data, no decrypted image, no generated code of the title, and no XEX. The build makes those
on the machine that owns a copy of the game, and they stay there. This is the same rule the original
project states in its README, and the same one the technical referential (`fifa2010wc`) enforces with
a pre-commit check.

## Other projects whose work is used

| Project | Licence | What is taken, and how |
|---|---|---|
| `RamiChaaben8/Fifa_World_Cup_2010_PC_Port` @ `7ca2bea8` | **MIT** | **no code and no address.** Its `NOTES.md` identified the reference edition (Media ID `24473D52`, version 0.0.0.2) and its 291-override audit supplied a **method** for checking function boundaries; its independent account of a stale vertex-buffer range corroborates F-015. Credited in `docs/THIRD_PORT_STUDY.md` and in the decisions that rest on it |
| `shaneomac1337/Top-Spin-4-Recomp` | **none published** | read as documentation only; nothing copied. Its report of a SPIR-V fetch defect is what sent us to upstream `71275d3`, which is where patch `0009` actually comes from |
| `rexglue/rexglue-sdk` | BSD-3 | the SDK itself, pinned; patch `0009` is a backport of its own commit `71275d3` by Alex Abbatiello |

A project that publishes no licence is read and never copied. Where a finding of someone else's
sent us somewhere, the credit says so even when the code taken is upstream's own.
