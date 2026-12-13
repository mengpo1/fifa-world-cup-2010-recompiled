# LOT-05C-A — The comparative study of the ReXGlue SDKs and of the other ports, preparing the correction of the eight anomalies

> **Mandate.** The owner, 2026-12-13: *"LOT-05C-A — Étude comparative des SDK et préparation de la
> correction des anomalies"*. **Only phase A is authorised.** This document is the dossier §9 of the
> mandate asks for. It is a **study**: nothing was migrated, patched, generated, rebuilt or run; the
> game was not launched; the owner's machine was not accessed; no upstream developer was contacted.
> **`BUG-001` to `BUG-008` all stay open**, and nothing below presents one as resolved or names a
> cause that is not shown.
>
> **Classes.** Every statement is **ESTABLISHED** (read in a source, a diff, a log or a public page,
> with its reference), **HYPOTHESIS** (a reading that fits the facts and is not shown), or **NOT
> VERIFIABLE HERE** (needs the owner's machine, the private trees or a run). The anomaly-to-commit
> links are hypotheses without exception.
>
> **Annexes** (`docs/lot-05c-a/`): A `gpu.md` — 166 GPU-side commits; B `kernel_audio_memory.md` and
> its table — 444 kernel, audio, memory, exception, threading and content commits; C
> `codegen_input_platform.md` — all 675 commits classified, with codegen, input, platform and API
> detail; D `patches.md` — the eleven patches against five upstream references, with apply trials;
> E `ports.md` — the other public ports.

---

## 0. The precondition, and the references the study stands on

**The precondition is met** (F-091): the four post-merge runs of the `linux` workflow are green —
nº 69, 70 and 72 at their first attempt, nº 71 after the **one** re-run arbitrage 13 allows, its
first attempt having failed in `sdk-ten` with the defect of F-042 **in isolation** (read
independently in the public log: one unexpected failure, the five expected ones present).

| | Reference |
|---|---|
| this lot's base | `lot-00-feasibility` @ **`baa9949ad5f832e4e3a01504707bf47a8c41f5dc`**; work branch `lot-05c-a-sdk-study` |
| the milestone | tag `first-playable-match-linux-20261207` → `1f5f9fe810fd8d832ef96204840311d2192e43c0`, **untouched** |
| our SDK | `rexglue/rexglue-sdk` @ **`bd833a2ab69d305f99ddf57418fc38ffec8af93d`** — and it **is** the commit tagged **`v0.10.1`** (2026-10-01), not merely tree-identical to it (`git rev-list -n1 v0.10.1`) — plus the eleven patches of `patches/rexglue-sdk/` |
| upstream SDK read | a public clone, read-only, on 2026-12-13: `main` = **`v0.14.0`** `54dc932a01b044847f022810a6abbb9d4f8ca4d4` (2026-12-09); `development` = **`0e2b759a61e9bbfbda15aa33838c35477f85e45f`** (2026-12-12), **61 commits beyond v0.14.0**. Releases in between: `v0.11.0` `a3e1d82` (11-14), `v0.12.0` `80d48f4` (11-27), `v0.13.0` `c6a2915` (12-04), `v0.13.1` `0834472` (12-05), plus `nightly-*` tags up to `nightly-20261212-9882047b`. **v0.13.1 is no longer the latest: v0.14.0 is**, and `development` is ahead of it |
| volume | **614** non-merge commits `bd833a2..v0.14.0`, **675** to `development`. By first containing tag: v0.11.0 334, v0.12.0 100, v0.13.0 104, v0.13.1 3, v0.14.0 73, untagged 61 |
| a subtlety of the upstream history | `v0.13.1` and `v0.14.0` are tagged on `main` and are **not ancestors of `development`**; every commit this dossier relies on is in both lines unless marked *development only* |
| the port upstream | `CalinGraphics/fifa-world-cup-2010-recompiled` — head still **`498d18a`** (2026-10-26), our fork point; nothing new |
| the third port | `RamiChaaben8/Fifa_World_Cup_2010_PC_Port` — head still **`7ca2bea8`** (2026-11-04); activity since is issues only |

**Dates** are commit dates (`git log %cs`); an annex may give an author date, which can differ by a
day or two.

**What was verified by the author of this dossier, beyond the annexes.** Every commit cited in §1,
§3, §4 and §7 had its subject, date and first tag re-read from the clone — §3 and §4 only after the
independent review found four commits placed in the wrong release (§16); and the pin-side presence of the
defects behind the strongest leads was re-read in `bd833a2` itself — `87bf97d2` (the `!=` at
`src/graphics/vulkan/render_target_cache.cpp:3511`), `4c26323f` (`if (needs_freeing) mem->SystemHeapFree(apc_ptr);` at
`src/system/xthread.cpp:779`, `needs_freeing` computed at `:733`), the unclaimed-fault return of
`src/core/exception_handler_posix.cpp`, `d8dbcd56` (`memset(…, 0, 32)` for a plain `dcbz`), and the
`REX_ENTER_GLOBAL_LOCK` template (§6). The camillerobin hook and settings were read in that
project's own source.

---

## 1. Decision summary

1. **The pin is far behind, and the gap matters.** 614 commits separate `bd833a2` from `v0.14.0`.
   Among them, **defects present in our tree have been fixed upstream** on mechanisms plausibly
   involved in our anomalies: gamma conversion between render targets (`87bf97d2`), EDRAM clear and
   resolve (`c760562e`, `469b8c82`), depth ownership (`30eaa073`), the XMA context (`7e3ecfa5`,
   `c170d3fd`), the freeing of guest APCs (`4c26323f`), notify listeners with no guest body
   (`89b2b2da`), and **the unclaimed-fault loop itself** (`1f2fabaf`, `506e6a41`). **None of these
   is shown to cause any of our anomalies**; each is a lead with a test attached (§7).
2. **A migration is not a rebase, and it is not cheap.** No one of our eleven patches applies to
   any upstream release, even with paths rewritten (annex D). Nine have an upstream equivalent from
   v0.13.1 (0007's only partly: the flag exists, nothing calls it, so its overlay must be ported);
   **0008 has none anywhere, and 0006's guest-side limiter has none**. Every SDK symbol our
   application uses — `ReXApp`, `REX_DEFINE_APP`, `REXCVAR_*`, the configuration keys — is gone or
   renamed, and the generated code must be **regenerated** (new decoder, templates, section digests).
   **Every figure of LOT-05B would restart from zero** on a migrated build.
3. **Upstream replaces the BUG-007 *repeat* by a fatal report, and leaves the *first* violation
   alone.** At v0.11.0 an unclaimed fault is forwarded and, after 64 repeats, the process is reported
   **with the host PC** and stopped, and the guest thread — the datum
   `docs/BUG-007_DIAGNOSIS.md` §5 calls the single biggest missing one. Nothing upstream addresses
   the first violation.
4. **The other ports give the most specific lead yet for BUG-007's first violation**, and a second
   for BUG-003, both on **our own edition**: `camillerobin/wc10-recomp-android` accepts only our exact
   `default.xex` and `fifadllzf.xex` (full SHA-256 compared with `tools/check_edition.py`'s, not only
   the truncated forms of `THIRD_PORT_STUDY.md`) and hooks `sub_82050908` because *"the worker sometimes wins the race
   and reads guest address 4"*; it also disables EDRAM wrapping of render targets because a wrapped
   depth clear wiped the final image in *"half-time, replays, training"* — their symptom a **black**
   screen, not a haze or a blur, so the overlap with our scenes is weak support. Hypotheses, to be
   checked statically and then by A/B.
5. **A contradiction in our own record must be settled first** (§6): the generated code that
   `docs/BUG-007_DIAGNOSIS.md` §3ter quotes for `REX_ENTER_GLOBAL_LOCK` carries the fingerprints of
   a **v0.11.0-or-later** code generator, while the pinned generator emits a **real mutex**. H6's
   premise ("the global lock excludes nothing") may therefore be wrong for the candidate.
6. **Recommendation (§10): strategy D, in two stages.** Stage 1 — a **runtime-only candidate on the
   pin** (A-candidate): diagnostic and targeted back-ports that leave the generated code identical,
   so LOT-05B's evidence stays comparable. Stage 2 — an **independent v0.14.0 candidate**
   (B-candidate), built in parallel and compared under the same protocol, which settles the SDK for
   LOT-06. **Not** `development` (API still moving daily), and **not** an intermediate commit
   (strategy C), because the relevant fixes cluster in v0.14.0.

---

## 2. Sources, method, and what each was read for

| Source | Read at | How | For |
|---|---|---|---|
| `rexglue/rexglue-sdk` | `bd833a2`, all tags to `v0.14.0`, `development` `0e2b759a` | public `git clone`; `git log --no-merges`, `git show`, `git tag --contains`, `git show bd833a2:<path>`; five detached worktrees for apply trials (annex D) | §3–§5, §7 |
| our patches | `patches/rexglue-sdk/0001…0011` at `baa9949` | read whole; `git apply --check` and `--3way` against each reference | §5 |
| our record | `docs/DECISIONS.md` (F-003, F-015, F-021, F-032, F-042, F-090…), `ANOMALIES.md`, `BUG-007_DIAGNOSIS.md`, `THIRD_PORT_STUDY.md`, `UPSTREAM_REPORTS.md`, `ROADMAP.md`, `LOT-05B_*`, `LOT-06_MACOS_PREPARATION.md`, `GRAPHICS_SETTINGS.md`, `flake.nix`, `flake.lock`, `nix/rexglue-sdk.nix`, `pc/` | read | throughout |
| other ports | CalinGraphics `498d18a`; RamiChaaben8 `7ca2bea8`; camillerobin `4d1eab6` (2026-12-03); eliasantoniorodrigues1 `b1c6052` (2026-12-01); HossEz *FIFA World Cup 2014* `d495768`; one commit of a FIFA Street 3 SDK fork | public clones and public issue pages, **read only** | §8 |
| GitHub API | the search endpoints only; the per-repository API of other repositories answered **403** from this session | — | limits, §14 |

**Not used**: anything on the owner's machine — logs, the private generated trees, the binaries, the
saves, the shader cache. Where a question needs them, it is listed as *not verifiable here*.

---

## 3. Chronology of the relevant ReXGlue evolutions

Only what bears on this port; the exhaustive lists are the annexes' tables.

| Release | Date | What it changes for us (ESTABLISHED as content; relevance HYPOTHESIS) |
|---|---|---|
| **v0.10.1 = our pin** `bd833a2` | 2026-10-01 | the base |
| **v0.11.0** `a3e1d82` | 2026-11-14 | **334 commits — the great restructuring.** Kernel object model replaced by a handle table and `KernelThread` (`a07615e0`); MMIO classified at recompile time and the runtime MMIO handler removed (`1f2fabaf`); **unclaimed faults forwarded and reported with PC** (`1f2fabaf`, `506e6a41`, `cc1856f9`); guest APCs no longer freed by the SDK (`4c26323f`); **notify, file, IO-completion and link objects get a guest body** (`89b2b2da`); XDK-conformant threads, mutants, files, stack guard pages, and the NT clock in 100 ns units (`420e9ecd`); POSIX SEH scopes, suspend signals, alertable waits (`cc1856f9`); `/dev/shm` names of dead processes removed (`48846eeb`); depth ownership and other one-line GPU bugs (`30eaa073`); draws whose depth test never passes no longer claim render targets (`11539bc1`); our backports **`71275d3`** (0009) and **`cf75b89`** (0010); `LoadNamed` (`20157132`, `cf76aa0a`); usbcam exports (`99745357`); vblank (`ecf56926`, `71d87f88`); 16 KiB-page groundwork (`8757a9ad`, `1f03b900`); the audio driver rewritten with underrun counting (`f80eb587`); the graphics system and its settings re-declared under new names (`71d87f88`); the depfile test (`b9318cab`) and the four chrono tests fixed (`420e9ecd`); F-042's temp-file race removed (`ae240769`, `32d2c0c8`). **Breaking**: new application API, module system, cvar system |
| **v0.12.0** `80d48f4` | 2026-11-27 | `function_table_base` upstream (`55ef3ecc`, = our 0003); module found through the game partition path (`4dd9c9c1`, ≈ 0002); **a plain `dcbz` clears 128 bytes, not 32** (`d8dbcd56`, codegen); POSIX wakeups not lost on Set-then-Reset (`a7cae756`); critical-section `LockCount` big-endian (`a04d6fcf`); textures kept outdated over CPU-invalidated pages (`36cd208e`); stacked-layer filtering (`f05a1259`); XMA loop end (`f4ed3d73`); host file size after write (`3755349d`) |
| **v0.13.0** `c6a2915` | 2026-12-04 | disc image as game root (`f24653ae`, = 0005); **macOS faults decoded without reading an unfetchable PC** (`8b1933da`); `XMA_LOOP_DATA` read correctly (`c170d3fd`); suspend counts (`3dfaf6d9`) |
| **v0.13.1** `0834472` | 2026-12-05 | 3 commits: MoltenVK packaging (`8dc22742`) |
| **v0.14.0** `54dc932` | 2026-12-09 | **the three revisions of LOT-05B §3ter** — `d48a36c` (suspend token), `8585745` (critical-section hand-off), `5899c92` (XamTask handle) — and the **December GPU fixes**: gamma on 8888↔GAMMA transfer (`87bf97d2`), 64bpp clear halves and resolve shaders (`c760562e`), negative viewport offsets and sub-32 bpp resolve address (`469b8c82`), SPIR-V zero-count loops (`02f0093e`), relative-index bounds (`f504ff6d`), std140 system constants (`67348278`), MIN/MAX blend factors (`50659196`), CPU shader interpreter (`eb9d301e`); physical-heap release race (`971e765a`); longest-match symbolic links (`4b75f4ef`); Linux medium code model (`92a734bb`) |
| **development** `0e2b759a` | 2026-12-12 | 61 more: **XMA context merge, drain and init offset** (`7e3ecfa5`, #738); **jump-table bounds and widths** (`5f7e1d4b`, `7d8175ef`, `aeaeaddb`, `ee8bbf4f` — *development only*, not in any release: an earlier draft of this dossier placed them in v0.14.0, which was wrong); per-variant generation and section digests (`576ec3d3`, `8080d38e`, **`c2cc6aef` refuses an executable whose digest differs**); module declarations (`fcc64b31`), API floor 0.15 (`0c497709`); a perf stack on Vulkan descriptors, pipelines and shared memory (`b20cd66b`, `a76ac54c`, `84f1c449`, `695e8878` — the last restructures the loop of `cf75b89`) |

---

## 4. The domains of §4 of the mandate — what upstream changed, in one table

| Domain | Upstream evolutions that matter (first tag) | Present at the pin? | Lead for |
|---|---|---|---|
| **Vulkan / D3D12 rendering** | `30eaa073` (v0.11) — depth ownership check that can never fire, index-buffer invalidation, swapped Vulkan stage/access masks, swapchain-format `\|\|`/`&&`; `902c0a44` (v0.12) dynamic-rendering scope; `18e45819` present semaphores | yes | 002, 003, macOS |
| **shaders and translation** | `02f0093e`, `f504ff6d`, `67348278` (v0.14); `eb9d301e` (v0.14) + `ae083216` (v0.11) CPU shader interpreter (we use it: `execute_unclipped_draw_vs_on_cpu = true`); `71275d3` (= 0009) | yes | 003, 002, macOS |
| **textures and render targets** | `87bf97d2`, `c760562e`, `469b8c82` (v0.14); `36cd208e`, `f05a1259`, `e1d16b60` (v0.12); `11539bc1` (v0.11). **No upstream setting for EDRAM wrapping** — camillerobin's `edram_wrap_render_targets` is their own | yes | **003**, 002 |
| **depth, transparency, blending** | `30eaa073` (depth ownership), `11539bc1` (depth-never draws), `50659196` (MIN/MAX blend factors). **No commit touches Vulkan depth test/write/compare, clamp, bias, early-Z, colour write masks, point sprites, half-pixel offset or LOD** (annex A §6) | yes | **002** (indirect only) |
| **post-processing** | no commit named for depth of field or blur; what reaches post-processing chains is the gamma transfer (`87bf97d2`), resolves (`c760562e`, `469b8c82`), zero-count loops (`02f0093e`), stacked-layer filtering (`f05a1259`). Presenter post effects unchanged | yes | **003** |
| **audio** | `7e3ecfa5` (development only), `c170d3fd` (v0.13), `f4ed3d73` (v0.12), `f80eb587` driver rewrite (v0.11), `95159d25` waits (v0.11); *"XMA: Write to unknown register"* not handled upstream either, only logged once (`b0b39a81`) | yes | **001** |
| **memory** | `4c26323f` (v0.11), `420e9ecd`/`d0de6950` `NtFreeVirtualMemory` range (v0.11), `971e765a` (v0.14), `48846eeb` `/dev/shm` (v0.11), 16 KiB pages (`8757a9ad`, `1f03b900`) | yes | **008**, macOS |
| **exceptions and access violations** | `1f2fabaf`, `506e6a41`, `cc1856f9` (v0.11): forward, report with PC, die after 64 repeats; `8b1933da` (v0.13) arm64 macOS | yes (the loop) | **007 repeat** |
| **synchronisation and threads** | `d48a36c`, `8585745`, `5899c92` (v0.14); `a7cae756`, `a04d6fcf` (v0.12); `95159d25`, `420e9ecd` (v0.11) | yes | 007 (H7–H9), 001 |
| **PowerPC atomics** | **the lowering is unchanged up to `development`**: `lwarx` still a plain load, `stwcx.` a value-CAS, `cr0.so` never set; only type spelling changed (`36624ca1`). **But the global lock changes meaning**: at the pin `REX_ENTER_GLOBAL_LOCK` takes a process-wide recursive mutex (§6); from v0.11.0 (`a07615e0` → `ded3f1e7` → `efcd130d`) and at v0.14.0 (`resources/templates/codegen/pch_h.inja:253`) it is `ctx.msr &= ~0x8000`, one bit of the thread's own context | — | 007 H3/H6: **a migration removes the process-wide serialisation of `mtmsrd r13` regions** — a regression risk for exactly these hypotheses, and possibly for BUG-007's frequency (HYPOTHESIS) |
| **recompilation, function detection** | `d8dbcd56` `dcbz` 128 B (v0.12); jump tables `5f7e1d4b`, `7d8175ef`, `aeaeaddb`, `ee8bbf4f` (**development only**); boundaries `e9c1a0f6`, `11742bf4`, `223c8e8d`, `a86428b0` (v0.11); `mtmsrd` mask 0x8020→0x8002 (`e5b48481`); host→guest calls on a fresh context (`3bfd774c`, `fa6b73b3`); VMX/FPU (`02a002f8`, `c9f19382`, `ab61f2e6`) — **all change generated code** | yes | 007 (H1/H4 via `dcbz`), others unknown |
| **keyboard and gamepad** | `mnk_mode` **still false by default**; same merge algorithm (`src/hid/merge.cpp`); added around it: focus gating and release on focus loss, `hid.shared_pads`, binding conflict masks (`dd97ee1a`, `42e98412`), press capture (`8081f1ae`), keystrokes from any user (`90888a9b`) | partly | 006 |
| **storage and saves** | `5a5aec5b` (v0.11) content files' handles; `3755349d` (v0.12) cached file size; `ba6b0b78` (v0.11) the *"device not found"* error removed; `4b75f4ef` (v0.14) longest link match; **no flush or delay before exit**; **0008's xuid case not handled upstream** | yes | 005, 004 |
| **Linux** | `48846eeb` `/dev/shm`; `d95d9091` MAP_FIXED_NOREPLACE on old kernels; `92a734bb` medium code model; `cf76aa0a` libstdc++ 13 and `lib/`; `df21a403` lld | yes | arbitrage 15 (b), §8.3 |
| **macOS Apple Silicon, MoltenVK** | `8b1933da` arm64 fault decoding (v0.13); 16 KiB pages; MoltenVK packaging `64305994`→`8dc22742` (v0.13.1); AppleClang 17 (`48ab1733`), `c26ba914`, `df45fc20`, `725e176e`; arm64 `37149d6a`, `e007b1d6`, `6069ba19`; `67348278` std140 constants and `f504ff6d` undefined indices are **MoltenVK risks at the pin** | partly | LOT-06 |

---

## 5. The eleven local patches — matrix

Full sections in annex D. **ESTABLISHED by trial**: at the pin all eleven apply, in sequence and
alone; against **every** reference from v0.11.0 to `development`, **all eleven fail `git apply
--check`**, also after rewriting their paths; `--3way` succeeds only for 0001, as an empty diff. Any
patch kept across a migration is **rewritten**, not rebased.

| # | Function, and why we carry it | Upstream equivalent (first tag) | Our implementation vs upstream's | Conflict risk | Residual need on the pin / after a move | If removed or adapted | Linux · Windows · macOS | Validation needed |
|---|---|---|---|---|---|---|---|---|
| **0001** usbcam exports | the title imports USB-camera exports (CalinGraphics') | `99745357` (v0.11.0), identical in effect | same | none (already there) | needed / **not needed** | none if upstream's is kept | all | the module links; the exports resolve |
| **0002** module by bare file name | `fifadllzf.xex` is loaded by bare name | `4dd9c9c1` (v0.12.0): strips the partition prefix | different mechanism, same result for `fifadllzf.xex` (HYPOTHESIS for other names); **ours depends on 0003's field** | high (file moved) | needed / not needed from v0.12 | none from v0.12 | all | module load, Trial-0-like start |
| **0003** `function_table_base` | the two modules' dispatch tables must not collide (F-023) | `55ef3ecc` (v0.12.0), `REX_FUNCTION_TABLE_BASE`, with 64 KiB alignment and range checks; our `0x86100000` passes them | macro renamed; generated code differs | high (add/add conflicts) | needed / not needed from v0.12; **regeneration** | configuration key carried over | all | placement read back; both modules dispatch |
| **0004** precise vblank | `Sleep(1)` granularity on Windows | `ecf56926`, `07b6be0d`/`ded3f1e7`, `71d87f88` catch-up limit (v0.11.0) | upstream high-resolution timer; differences documented | medium | Windows mainly / not needed | a vblank-interval measurement | Windows ≫ Linux | vblank period measured |
| **0005** ISO as game root | the game folder can be the disc image | `f24653ae` (v0.13.0); `9b562519` (v0.14.0) does more | upstream superset | high | needed / not needed from v0.13 | none | all | boot from the ISO |
| **0006** frame-rate limit + swap count | the launcher's 30 fps option paces the **game**; the FPS counter | **partial**: `gpu.frame_limit` limits host presents, `GetFrameStats()` counts frames (v0.11.0); **no limiter inside `VdSwap`** | upstream paces presentation, ours the guest — whether upstream's also slows the game is NOT VERIFIED | high (header gone) | needed / **still needed if the 30 fps option must pace the guest** | launcher key changes; F-051's instrument re-based | all | the 30 fps option's effect on game speed; frame counts |
| **0007** dialogs without continuous repaint | overlays repaint only with the game's frames | `NeedsContinuousPaint` (`adcfb164`, v0.11.0) — but **nothing calls the host-level check** | port the overlay to the new UI | high (files gone) | needed / overlay to port | CPU/GPU use while paused | all | idle repaint rate |
| **0008** aggregate enumerator, user saves | the title asks with "any user" or a 32-bit-truncated xuid and found no save, re-asking for a profile every start (F-059, F-061) | **none at any reference**; `development` still passes the raw xuid | — | must be **rewritten** for the new API | needed / **needed** | without it, patch 0008's symptom returns (HYPOTHESIS by reading) | all | a profile found again across a restart; Trials 2 and 3 |
| **0009** SPIR-V exponent adjust word | texture fetch exponent from word 3 (F-003) | `71275d3` (v0.11.0), same logic; `79f3f993` inserts code beside it later | identical | context conflict only | needed / **not needed** | none | Linux, macOS (Vulkan) | — (upstream's) |
| **0010** request the range of an out-of-sync vertex fetch | stale vertex data (F-015, F-018, F-021) | `cf75b89` (v0.11.0), same logic; **`695e8878` (development only, perf) restructures that loop**, behaviour kept | identical | conflict | needed / not needed; retire `tools/check_vertex_fetch_sync.py`'s pin-specific check | none | Vulkan and D3D12 | — |
| **0011** module from the executable's folder | deterministic module location on Linux/macOS (F-032) | `20157132` + `cf76aa0a` + `b0b39a81`, **all in v0.11.0** | upstream looks in the **SDK library's folder first**, then the executable's; appends a build postfix (`d`/`rd`) on some configurations; absolute path on Windows | high | needed / not needed for loading; **our five tests exist only in 0011** | search order differs from ours: a stray library beside the SDK would win (HYPOTHESIS) | Linux, macOS | the five tests, re-expressed; module path read back |

**Two corrections to our record**, both precisions rather than reversals:

* `docs/UPSTREAM_REPORTS.md` finding 7 placed upstream's own `LoadNamed` at v0.13.1 because that is
  where it was read; it is **already in v0.11.0** (`20157132`, committed 2026-11-08), and its
  search order was changed by `cf76aa0a` (2026-11-11).
* `nix/rexglue-sdk.nix` and `tools/check_vertex_fetch_sync.py` check pin-specific paths; on any
  migration they are re-targeted or retired, and the CI's expected test totals (1 677 / 1 668 / 5 /
  4) change, the five expected failures being fixed upstream (`b9318cab`, `420e9ecd`).

---

## 6. A contradiction in our own record, to be settled before H3 and H6 are weighed

**ESTABLISHED, by reading the pinned SDK:** at `bd833a2`, `resources/templates/codegen/pch_h.inja:324`
defines

```
#define REX_ENTER_GLOBAL_LOCK()                          \
  do {                                                   \
    rex::thread::global_critical_region::mutex().lock(); \
    ppc_global_lock_count_().fetch_add(1);               \
  } while (0)
```

— a **process-wide recursive mutex**. None of our eleven patches touches it (patch 0003 edits
`pch_h.inja` elsewhere).

**`docs/BUG-007_DIAGNOSIS.md` §3ter quotes, from a generated header named `wc2010_pch.h`,**
`#define REX_ENTER_GLOBAL_LOCK() (ctx.msr &= ~static_cast<u32>(0x8000))`, and generated loads written
`*(u32*)REX_RAW_ADDR(ea)`. Upstream, the `msr`-bit form appears only through `a07615e0` →
`ded3f1e7` → `efcd130d` (all v0.11.0, the last on 2026-10-18), and the `u32` spelling through
`36624ca1` (v0.11.0). The pinned generator emits `uint32_t`. And our manifest's project name is
**`fifawc10`**, which would give `fifawc10_pch.h`.

**So the tree §3ter quoted carries two independent fingerprints of a v0.11.0-or-later code
generator.** Two explanations fit. The private trees are on the owner's machine, but **the repository
already weighs strongly for (a) as far as the candidate is concerned**: `tools/rebuild_milestone.py`
(~l. 1078) generates with `<sdk>/bin/rexglue codegen … fifawc10_manifest.toml` from the identified
SDK store path — the pinned template, a `fifawc10_pch.h`; F-047/F-048 record the candidate's
generated tree identical, file for file, to that pristine ten-patch rebuild; and
`docs/DECISIONS.md` (F-009) records that the **technical referential** ran SDK **v0.11.0**, which
would explain both fingerprints and the `wc2010` name:

| | |
|---|---|
| (a) | §3ter quoted **another generated tree** than the candidate's — for instance one of the technical referential's — and the candidate's own header defines the real mutex. Then R-31's sentence *"excludes nothing"* is wrong for the candidate: `mtmsrd r13` regions are serialised process-wide, and only consequences 1 (ABA on a value-CAS) and 3 (plain stores take no lock) of R-31 remain |
| (b) | the code §3ter read **was** produced by a later generator, and it is ours. **For the candidate this is close to excluded** by the evidence above. **For the milestone it stays formally open**, its generated tree already diverging from any pristine rebuild (F-046, `DIVERGENCE`) — though nothing points to a different generator |

**The confirming check is a read on the owner's machine** (arbitrage 1, §13): in the candidate's —
and the milestone's — generated tree, the name of the `*_pch.h`, the definition of
`REX_ENTER_GLOBAL_LOCK`, and a count of `uint32_t*)REX_RAW_ADDR` against `u32*)REX_RAW_ADDR`. **If (a)
is confirmed, R-31's *"excludes nothing"* is likely wrong for the candidate** and H6 weakens to its
consequences 1 and 3. Until the check, **H3 and H6 are not re-ranked**: the record keeps them as
they stand, with this contradiction attached.

---

## 7. The eight anomalies against the upstream evolutions and the other ports

In the owner's order of priority. **All are open. Every link below is a HYPOTHESIS.** *"Present at
the pin"* means the defect the upstream commit fixes was read in `bd833a2`.

### 7.1 `BUG-007` — critical. The first violation and the repetition, kept apart (R-29)

| | The repetition — **mechanism ESTABLISHED** (LOT-05B) | The first violation — **cause UNKNOWN** |
|---|---|---|
| upstream | **fixed in v0.11.0**: `1f2fabaf` forwards an unclaimed fault; `506e6a41` counts repeats at the same address and after 64 reports and dies; `cc1856f9` records a `GuestFault` instead of the log line. The report carries the **host PC**, registers, backtrace, guest address, guest thread id **and name** | **not addressed by anything upstream** |
| what it would change | the storm becomes **one crash report after ≤ 65 faults** — the game **stops** instead of running slowly. That is a behavioural change the owner has to want (arbitrage 4) | — |
| candidate leads for the first violation | — | **(i) camillerobin's hook on `sub_82050908`**, on **our own `default.xex`** (same SHA-256 `dce08ce3…de287`): *"A worker thread started early calls this with an object whose fields +76 and +80 the main thread fills a moment later. On the console the main thread always gets there first; on the phone the worker sometimes wins the race and reads guest address 4."* A start-up race, intermittent, reading guest `0x4` — **the closest public match to BUG-007's signature**, and a concrete form of H1. Not shown to be our fault site. **(ii) `89b2b2da`**: at the pin a notify listener has **no guest body**, and `ObReferenceObjectByHandle` on it succeeds and returns **0** — a title reading `SignalState` at `+4` would read guest `0x4`. Fits the `XamNotifyCreateListener` coincidence; does **not** explain 2 in 20. **(iii) `d8dbcd56`**: at the pin a plain `dcbz` clears 32 bytes; **upstream's commit claims** the Xenon clears its 128-byte line (Xenia's long-standing model clears 32 for `dcbz` and 128 for `dcbz128`). If upstream is right, stale bytes in a buffer the title believes zeroed fit H4; if it is wrong, the 128-byte version over-zeroes. Not settled here. **(iv)** the three revisions of §3ter (H7–H9), unchanged: present, mechanism read, no link shown |
| what would discriminate | — | **the faulting PC**. With it, `sub_82050908`, a listener reference, a `dcbz` neighbourhood or a reservation sequence is confirmed or eliminated by reading. Without it, none can be |

**Consequence for the strategy**: the cheapest and most decisive step for BUG-007 is **diagnostic**,
not corrective — a back-port of the PC report (about 25 lines on the pin, annex B §1), and a static
reading of `sub_82050908` in our generated code. Both are LOT-05C-C/-D work, not done here.

### 7.2 `BUG-003` — grey haze and blur: possibly two defects

**The owner's own description already separates them**: haze where the coaches, the corners and
some spectators are seen; *where the haze is absent the view is blurred*; replays alike. The
upstream evolutions also fall into **two different families**, which makes the split worth testing:

| | Family | Upstream evolutions present at the pin | Other ports | Test that separates (no code change first) |
|---|---|---|---|---|
| **haze** — a lifted, washed-out veil | colour-space conversion between render targets | **`87bf97d2`** (v0.14.0): on a transfer between an 8888 and an 8888_GAMMA target the pin **applies the conversion the wrong way** — encoding twice (lighter, greyish) or decoding twice (darker). One comparison per backend, `src/graphics/vulkan/render_target_cache.cpp:3511` at the pin; the D3D12 build has it too. `c760562e` (64bpp clear halves) | earlog's Linux/Vulkan fork (`eliasantoniorodrigues1`, credited as *earlog*; §8): `render_target_path_vulkan = "fsi"` *"fixes the blue wash over the pre-match presentation screens"* (0.0.0.2, but the same renderer path family) | **`gamma_render_target_as_unorm16 = false`** — the conversion code is then not reached; and **`render_target_path_vulkan = "fsi"`** if the driver exposes fragment-shader interlock |
| **blur** — loss of detail | resolves, sampling, EDRAM aliasing, shader loops | `469b8c82` (sub-32 bpp resolve to a shifted address, negative viewport offsets), `f05a1259`/`e1d16b60` (filtering between stacked layers), `02f0093e` (a zero-count loop corrupts later loops — a blur kernel is a loop), `36cd208e` (stale texture contents), `eb9d301e`/`ae083216` (the CPU interpreter we force on mis-sizes draws and so EDRAM ownership) | **camillerobin, on our edition**: `edram_wrap_render_targets = false` — *"Half-time, replays, training ground black"* fixed by not letting the last render target wrap round EDRAM (their own setting; upstream has none). **Their symptom is a black screen, not haze or blur**; only the scenes overlap (replays) — weak support | the same scenes with the EDRAM-wrap behaviour changed **requires code** (a setting that does not exist at the pin); RenderDoc capture of a hazy and of a blurred frame |

**No commit upstream is named for depth of field.** Whether the title's depth of field is the pass
that goes wrong is **not verifiable here** (no capture, no run).

### 7.3 `BUG-002` — confetti in front of everything

**Upstream touches nothing in Vulkan depth test, write, compare, clamp, bias or early-Z** in the
whole range. What remains are **indirect** mechanisms by which depth could be lost or stale when
the confetti is drawn: `30eaa073`'s depth-ownership check that can never fire
(`render_target/cache.h:612`), `11539bc1` (draws whose depth test is NEVER claiming targets), `7226fa5f` (v0.12.0, *discard by the
source stencil in Vulkan stencil bit transfers* — depth/stencil contents after an ownership
transfer), the draw-extent errors of the CPU interpreter (`eb9d301e`, `ae083216`), and EDRAM wrapping (camillerobin).
**No other port reports BUG-002.** The decisive evidence is a **capture** of a confetti frame:
whether the confetti draw has depth testing enabled, against which depth buffer, and whether that
buffer holds the scene — **not verifiable here**.

### 7.4 `BUG-001` — crackle in the 3D scenes

| Mechanism | Present at the pin (ESTABLISHED) | Lead |
|---|---|---|
| XMA context | `7e3ecfa5` (**development only**): stale `output_buffer_read_offset` written back, drain stopping early, valid flag cleared with nothing written, init offset wiped; `c170d3fd` (v0.13.0) loop data from the wrong bits; `f4ed3d73` (v0.12.0) loop end | decoded audio repeated or skipped — clicks (HYPOTHESIS) |
| the driver | the SDL callback writes a **silent frame whenever the queue is empty**, and nothing counts it; upstream's rewrite counts underruns (`f80eb587`) | silence spliced into sound (HYPOTHESIS). camillerobin adds an audio *pacer* for devices that pull in bursts; a FIFA Street 3 fork (`0607275fba`) describes PipeWire callbacks outrunning the queue |
| timing | the audio worker's `WaitAny` polls at 1 ms (`95159d25`) against a 5.33 ms frame; XMA register writes reach the APU **through fault-based MMIO**, and a kick runs the decoder inside the SIGSEGV handler on the title's thread | CPU-starved audio in 3D scenes, where the GPU and the title load the CPU most — earlog reports crackle *"when CPU power is limited (15 W)"* |
| codegen | HossEz (another EA title, **same pin**): `std::fma` in the `fmadds`/`fnmsubs` lowering costs 30 % of an audio mixer thread; RamiChaaben8 #22 reports slow, crackling commentary in matches with hot functions in that code | CPU cost of the mixer (HYPOTHESIS) |

**The 2D/3D distinction** fits a **CPU-budget** reading (menus are cheap) at least as well as a
decoding one, and BUG-001's **run-to-run variation** (F-061, F-062) fits a timing dependence.
**The first measurement is the underrun count** — which the pin does not keep, so it needs a small
diagnostic patch (arbitrage 2).

### 7.5 `BUG-008` — `BaseHeap::Release failed because address is not a region start`

**`4c26323f`** (v0.11.0, *stop freeing guest APCs after they are delivered*) is the most specific
upstream match: at the pin `XThread::DeliverAPCs` calls `SystemHeapFree(apc_ptr)` on **title-owned**
KAPCs (`if (needs_freeing) … SystemHeapFree(apc_ptr)`, `src/system/xthread.cpp:779`; the frees at `:708` and `:756` are of SDK-owned APCs and upstream keeps the second); a KAPC that is not at the start of a heap region makes
`Release` fail with **exactly this line**, and one that is would **free title memory**. Others:
`NtFreeVirtualMemory` releasing by base and ignoring the size (`420e9ecd`/`d0de6950`), a physical
heap race (`971e765a`, weak). **No link to BUG-007 is presumed** — none of these sits on BUG-007's
path. The pin's line prints neither address nor caller; the first diagnostic is to print both.

### 7.6 `BUG-005` — settings not persisted without the explicit save

Upstream adds **no flush and no delay before exit**; the exit path changed (`55dfbdd5`, `93f853af`,
`8328622d`, `cd1c020f`) without that intent. Two content-file defects present at the pin may matter:
`5a5aec5b` (open title files of a content can lose their handles when a link is missing) and
`3755349d` (a host file's cached size not updated after a write). **What the original title does at
a console shutdown is still not established** — no port documents it; the owner's condition of a
usable reference is **not met**. Patch 0008 stays needed whatever the strategy.

### 7.7 `BUG-006` — keyboard, and coexistence with a gamepad

**Upstream still defaults `mnk_mode` to false**; so does every port read, and earlog ships
`mnk_mode = true` in its configuration. The merge of keyboard and pad states is the **same
algorithm** at `development` as at the pin; upstream added focus gating, release on focus loss,
`hid.shared_pads`, binding conflict masks and press capture around it. **No project reports on
keyboard and pad together.** The correction stays a default-configuration matter (one line), and
the coexistence check is a run with the owner, in LOT-05C-E.

### 7.8 `BUG-004` — the `rmcsave:` error

`ba6b0b78` (v0.11.0) **removes the error line** and returns a console status; `4b75f4ef` (v0.14.0)
resolves through the longest link. **No change to the order of registration** was found, so on a
migrated SDK the probe would most likely become **silent rather than different** — which would make
BUG-004 unobservable, not resolved. That must be said on the day it happens.

### 7.9 The matrix in one table

| | Priority | Strongest upstream leads (present at the pin) | Other ports | On the pin, by back-port | On v0.14.0 |
|---|---|---|---|---|---|
| BUG-007 | 1 | repeat: `1f2fabaf`, `506e6a41`; first: `89b2b2da`, `d8dbcd56` (regen), H7–H9 `d48a36c` `8585745` `5899c92` | camillerobin `sub_82050908` (**our image**) | PC report: ~25 lines, no regeneration; `89b2b2da`: high (object model) | repeat ends in a report; first: unaddressed |
| BUG-003 | 2 | `87bf97d2`, `c760562e`, `469b8c82`, `02f0093e`, `f05a1259`, `36cd208e` | camillerobin EDRAM wrap; earlog FSI | trivial to medium, **no regeneration** | all included |
| BUG-002 | 3 | `30eaa073`, `11539bc1`, `eb9d301e` (indirect) | none | trivial to easy | included |
| BUG-001 | 4 | `7e3ecfa5` (dev only), `c170d3fd`, `f4ed3d73`, driver underruns | camillerobin pacer; earlog CPU budget; HossEz `std::fma` | low (~30 lines) | `c170d3fd`, `f4ed3d73` yes; **`7e3ecfa5` not in v0.14.0** |
| BUG-008 | 5 | `4c26323f`, `420e9ecd`/`d0de6950`, `971e765a` | none | `4c26323f`: delete ~5 lines | included |
| BUG-005 | 6 | `5a5aec5b`, `3755349d` | none | trivial | included; 0008 to rewrite |
| BUG-006 | 7 | none on the default | earlog `mnk_mode = true` | one line of configuration | unchanged |
| BUG-004 | 8 | `ba6b0b78` silences it | none | — | silenced, not explained |

---

## 8. The other ports of FIFA 2010

Annex E has every source and every reservation. **No port offers a ready solution to any of our
eight anomalies**; they offer candidate checks and A/B settings.

| Project | Read at | Edition | SDK | Renderer | What it brings |
|---|---|---|---|---|---|
| **CalinGraphics** (our upstream) | `498d18a`, unchanged | 0.0.0.2 | `bd833a2` + 8 patches | D3D12 | nothing new since our fork; 0 issues, 0 PRs found |
| **RamiChaaben8** | `7ca2bea8`, unchanged | 0.0.0.2 (and a closed PR #26 for USA/Asia) | 0.10.0-era + its own large patch | D3D12 | issue #22: slow, crackling commentary in matches (Linux/Vulkan user); the released installer verifies module hashes **according to users' logs in issues #24 and #27** — the release assets were not read (a precision to `THIRD_PORT_STUDY.md` §6, whose statement about the repository's source stands) |
| **camillerobin/wc10-recomp-android** | `4d1eab6` (2026-12-03) | **ours** — accepts only `dce08ce3…` / `788474d3…` | **v0.11.0**, vendored and modified | Vulkan (Adreno/Turnip) | **the only public project on our image**: the `sub_82050908` start-up race (BUG-007), `edram_wrap_render_targets = false` (BUG-003), an audio pacer (BUG-001), `REX_FUNC_TABLE_BASE = 0x86100000` — **the same value as ours**, convergent. Its `LICENSE` is a copy of the SDK's; read as method only |
| **eliasantoniorodrigues1** (Linux/SteamOS fork of RamiChaaben8) | `b1c6052` (2026-12-01) | 0.0.0.2 | `c94f5eb` = v0.10.0 + patches | Vulkan | `render_target_path_vulkan = "fsi"` against a colour wash; `occlusion_query_enable = false` against vanishing markers; crackle under a low CPU budget; **a `/dev/shm` leak after hard exits ending in SIGBUS** |
| **HossEz/fifa-world-cup-2014-recompiled** | `d495768` | another game | **`bd833a2`, our pin**, 46 patches | — | method only: `std::fma` cost in audio; dark stadiums from CPU-read resolves; start-up race fixes in another EA title |

### 8.1 What the edition question gains, and what it does not

Two independent public sources name the disc whose hashes are ours *"(Europe) (Fr,De,It)"*, and
the reference 0.0.0.2 *"(Europe) (En,Es,Nl)"*. **The hashes are ESTABLISHED to be ours**; the
language-SKU names come from users' file names (**HYPOTHESIS** that they follow a disc-naming
convention). If they do, F-016's *"the same PAL release, built twice"* is refined to *two European
language SKUs of one release, whose executables are versions 0.0.0.2 and 0.0.0.3*. **Nothing
measured by this project changes**: the geometry of §1.1 of the third-port study stands.

### 8.2 What must never be transposed

Every `sub_…` address, every override and every setting value is tied to an edition, a renderer, a
device or an SDK version. camillerobin's addresses **refer to our image** and still have to be
checked against our own generated code before any use. RamiChaaben8's and earlog's are 0.0.0.2.
HossEz's are another game.

### 8.3 Outside the eight anomalies, recorded

The `/dev/shm` exposure earlog describes exists at our pin (unlink only in
`CloseFileMappingHandle`, `src/core/memory_posix.cpp`), and **it is the file arbitrage 15 (b) has
had removed by hand after every trial since 2026-12-08**. Upstream's `48846eeb` (v0.11.0) removes
the names left by dead processes. **ESTABLISHED as a mechanism; that it ever reached SIGBUS on our
build is not observed.**

---

## 9. The strategies compared

| | **A — keep the pin, targeted back-ports** | **B — migrate to a later stable release (v0.14.0)** | **C — migrate to an intermediate commit** | **D — independent candidates, compared under control** |
|---|---|---|---|---|
| expected benefits | the strongest leads one by one: the PC report (BUG-007), `87bf97d2` (BUG-003), `4c26323f` (BUG-008), XMA fixes (BUG-001); **each attributable**, because only one thing changes | 614 commits at once: every fix of §4, **macOS work** (arm64 faults, 16 KiB pages, MoltenVK packaging), the five expected test failures and F-042's race gone | none specific: v0.11.0 has the repeat fix and the restructuring, but **not** the December GPU fixes nor the three revisions of §3ter (all v0.14.0); v0.13.x has neither | A's attributability **and** B's breadth, and an answer to *does the migration change the anomalies?* by measurement |
| regression risk | low per back-port; each touches a few lines | **high**: new kernel object model, new MMIO, new threading, new filesystem, new app API — and **the global lock around reservation sequences stops being a mutex** (§4, §6): if explanation (a) of §6 holds, B removes a serialisation the candidate has today | as B, with fewer fixes | each candidate's own; mitigated by comparing them |
| technical complexity | low to medium per item; **`89b2b2da` is high** (object model) | high: rewrite 0006, 0008 and the overlay of 0007; rewrite `pc/src` against `REX_TITLE_APP`/`REX_SETTING`; new manifest fields; regenerate | as B | A + B |
| local patches | the eleven, unchanged 0001–0005 and 0009–0011 (eight) dropped for upstream's; **0006 and 0008 rewritten**; 0007 replaced by porting its overlay to upstream's flag; 0011's tests re-expressed | depends on the commit: 0002, 0003, 0005 not upstream before v0.12/v0.13 | both sets |
| the eight anomalies | targeted, one variable at a time | all upstream leads at once — **unattributable** if something changes; BUG-004 silenced; `7e3ecfa5` and the jump-table fixes not included (development only); **BUG-007 exposed to the change of global-lock semantics** | partial | attributable on A, broad on B |
| generated guest code | **unchanged** if only runtime back-ports are taken — the candidate's code stays **file-for-file identical** to LOT-05B's (F-047, F-048); `d8dbcd56`-type codegen fixes are a separate decision | **regenerated**: new decoder (`5c81126d`), templates, `REX_PHYSICAL_OFFSET_IN_CODE` (`10acc0da`), boundary changes (the jump-table fixes being *development only*) | regenerated | A unchanged, B regenerated |
| compatibility with our edition | proven (the milestone) | to re-prove: our `pc/config/*.toml` keys are still accepted (annex C §1.4), but `c2cc6aef` (**development only**) refuses an executable whose section digest differs; camillerobin runs **our edition on v0.11.0**, which is encouraging, not proof | as B | A's proven; B's to re-prove, and the comparison itself is what proves it |
| reproducibility | the Nix derivation of `bd833a2` is unchanged in kind; one new store path per candidate | new derivation, new expected test figures, F-008/F-009 to redo | as B | two derivations |
| maintainability | **decreases** with each back-port onto a tree upstream no longer resembles | **increases**: upstream's own fixes, upstream's own tests | middling | B's, once decided |
| validation effort | per back-port: the scenes concerned plus the non-regression set | **the whole LOT-05B campaign again**, every figure restarting | as B | **largest**: both, side by side |
| LOT-06 (macOS) | weak: `8b1933da` and the 16 KiB-page work would have to be back-ported, and `LOT-06_MACOS_PREPARATION.md` already found two pin obstacles (SSE flags, binutils) | **strong**: the macOS work is upstream's | partial | settles the SDK for LOT-06 on evidence |

**Why C has no viable commit.** The breaking changes come first: the new application API and the
handle-table kernel (`71851734`, `a07615e0`) are both of 2026-10-01, the first days after the pin,
while the fixes that matter for BUG-003 and the three §3ter revisions are of December (v0.14.0). Any
intermediate commit pays B's migration cost and receives fewer of its fixes.

**What D must not become**: two candidates are not two times the evidence for a rare event —
BUG-007 at 2 in 20 stays rare on both (`docs/ROADMAP.md`, strategy 3). D buys **attribution and a
migration decision**, not frequency.

---

## 10. Recommendation

**Strategy D, as two stages, and not as two simultaneous candidates from day one.**

1. **Stage 1 — the A-candidate, on the pin, runtime only.** Patches each decided one by one by the
   owner (as `0009` and `0010` were), **none of which changes the generated code**, so that
   LOT-05B's evidence stays comparable. **This collides with a standing rule** —
   `LOT-06_MACOS_PREPARATION.md` §0: *"Backports allowed one by one … A programme of them is a
   version change by another name and is not allowed"* — **if the whole list below is taken.** So
   stage 1 is proposed in two forms, for arbitrage 3: **the narrow form** — the diagnostic patches
   of item 1 and at most one or two corrective back-ports, each with its own decision; or **the
   full list**, which needs the owner to amend or set aside that rule for LOT-05C explicitly:
   1. **diagnostic first**: log the host PC, the guest thread and the guest function of the first
      unclaimed fault (the essential part of `506e6a41`/`cc1856f9`, ~25 lines), **with the loop
      either kept or ended — arbitrage 4**; print the address and the caller in `BaseHeap::Release`
      (BUG-008); count audio underruns (BUG-001);
   2. **then the corrective back-ports** with the most direct mechanism: `87bf97d2` (one line per
      backend), `4c26323f`, `c170d3fd` and `7e3ecfa5`, `02f0093e`, the `30eaa073` items, `11539bc1`,
      `469b8c82`; `48846eeb` for `/dev/shm`;
   3. **and the configuration A/Bs that need no code at all**, which come before any patch on the
      same scene: `gamma_render_target_as_unorm16 = false`, `render_target_path_vulkan = "fsi"`.
   Codegen fixes (`d8dbcd56` `dcbz`, jump tables) are **kept out** of stage 1: they need a
   regeneration, and a regeneration ends comparability. They are proposed to the owner apart.
2. **Stage 2 — the B-candidate, `v0.14.0`**, prepared in parallel as an **independent** build that
   does not replace the A-candidate, and compared with it on the same protocol. It answers whether
   the migration changes the anomalies, and **it is the natural SDK for LOT-06** — the argument
   that `docs/ROADMAP.md` already recorded for settling this study before macOS.
   **Its specific risk for BUG-007**: on v0.14.0 `REX_ENTER_GLOBAL_LOCK` is no longer a mutex (§4,
   §6), so the B-candidate changes the serialisation of reservation sequences — one more reason it
   is compared with the A-candidate and never substituted for it.
   **`development` is not a target** while its module system changes daily (`fcc64b31`,
   `47ca3c8d`, `c039547d`, all on 2026-12-12). `7e3ecfa5` and the four jump-table fixes (`5f7e1d4b`, `7d8175ef`, `aeaeaddb`, `ee8bbf4f`) are *development only* and would be back-ports onto v0.14.0 — the last four changing generated code.

**Why not A alone**: the macOS port would inherit the back-port programme the rule above forbids, on a tree upstream no longer
resembles — which `LOT-06_MACOS_PREPARATION.md` §0 itself calls *"a version change by another
name"*. **Why not B alone**: BUG-007's first violation is untouched upstream, and on a migrated build
nothing measured in LOT-05B would remain comparable; a change in an anomaly could not be attributed.
**Why not C**: the fixes that matter for BUG-003 and the three §3ter revisions are all in v0.14.0.

**Before either stage**, the contradiction of §6 must be settled: it decides how H3 and H6 are read,
and possibly what the candidate is.

---

## 11. Implementation plan — for LOT-05C-B and after, **nothing of it is done here**

| Phase | Step | Depends on |
|---|---|---|
| **B** (arbitrage) | the owner rules on §13 | this dossier |
| **C** — A-candidate | C1. the §6 reading on the owner's machine (a few `grep`, no run) | arbitrage 1 |
| | C2. the diagnostic patches, each with its own test in the SDK's suite or a check in CI, on a new eleven-plus-N derivation; **the milestone and the ten- and eleven-patch derivations untouched** | arbitrage 2, 4 |
| | C3. the corrective back-ports, one patch each, each with a build-time check that it is present (as F-021 did for 0010) | arbitrage 3 |
| | C4. rebuild of the candidate's **executable only** — the generated code is reused, and `tools/compare_generated_trees.py` proves the generated **text** identical. Identical text is not identical compiled code if a back-port edits an SDK header the generated code includes (through the pch): stage 1 keeps to changes **outside those headers**, or the object files are compared too | C2, C3 |
| **C** — B-candidate | C5. a `rexglue-sdk-v0140` derivation; expected test figures re-established, F-008/F-009 redone | arbitrage 5 |
| | C6. `pc/src` and `pc/CMakeLists.txt` re-targeted to `REX_TITLE_APP`/`REX_SETTING`; 0006 and 0008 rewritten; 0007's overlay ported; 0011's tests re-expressed; regeneration; Nix checks re-targeted | C5 |
| **D** — diagnosis and correction | D1. the configuration A/Bs (BUG-003) on the eleven-patch candidate, unchanged | arbitrage 6 |
| | D2. one session of the A-candidate with the PC report armed — only if BUG-007 recurs does it say anything, and nothing makes it recur (F-083) | C4 |
| | D3. the static reading of `sub_82050908` and of the listener references in our generated code, then of whatever the PC names | C1, D2 |
| | D4. captures (RenderDoc) of a hazy, a blurred and a confetti frame — tooling to be agreed (arbitrage 7) | arbitrage 7 |
| **E** — validation | §12 | D |

---

## 12. Validation and non-regression plan

**Invariants, on every candidate**: the milestone and its tag untouched; the saves, the shader
cache and the log level never modified by an instrument; the owner's configuration restored byte
for byte; the five SDK expected failures (pin) or the new figures (v0.14.0), with F-042's arbitrage
13 unchanged on the pin; no automatic relaunch.

| What | How | Pass |
|---|---|---|
| **build** | CI: the SDK's own suite with the checker; the patch-presence checks; the generated-tree comparison for the A-candidate | identical generated code (A); expected figures (B) |
| **BUG-003** | the owner's scenes — coaches, corners, the named spectators, replays — **each with and without the change**, the same match settings, screenshots taken by the owner; the configuration A/Bs before any patch; **haze and blur judged separately** | the owner's judgement, per scene and per defect |
| **BUG-002** | confetti scenes and replays | the owner's judgement; a capture if arbitrage 7 allows |
| **BUG-001** | a 3D scene and the menus, the underrun counter read, **three runs** for each build since it varies | the owner's ear plus the counter; no single-run conclusion (F-061, F-062) |
| **BUG-007** | the existing surveillance (`diag007.sh`, the capture) on every session; with the PC report, a recurrence yields a PC | a PC on recurrence; **absence of recurrence proves nothing** (2 in 20) |
| **BUG-008** | the line, now with address and caller, across matches | counts and callers, never *"gone"* on one session |
| **BUG-005, BUG-004** | Trials 2 and 3 replayed on the candidate | profile, settings, competition read back; the `rmcsave:` line counted — or its silence noted as such |
| **BUG-006** | per-key protocol and the keyboard + pad coexistence, with the owner | each of 25 binds; both devices together |
| **non-regression** | a full match, the World Cup mode, three matches in one process (Trials 1, 3, 4) | as LOT-05B, figures compared to LOT-05B's on the A-candidate only |
| **Windows** | not possible here (arbitrage 9): 0010's D3D12 half and 0011's Windows half have never been compiled, and any back-port touching D3D12 joins that list | recorded, not claimed |

---

## 13. The arbitrages that genuinely need the owner

| | Question | Options | This dossier's proposal |
|---|---|---|---|
| **1** | The §6 contradiction | (a) the owner reads the candidate's generated header and counts two patterns, on their machine; (b) leave it | **(a)** — a few `grep`, no run; it decides how H3/H6 are read and whether the candidate is what the record says |
| **2** | Diagnostic patches on the pin (PC report; `BaseHeap::Release` address and caller; audio underrun counter) | allow / refuse / one at a time | allow, one at a time, each a patch with its own test, **outside** the milestone's derivations |
| **3** | Corrective back-ports onto the pin — and the rule that forbids *a programme* of them (`LOT-06_MACOS_PREPARATION.md` §0) | (a) the narrow form: diagnostics plus one or two back-ports, each decided apart; (b) the full list of §10, with the rule amended or set aside for LOT-05C | **(a)**: `87bf97d2` and `4c26323f` first — one line and five lines, the most direct mechanisms; anything more waits on what they and the diagnostics show |
| **4** | What happens on an unclaimed fault | keep the loop and log the PC once / end in a crash report after N repeats as upstream does | **log once and keep the loop** for the first candidate, so a session is not lost and the behaviour stays comparable; upstream's termination as a later step |
| **5** | The B-candidate | v0.14.0 / `development` / none | **v0.14.0**, prepared in parallel, after stage 1 is under way |
| **6** | Configuration A/Bs on the existing candidate (`gamma_render_target_as_unorm16`, `render_target_path_vulkan`) | allow / refuse | allow, one per session, restored byte for byte after |
| **7** | Frame captures (RenderDoc or the SDK's own) on the owner's machine | allow / refuse | allow, for BUG-002 and BUG-003 only |
| **8** | Codegen fixes (`d8dbcd56`, in v0.12.0; and the jump-table series, *development only* — in no release, so not in a v0.14.0 candidate either) | defer / a separate regenerated candidate | **defer**: they end comparability; reconsider if the PC of a BUG-007 recurrence lands near a `dcbz` |
| **9** | The SDK for LOT-06 | the pin (as `LOT-06_MACOS_PREPARATION.md` §0 says today) / v0.14.0 | decided **after** stage 2, on its evidence — but the macOS argument already weighs for v0.14.0 |
| **10** | `/dev/shm` (`48846eeb`) | back-port / keep arbitrage 15 (b)'s manual removal | back-port with stage 1: it is the root of a rule applied by hand since 2026-12-08 |

---

## 14. Limits of the study, and what could not be verified here

| | |
|---|---|
| **nothing was run** | no SDK was built at any upstream reference, no test was run there, no game was launched; *"fixed upstream"* means the defective code is gone and its replacement was read |
| **the private material** | logs, generated trees, binaries, saves and shader cache are on the owner's machine and were not accessed: §6, the static reading of `sub_82050908`, the APC and listener call sites, and every frame of the anomalies are **not verifiable here** |
| **volume** | 675 commits: the annexes classify all of them from subjects and paths; only a subset was read line by line — about a hundred in the codegen pass alone, and the commits each annex details in its own sections. A relevant change hidden under an unrelated subject can have been missed — `30eaa073` is an example of one that was nearly missed (a D3D12-sounding subject with Vulkan and shared fixes) |
| **other ports** | the per-repository GitHub API answered **403** for every other repository; issue comments were read for three issues only, as page summaries; release assets were not read; forums were searched twice with no result |
| **edition names** | the SKU names of §8.1 rest on users' file names |
| **Windows** | no Windows build exists to check anything against (arbitrage 9) |
| **the relevance of every lead** | **all HYPOTHESIS**. The study narrows where to look; it shows no cause |

---

## 15. The independent review

See §16.

---

## 16. The independent review, and what it changed

An independent review of this dossier, its annexes and F-091/F-092 was made on 2026-12-13 by a
separate reviewer given the documents and the sources, not this dossier's conclusions. It
re-checked about a hundred cited commits, the pin-side defects behind the main leads, the apply
trials, the other ports' quoted sources, and the CI record of F-091 against GitHub.

**Verdict: favourable with reserves** — four major findings, fourteen minor. **All were found
right on checking and are corrected** in this version:

| | Finding | Correction |
|---|---|---|
| **1 (major)** | the four jump-table fixes were placed in v0.14.0; they are **development only** | §3, §4, §9, §10, arbitrage 8, annex C |
| **2 (major)** | §4 said a migration changes nothing for PowerPC atomics; it **turns the global lock from a mutex into an `msr` bit** | §4, §9 (B's regression risk and anomalies) |
| **3 (major)** | §6 said the two explanations could not be told apart; the repository **already weighs for (a)** for the candidate (`tools/rebuild_milestone.py`, F-047/F-048, F-009) | §6 rewritten; (b) split between candidate and milestone |
| **4 (major)** | stage 1 as written is **a programme of back-ports**, which `LOT-06_MACOS_PREPARATION.md` §0 forbids | §10 stage 1 in a narrow and a full form; arbitrage 3 |
| 5 | wrong line numbers for `4c26323f` | `xthread.cpp:779` (§0, §7.5, annex B) |
| 6 | camillerobin's EDRAM-wrap symptom is a black screen | §1, §7.2 |
| 7 | the 128-byte `dcbz` is upstream's claim | §7.1 |
| 8 | patch counts disagreed | §1, §9 |
| 9 | §15 pointed to a missing section | this section |
| 10 | the F-042 index row | `docs/DECISIONS.md` |
| 11 | PR nº 3 not recorded | F-092 |
| 12 | §7.4 contradicted itself | reworded |
| 13 | two overstated sentences in §1 | reworded |
| 14 | two sources to qualify (RamiChaaben8's installer; the full hashes) | §1, §8 |
| 15 | `7226fa5f` missing from BUG-002's leads | §7.3 |
| 16 | identical generated text is not identical compiled code | §11 C4 |
| 17 | C and D thin in §9 | §9 |
| 18 | date convention; *earlog* undefined at first use; 5.5 ms is 5.65 ms; annex D's apply logs were in the session scratchpad and are not kept | §0, §7.2, F-042; the logs' **results** are in annex D §0 |

**What the review confirmed**: the upstream state and counts; the pin-side presence of the defects
behind `87bf97d2`, `d8dbcd56`, `89b2b2da`, `30eaa073`, `7e3ecfa5`; the §6 template; the camillerobin
quotation and hashes; the apply trials; the CI record of F-091; and that **no anomaly is presented as
resolved**, BUG-007's first violation and repetition are kept apart, and no link between BUG-007 and
BUG-008 is presumed. **Privacy**: no user name, host name, personal path or configuration-file name
of the owner's machine was found.
