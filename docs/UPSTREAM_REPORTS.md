# What is worth telling the upstream developers, after verification

Ordered by the owner on 2026-12-07: arbitrage 10 of `docs/ROADMAP.md`, *"transmission des défauts
pertinents aux développeurs amont, après vérification"* (`docs/DECISIONS.md` F-040).

**State: verified, written, not sent.** The message of §3 is ready. It could not be sent from the
session that wrote it — access to a repository that is not the owner's was refused there, and that
refusal was not worked around — so it is the owner's to post (§4).

There are two upstreams, and they are not told the same things:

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

| | Finding, and where this fork recorded it | At the pin `bd833a2` | At SDK v0.13.1 | Still worth sending? |
|---|---|---|---|---|
| 1 | The SPIR-V translator reads a texture fetch's exponent adjust from fetch-constant word 4, not word 3 (F-003, patch `0009`) | present | **fixed** by upstream's own `71275d3`: the translator reads `fetch_constant_word_3_signed` | to the SDK: no. To the port: a note — Vulkan only, and the port ships Direct3D 12 |
| 2 | A vertex fetch that goes out of sync is marked in sync again, **without its shared-memory range being requested**, when its address and size are unchanged (F-015, F-018, F-021, patch `0010`) | present **in both command processors**, Vulkan and Direct3D 12 | **fixed** by upstream's own `cf75b89`: the second cache is gone from both, and an out-of-sync slot always has its range requested | to the SDK: no. **To the port: yes** — it is in the renderer the port ships, and its pin predates the fix |
| 3 | NT time is routed through `std::chrono::system_clock`; where that clock ticks in nanoseconds the value overflows for dates near 1601, and four tests fail (F-010) | present; Linux only — MSVC's clock ticks in 100 ns | **fixed**: `to_sys` returns `sys_time` in 100 ns units and no longer passes through the system clock's own duration | no. It never affected Windows; a line in the note to the port |
| 4 | One depfile-quoting test fails on Linux (F-009) | present | F-009 already recorded the whole suite passing at v0.11.0. Not read again at v0.13.1 | no |
| 5 | The PowerPC instruction tests use prebuilt binutils at a fixed path, which cannot run on NixOS, and nothing says so until the build fails (F-008) | present | **handled**: a cache variable, `REXGLUE_PPC_BINUTILS_DIR`, and a check that the assembler runs, whose message names the variable | no |
| 6 | Those tests are compiled with `-msse4.1 -mssse3` whatever the host | present | **gone**: no such flag in the test's build, which links `simde` | no. It matters to LOT-06 only while this fork stays on the pin |
| 7 | A recompiled module is loaded by bare name, so where it is found is left to the dynamic loader's search path (F-029, F-032, patch `0011`) | present | **changed upstream**, in its own way: `DynamicLibrary::LoadNamed` builds `lib<name>.so` / `.dylib` and looks in the folder of the SDK's library, then in the folder of the executable | no. Patch `0011` is this fork's narrower answer for the pin and is not an upstream proposal |
| 8 | Five test cases of `FileHandle::OpenExisting` share one temporary file name across processes, so the suite fails now and then under `ctest -j` (F-042) | present | **gone**: the same cases each take a uniquely named temporary folder | no |

**The outcome for the SDK's developers: nothing to send.** Every defect this fork found in the pin
is already corrected or handled at their head — the first two by the very commits that patches
`0009` and `0010` backport. Reporting them again would cost their time and tell them nothing.

**The outcome for the port's author: one finding, number 2**, with two short notes. His `main`
still builds the SDK from the pin, so the Direct3D 12 build he distributes still contains the
shortcut upstream removed.

**What is deliberately not in the message:**

* any claim that the defect causes a visible fault in his build. Nothing measured says so: this fork
  has no Windows build, the match played on Linux ran with the fix, and no run without it exists
  (F-034);
* the earlier request about his disc edition (`docs/UPSTREAM_EDITION_REQUEST.md`). It is moot since
  F-016 and F-020, and it is not revived here;
* anything about the owner's copy of the game, or any private path or hash.

## 3. The message for the port's author

