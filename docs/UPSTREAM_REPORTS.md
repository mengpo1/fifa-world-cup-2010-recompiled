# The defects found in the pin, checked against both upstreams — an internal record

**State: closed. Nothing was sent, and nothing is to be sent.**

This document was begun on 2026-12-07 under arbitrage 10 of `docs/ROADMAP.md`, when the owner had
ordered the relevant defects to be passed on to the upstream developers after verification
(`docs/DECISIONS.md` F-040). The owner amended that arbitrage the same day and closed it (F-043),
and confirmed it in the mandate that followed (F-044: *"aucune communication externe […] Conserver
uniquement la documentation interne"*):

> Conserver le rapport dans notre documentation, sans publication externe.

So this is a **reference for this project's own use**. Neither upstream is contacted — not the
port's author, not the SDK's developers — and §4 says what that covers.

There are two upstreams:

| | Repository | What it is to this fork |
|---|---|---|
| the port | `CalinGraphics/fifa-world-cup-2010-recompiled` | the project this fork carries to Linux and macOS (`docs/UPSTREAM.md`) |
| the SDK | `rexglue/rexglue-sdk` | the recompilation SDK both projects pin at `bd833a2` |

## 1. What was verified, and how

Both repositories were read at their head on 2026-12-07:

| Repository | Head read | What it shows |
|---|---|---|
| the port | `498d18a`, 2026-10-26 — the commit this fork was made from; nothing newer | `tools/setup_sdk.ps1` still pins the SDK at `bd833a2`, and `patches/rexglue-sdk/` still holds the same eight patches |
| the SDK | `0834472`, *Release v0.13.1*, 2026-12-05 | see the table of §2 |

**The limits of that verification.** It is a reading of sources at those two commits. The SDK was
not built at v0.13.1, no test was run there, and the port's Windows build was not made at all: this
fork has no Windows machine (arbitrage 9). Where a line below says *fixed*, it means the defective
code is no longer there and what replaced it was read; it does not mean a test was seen to pass.

## 2. Each finding, against the SDK as it is today

| | Finding, and where this fork recorded it | At the pin `bd833a2` | At SDK v0.13.1 | What it means for this fork |
|---|---|---|---|---|
| 1 | The SPIR-V translator reads a texture fetch's exponent adjust from fetch-constant word 4, not word 3 (F-003, patch `0009`) | present | **fixed** by upstream's own `71275d3`: the translator reads `fetch_constant_word_3_signed` | carried as patch `0009` for as long as the pin stays. Vulkan only |
| 2 | A vertex fetch that goes out of sync is marked in sync again, **without its shared-memory range being requested**, when its address and size are unchanged (F-015, F-018, F-021, patch `0010`) | present **in both command processors**, Vulkan and Direct3D 12 | **fixed** by upstream's own `cf75b89`: the second cache is gone from both, and an out-of-sync slot always has its range requested | carried as patch `0010`. Its Direct3D 12 half reaches this fork's Windows build through `tools/setup_sdk.ps1` and has never been compiled: a point for the Windows validation of arbitrage 9. Detail in §3 |
| 3 | NT time is routed through `std::chrono::system_clock`; where that clock ticks in nanoseconds the value overflows for dates near 1601, and four tests fail (F-010) | present; Linux only — MSVC's clock ticks in 100 ns | **fixed**: `to_sys` returns `sys_time` in 100 ns units and no longer passes through the system clock's own duration | left unfixed at the pin (F-010); the four failures are among the five expected ones |
| 4 | One depfile-quoting test fails on Linux (F-009) | present | F-009 already recorded the whole suite passing at v0.11.0. Not read again at v0.13.1 | the fifth expected failure |
| 5 | The PowerPC instruction tests use prebuilt binutils at a fixed path, which cannot run on NixOS, and nothing says so until the build fails (F-008) | present | **handled**: a cache variable, `REXGLUE_PPC_BINUTILS_DIR`, and a check that the assembler runs, whose message names the variable | handled in the Nix build (F-008) |
| 6 | Those tests are compiled with `-msse4.1 -mssse3` whatever the host | present | **gone**: no such flag in the test's build, which links `simde` | matters to LOT-06, on Apple Silicon, for as long as this fork stays on the pin |
| 7 | A recompiled module is loaded by bare name, so where it is found is left to the dynamic loader's search path (F-029, F-032, patch `0011`) | present | **changed upstream**, in its own way: `DynamicLibrary::LoadNamed` builds `lib<name>.so` / `.dylib` and looks in the folder of the SDK's library, then in the folder of the executable | patch `0011` is this fork's narrower answer for the pin; to be compared with upstream's own the day the pin moves |
| 8 | Five test cases of `FileHandle::OpenExisting` share one temporary file name across processes, so the suite fails now and then under `ctest -j` (F-042) | present | **gone**: the same cases each take a uniquely named temporary folder | recorded, not excluded, not patched; one re-run by hand when it shows in isolation (arbitrage 13, F-044) |

**What the table says, in one line each:**

* every defect this fork found in the pinned SDK is already corrected or handled at the SDK's head
  — the first two by the very commits that patches `0009` and `0010` backport. This fork carries
  its patches because it stays on the pin, not because anything is unknown upstream;
* the port still builds the SDK from the pin with its eight patches, so the Direct3D 12 build it
  distributes still contains the shortcut of finding 2. That is a statement about its sources, read
  on the date above; **nothing here says it causes a visible fault** (§3).

## 3. Finding 2 in detail

Kept because it is the one finding that reaches past the Vulkan renderer this fork runs.

**What the pin does.** At `bd833a2`, `src/graphics/d3d12/command_processor.cpp` keeps, beside the
in-sync bits, a second cache per vertex fetch: a `VertexBufferState` holding an address and a size.
When a fetch constant has gone out of sync and its address and size are the same as last time, the
slot is marked in sync again and the loop continues **without calling
`shared_memory_->RequestRange(...)`**. The address and the size are not what goes stale; the
contents are. If the guest rewrote that range and the shared memory was invalidated, nothing
requests it again and the draw reads what the host side still holds. The Vulkan command processor
has the same shortcut.

**The SDK's own fix.** Its commit `cf75b89`, *request the shared memory range when a vertex fetch
goes out of sync*, removes that second cache from both command processors, so that a slot is only
marked in sync after its range was requested. It landed after `bd833a2`.

**What this fork carries.** Patch `0010` is that change adapted to the paths and member names of
`bd833a2`, over four files — both command processors and their headers. On Linux the SDK's own
test suite gives the same result with and without it. **Its Direct3D 12 half has been read and
never compiled.**

**What can and cannot be said about symptoms.** Nothing measured says the shortcut causes anything
visible, in this fork's build or in any other. A third port of the game, on the Direct3D 12
renderer and an SDK of the same period, describes the same mechanism in its notes as an open lead
for a HUD that stops being drawn after some time (F-018); that is a lead in someone else's notes,
not an established cause. On this side the Linux build that plays a match has the fix, and no run
without it exists to compare (F-034).

## 4. Nothing is sent

Decided by the owner on 2026-12-07 (F-043), and recorded here so that no later reading of this
document takes it for a to-do list:

| | |
|---|---|
| No contact | no issue, no pull request, no comment and no message is addressed to the port's author or to the SDK's developers, on any channel, by the owner or on the owner's behalf |
| What was sent before the decision | **nothing.** The one step ever taken was a request, from the session that wrote this document, for access to the port's repository; it was refused and nothing followed. No issue, comment or message exists anywhere |
| The message that had been drafted | withdrawn from this document when the arbitrage was closed. Its technical content is §3, addressed to no one |
| The earlier request about the disc edition | `docs/UPSTREAM_EDITION_REQUEST.md`: moot since F-016 and F-020, never sent, and not to be sent either. Its letter and the instructions for posting it were removed on the owner's confirmation that only internal documentation is kept (F-044); what remains says what was going to be asked, and why it never was |
| What stays | this record, in this repository, for the project's own decisions — the move of the pin first among them |
| LOT-05B | **this is not a condition of its closure**, in either direction: nothing has to be sent, and nothing has to be answered, for the lot to close |

The arbitrage is closed. Reopening it is the owner's decision alone.

## 5. What would change this document

* the SDK or the port moving on: the table of §2 is dated, and is read again before it is relied
  on;
* this fork moving its own pin (not before LOT-06 has been decided: the mandate of 2026-12-07 keeps
  it at `bd833a2`): patches `0009` and `0010` then fall away, `0011` is to be compared with
  upstream's own `LoadNamed`, and findings 3 to 6 and 8 disappear with the pin.