> **Title**: The pinned ReXGlue SDK commit (`bd833a2`) predates an upstream fix on the Direct3D 12
> vertex-buffer path (`cf75b89`)
>
> Hello,
>
> I maintain a fork of this project that carries it to Linux
> (https://github.com/mengpo1/fifa-world-cup-2010-recompiled). It keeps your history, your
> BSD 3-Clause licence and your credits. While backporting SDK fixes for the Vulkan renderer I
> read one that also changes Direct3D 12 code your build contains, so I am passing it on.
>
> **This is a code reading and a pointer, not a bug I observed in your build.** I have not built
> or run the Windows version.
>
> **What the pin does.** At `bd833a2`, `src/graphics/d3d12/command_processor.cpp` keeps, beside
> the in-sync bits, a second cache per vertex fetch: a `VertexBufferState` holding an address and
> a size. When a fetch constant has gone out of sync and its address and size are the same as
> last time, the slot is marked in sync again and the loop continues **without calling
> `shared_memory_->RequestRange(...)`**. The address and the size are not what goes stale; the
> contents are. If the guest rewrote that range and the shared memory was invalidated, nothing
> requests it again and the draw reads what the host side still holds. The Vulkan command
> processor has the same shortcut.
>
> **Upstream's fix.** rexglue-sdk commit `cf75b89`, *request the shared memory range when a vertex
> fetch goes out of sync* (it closes their issue #510), removes that second cache from both
> command processors, so that a slot is only marked in sync after its range was requested. It
> landed after `bd833a2`. Your `main` at `498d18a` still pins `bd833a2` in `tools/setup_sdk.ps1`,
> and none of the eight patches in `patches/rexglue-sdk/` touches this code.
>
> **A backport for your pin, if it saves you time.** The fork carries the change adapted to the
> paths and member names of `bd833a2`, as one patch over four files — both command processors and
> their headers:
> https://github.com/mengpo1/fifa-world-cup-2010-recompiled/blob/b166c139cdcc5f886c95ed7e1442764f0fd22a91/patches/rexglue-sdk/0010-request-the-range-when-a-vertex-fetch-goes-out-of-sync.patch
> It applies after your eight, and on Linux the SDK's own test suite gives the same result with
> and without it. **Its Direct3D 12 half has been read and never compiled** — I have no Windows
> build — so please take it as a starting point, not as a tested patch. Moving the pin past
> `cf75b89` would of course do the same.
>
> **What I can and cannot say about symptoms.** I cannot say this causes anything visible in your
> build. Another port of this game, on the Direct3D 12 renderer and an SDK of the same period
> (`RamiChaaben8/Fifa_World_Cup_2010_PC_Port`), describes the same mechanism in its notes as its
> open lead for a HUD that stops being drawn after some time, with identical draw state between a
> good frame and a bad one. That is a lead in their notes, not an established cause. On my side
> the Linux build that plays a match has the fix, and I have made no run without it to compare.
>
> Two smaller notes, neither of which affects your Windows build:
>
> * the same pin reads a texture fetch's exponent adjust from fetch-constant word 4 instead of
>   word 3 in the SPIR-V translator; upstream fixed it in `71275d3`. It matters on Vulkan only —
>   the DXBC translator at `bd833a2` already reads word 3;
> * on Linux the pin fails four time-conversion tests, because NT time goes through a
>   `system_clock` that ticks in nanoseconds there and overflows for dates near 1601, and one
>   depfile test. Later SDK releases fix both.
>
> Thank you for the port, and for publishing it under a licence that makes the fork possible.

## 4. Where it goes, and who sends it

| | |
|---|---|
| Channel | a **GitHub issue** on the port's repository, as `docs/UPSTREAM_EDITION_REQUEST.md` had established: issues are enabled there, and blank issues are allowed |
| Link | https://github.com/CalinGraphics/fifa-world-cup-2010-recompiled/issues/new |
| Title and body | the title and the quoted text of §3, as they are |
| Sent by | **the owner.** The session that prepared this has access to the owner's repositories only; its request for access to this one was refused, and that is where it stopped |

Their issue template opens with *"Please don't ask for game files here"*. The message asks for
nothing, and mentions no file of the game.

When it is posted, the link of the issue and its date go here and into F-040, and any answer is
recorded with its date, separating what the author measured from what he recalls.

## 5. What would change this document

* the port moving its pin: read `tools/setup_sdk.ps1` again first — if the new pin is past
  `cf75b89` there is nothing left to send;
* this fork moving its own pin (not before LOT-06 has been decided: the mandate of 2026-12-07 keeps
  it at `bd833a2`): patches `0009` and `0010` then fall away, `0011` is to be compared with
  upstream's own `LoadNamed`, and findings 3 to 6 and 8 disappear with the pin.
