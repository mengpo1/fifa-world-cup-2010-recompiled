> **Annex D of the LOT-05C-A dossier** (`docs/LOT-05C-A_SDK_STUDY.md`). A working annex prepared by a read-only research pass over public sources on 2026-12-13; the items the dossier relies on were re-read by its author (dossier §2). Local paths of the study environment are elided as `scratchpad/…`. **No statement here closes or attributes any anomaly.**

# LOT-05C-A — Matrix of the eleven local SDK patches against upstream ReXGlue

Scope: `patches/rexglue-sdk/0001…0011` (pin `bd833a2` == v0.10.1) compared with upstream
`rexglue/rexglue-sdk` at **v0.11.0** (a3e1d82), **v0.12.0** (80d48f4), **v0.13.1** (0834472),
**v0.14.0** (54dc932) and **origin/development** (0e2b759a, 2026-12-12).
Read-only study. Nothing in the project repository was modified.

Labels: **ESTABLISHED** = read in the patch, the upstream source, a diff, or an `apply` run made for
this report. **HYPOTHESIS** = inference not verified by reading or running. No statement here says
any patch or upstream commit fixes any BUG-00N.

Sources read: every patch in full, `patches/rexglue-sdk/README.md`, `nix/rexglue-sdk.nix`,
`docs/DECISIONS.md` (F-003, F-015, F-018, F-021, F-023, F-029, F-030, F-031, F-032, F-034, F-055,
F-061), `docs/FEASIBILITY.md` §4/§6, the host glue that consumes patch APIs (`pc/src/fps_overlay.*`,
`pc/src/fifawc10_app.h`, `launcher/Settings.cs`, `pc/fifawc10_manifest.toml`, `pc/config/default.toml`).

---

## 0. Method and raw results of the apply trials (ESTABLISHED)

Worktrees (detached) created only under the scratchpad:
`scratchpad/wt-bd833a2`, `wt-v0.11.0`, `wt-v0.12.0`, `wt-v0.13.1`, `wt-v0.14.0`, `wt-development`
(all reset clean after the trials). Per-patch logs: `scratchpad/applylogs/<tag>-<nnnn>[-3way].txt`.

1. **Baseline at the pin**: on `wt-bd833a2` the eleven patches apply **in sequence** with
   `git apply --check` then `git apply` (11/11 OK, 32 files touched), and each one also applies
   **alone** on a pristine pin (11/11 OK). So the trial harness is sound.
2. **Plain `git apply --check`, each patch alone**: **FAIL for all 11 patches at all five upstream
   refs** (v0.11.0, v0.12.0, v0.13.1, v0.14.0, development). The cause is mostly "No such file or
   directory" (file moved/split/removed), otherwise "patch does not apply" (content rewritten).
3. **`git apply --3way --check`**: only **0001 succeeds**, at every ref; applying it for real with
   `--3way` on v0.14.0 and development produces an **empty diff** — i.e. the change is already
   upstream. Everything else fails (missing files in the index; 0009–0011 also lack `index` lines, so
   git reports "repository lacks the necessary blob"). A partial `--3way --include='resources/*'` of
   0003 on v0.14.0 yields **add/add conflicts** in the four templates against upstream's own
   `REX_FUNCTION_TABLE_BASE`; a partial `--3way` of 0006 on `src/kernel/xboxkrnl/xboxkrnl_video.cpp`
   yields 2 conflict blocks.
4. **Path-remapped trial** (patch paths rewritten to their upstream locations, copies under
   `scratchpad/remapped/`): forward `--check` still fails for every patch at v0.11.0, v0.14.0 and
   development (2–25 errors each) and **reverse** `--check` also fails for every patch, including
   the three that are functionally upstream (0001, 0009, 0010). Reason (ESTABLISHED by reading the
   upstream hunks): upstream rewrote the surrounding code (`uint32_t`→`u32`, `fmt::`→`std::`,
   `REXGPU_ERROR`→`REX_FAIL`, `KernelState`→`ModuleRegistry`, cvars→`REX_SETTING`, etc.), so no
   textual rebase is possible: **every patch that is still wanted must be re-written, not rebased**.

### 0.1 File moves (ESTABLISHED: `git cat-file -e` and `git ls-tree` at each ref)

All `src/system/*`, `src/graphics/*`, `src/core/dynlib_*`, `include/rex/system/*`,
`include/rex/graphics/*`, `include/rex/codegen/config.h`, `include/rex/image_info.h`,
`include/rex/kernel/xboxkrnl/video.h`, `include/rex/ui/imgui_dialog.h`, `src/ui/imgui_drawer.cpp`,
`src/ui/rex_app.cpp`, `src/kernel/xam/*` are **absent from v0.11.0 onward** (identical result at
v0.12.0, v0.13.1, v0.14.0, development). Unchanged paths: `src/kernel/CMakeLists.txt`,
`resources/templates/**`, `src/codegen/codegen_writer.cpp`, `src/codegen/config.cpp`,
`include/rex/platform/dynlib.h`, `tests/unit/CMakeLists.txt`, `src/kernel/xboxkrnl/xboxkrnl_video.cpp`.

| Pin path (patched) | Where the logic lives from v0.11.0 (read) |
|---|---|
| `src/system/kernel_state.cpp` (LoadUserModule, FindRecompiledModule) | `src/kernel/module_registry.cpp` (`ModuleRegistry::…`) |
| `src/system/runtime.cpp` (function table) | `src/kernel/title_state.cpp` (`TitleState::InstallImage`) |
| `src/system/runtime.cpp` (VFS mount of `game_data_root`) | `src/filesystem/file_system.cpp` (`ConfigureStandardMounts`) |
| `src/ui/rex_app.cpp` (game root checks) | `src/app/title_app.cpp`; XEX check in `src/kernel/title_state.cpp` via VFS `Stat` |
| `include/rex/codegen/config.h` | `src/codegen/config.h` (+ `src/codegen/config_keys.cpp`) |
| `include/rex/image_info.h` | `include/rex/ppc/image.h` |
| `include/rex/system/function_dispatcher.h`, `src/system/function_dispatcher.cpp` | `include/rex/kernel/function_dispatcher.h`, `src/kernel/function_dispatcher.cpp` |
| `include/rex/system/xmemory.h`, `src/system/xmemory.cpp` | `include/rex/kernel/heap.h`, `src/kernel/memory.cpp` (`GuestAddressSpace`) |
| `src/graphics/graphics_system.cpp` (vsync worker) | `src/gpu/xenos/xenos_graphics_driver_base.cpp` + `src/gpu/xenos/vblank_pacing.h` (dev) |
| `include/rex/kernel/xboxkrnl/video.h` | `src/kernel/xboxkrnl/video_export.h` (private header) |
| `include/rex/ui/imgui_dialog.h`, `src/ui/imgui_drawer.cpp` | `include/rex/ui/ui_system.h` (`IDialog`/`DialogBase`), `src/ui/imgui_host.cpp` |
| `src/kernel/xam/xam_content_aggregate.cpp` | `src/xam/xam_content_aggregate.cpp` |
| `src/graphics/pipeline/shader/spirv_translator_fetch.cpp` | `src/gpu/xenos/pipeline/shader/spirv_translator_fetch.cpp` |
| `src/graphics/{vulkan,d3d12}/command_processor.cpp`, `include/rex/graphics/{vulkan,d3d12}/command_processor.h` | `src/gpu/xenos/{vulkan,d3d12}/command_processor.{cpp,h}`; on development the residency helpers moved further into `src/gpu/xenos/command_processor.{cpp,h}` |
| `src/core/dynlib_{posix,win}.cpp` | `src/base/dynlib_{posix,win}.cpp`; `LoadNamed` itself in `src/base/library_name.cpp` |

Also ESTABLISHED: the host-side APIs our `pc/` glue uses with these patches — `rex/cvar.h`,
`rex/ui/imgui_dialog.h`, `rex/kernel/xboxkrnl/video.h` — **do not exist** at v0.11.0 or development.
So any SDK move rewrites `pc/src/fps_overlay.*` and `pc/src/fifawc10_app.h` regardless of patches.

---

## 1. Patch 0001 — build-usbcam-exports

1. **Function** (ESTABLISHED): uncomments `xboxkrnl/xboxkrnl_usbcam.cpp` in
   `src/kernel/CMakeLists.txt`, so the `XUsbcam*` kernel exports (Create→success, GetState→0,
   the rest stubs) are built; the game imports them.
2. **Justification**: README ("the USB camera kernel exports the game imports"); one of the eight
   patches inherited from the original Windows project. No F-entry of its own;
   FEASIBILITY §4 already noted it is upstream at v0.11.0.
3. **Upstream** (ESTABLISHED): integrated by **99745357** (2026-09-30, Tom, *refactor(kernel)!:
   replace the crt layer with a shim registry and checked export tables*) — same one-line change.
   First tag **v0.11.0**; present at v0.12.0, v0.13.1, v0.14.0, development. Not in `bd833a2`.
4. **Differences**: none in behaviour; upstream file reformatted (doc comments, `[[maybe_unused]]`,
   `MappedVoid`), same exports and return values.
5. **Conflict**: plain `--check` FAIL at all five refs (context line differs); `--3way` "applied
   cleanly" with an **empty resulting diff** on v0.14.0 and development → already applied.
   File path unchanged.
6. **Residual necessity**: **none** on any ref ≥ v0.11.0.
7. **Removal**: drop it at any upgrade; keeping it would fail `git apply` in the Nix build.
8. **Platforms**: platform-neutral (kernel export table) — Linux, Windows, macOS alike.
9. **Validation**: after an upgrade, confirm the generated import table resolves `XUsbcamCreate`
   / `XUsbcamGetState` (no "unresolved import" at start-up log).

## 2. Patch 0002 — find-module-by-file-name

1. **Function** (ESTABLISHED): in `KernelState::FindRecompiledModule`, when the exact normalized
   guest path is not registered, falls back to matching the **file name** if exactly one registered
   module has it (ambiguous → none). Also (hunk 1) passes `/*is_entrypoint=*/false,
   image_info->function_table_base` to `InitializeFunctionTable` in `LoadUserModule` — a member that
   only **0003** adds, so 0002 is **not self-contained** (ESTABLISHED by reading; that it would not
   compile alone is HYPOTHESIS, not compiled).
2. **Justification**: README: `default.xex` loads `fifadllzf.xex` by bare name, which reaches the
   lookup joined to `\Device\Harddisk0\Partition1\`. Our manifest declares
   `guest_path = "fifadllzf.xex"` (read in `pc/fifawc10_manifest.toml`). The host also registers a
   symlink `fifadllzf.xex → game:\fifadllzf.xex` (`pc/src/fifawc10_app.h`).
3. **Upstream** (ESTABLISHED): equivalent for this game by **4dd9c9c1** (2026-11-25, Tom,
   co-author Tiago Lima, *fix(kernel): find a recompiled module named through the game partition
   path*, closes #602, with a unit test) — strips the normalized `\Device\Harddisk0\Partition1\`
   prefix before comparison. First tag **v0.12.0**; absent at v0.11.0. The
   `function_table_base` argument of hunk 1 arrives with **55ef3ecc** (see 0003), also v0.12.0.
4. **Differences**: ours matches by **file name in any directory** (unique match); upstream only
   removes the **game partition prefix**. For `fifadllzf.xex` at the partition root both resolve the
   same module (ESTABLISHED from the code of both + our `guest_path`). A module in a sub-folder
   loaded by bare name would be found by ours and not by upstream's (HYPOTHESIS about behaviour, not
   exercised).
5. **Conflict**: FAIL at all refs (`src/system/kernel_state.cpp` absent; logic now in
   `src/kernel/module_registry.cpp`; remapped trial still fails: class renamed, lock changed).
6. **Residual necessity**: none at ≥ v0.12.0 for this game's layout; **needed at v0.11.0** (no
   equivalent there).
7. **Removal**: at ≥ v0.12.0 safe for this manifest (HYPOTHESIS until a module load is observed);
   at v0.11.0 removal would make `fifadllzf.xex` not found → the second module not recompiled-loaded.
8. **Platforms**: neutral.
9. **Validation**: log line of the `fifadllzf.xex` module load + "InitializeFunctionTable" success;
   upstream's own test "a module named by its game partition path runs its recompiled code".

## 3. Patch 0003 — function-table-base

1. **Function** (ESTABLISHED): new TOML key `function_table_base`; codegen emits
   `REX_FUNC_TABLE_BASE` (default `IMAGE_BASE+IMAGE_SIZE`) into `pch.h`, `init.cpp`
   (`PPCImageInfo::function_table_base`) and the indirect-call macro `REX_LOOKUP_FUNC`; the runtime
   (`FunctionDispatcher`, `Memory`) places each module's dispatch table there and checks all four
   image/table overlap combinations.
2. **Justification**: README (default.xex and fifadllzf.xex tables collide); **F-023**: value
   `0x86100000` carried over because its four premises (image ranges) were measured identical,
   `pc/config/default.toml` sets it.
3. **Upstream** (ESTABLISHED): **55ef3ecc** (2026-11-25, Tom, co-author Tiago Lima, *feat(codegen):
   place a binary's function table with function_table_base*, closes #604, 21 files, unit tests in
   `config_keys_test.cpp` and `function_dispatcher_test.cpp`). First tag **v0.12.0**; absent at
   v0.11.0. Later touched by 576ec3d3 (2026-12-10, *write one generated tree per variant of the
   manifest*, development only: `image_h.inja`, `manifest.cpp`).
4. **Differences** (ESTABLISHED): same TOML key name and same overlap algorithm; macro is
   **`REX_FUNCTION_TABLE_BASE`** upstream vs **`REX_FUNC_TABLE_BASE`** ours (generated code differs,
   regeneration required); upstream adds **validation**: 64 KB alignment and range
   0x80000000–0x8FFFFFFF (our `0x86100000` satisfies both — arithmetic); `Memory::InitializeFunctionTable`
   takes `(code_base, code_size, table_base)` upstream; failure goes through `REXCPU_FAIL`.
5. **Conflict**: FAIL at all refs (7 target files moved; templates: add/add 3-way conflicts against
   upstream's own lines on v0.14.0).
6. **Residual necessity**: none at ≥ v0.12.0; **needed at v0.11.0**.
7. **Removal**: at ≥ v0.12.0 replace by upstream's key — the config line stays as is; generated code
   must be regenerated by the new codegen. At v0.11.0 removal → table overlap → second module refused.
8. **Platforms**: neutral (guest address space layout).
9. **Validation**: codegen `Validate()` accepts the value; start-up log shows both tables
   initialized without overlap error; indirect calls into `fifadllzf` resolve (gameplay smoke).

## 4. Patch 0004 — precise-vblank

1. **Function** (ESTABLISHED): in the GPU vsync worker, (a) resyncs instead of bursting when more
   than 4 intervals behind, (b) computes the time to the next vblank and on Windows waits on a
   `CREATE_WAITABLE_TIMER_HIGH_RESOLUTION` timer until 0.5 ms before; elsewhere `Sleep(1 ms)` when
   > 0.7 ms remains, otherwise `MaybeYield()` spin.
2. **Justification**: README ("high-resolution timer instead of `Sleep(1)`"; Windows `Sleep(1)` can
   oversleep by a ~15.6 ms tick). Inherited Windows patch; no F-entry.
3. **Upstream** (ESTABLISHED): equivalent by a chain, all in **v0.11.0**:
   **ecf56926** (2026-10-25, *perf: wait for work instead of spinning in the Xenos workers and the
   null GPU*) — sleeps the remaining time to the deadline (cap 50 ms) instead of 1 ms;
   **07b6be0d** (2026-10-17, *fix(core): hold timed waits to their deadline…*) and **ded3f1e7**
   (2026-10-02) — Windows `SleepFor` uses a thread-local high-resolution waitable timer plus a
   250 µs spin tail; **71d87f88** (2026-11-02/08, *feat(gpu): add the graphics system and the Xenos
   drivers*) — `DeliverVblanks` with `kMaxVblankCatchUp = 4` (skip and restart schedule when behind).
   **62b2c3f9** (2026-11-26, v0.12.0) adds `gpu.vblank_rate` and moves the helpers to
   `vblank_pacing.h`. POSIX `SleepFor` = `nanosleep` with EINTR retry.
4. **Differences**: same intent; catch-up policy differs in detail (ours: resync when > 4 intervals
   late; upstream: deliver at most 4 then restart at now). Upstream has a configurable vblank rate.
   Ours spins with `MaybeYield` for the last 0.7 ms on Linux; upstream sleeps by `nanosleep`.
5. **Conflict**: FAIL at all refs (`src/graphics/graphics_system.cpp` absent).
6. **Residual necessity**: none at ≥ v0.11.0 (HYPOTHESIS that timing quality is equivalent; not
   measured).
7. **Removal**: drop at upgrade. At the pin on Linux, removal returns to "MarkVblank then sleep
   1 ms" (≤ ~1 ms jitter + burst after a stall) — HYPOTHESIS on magnitude.
8. **Platforms**: mainly **Windows** (tick granularity). On **Linux/macOS** only the resync and the
   sub-ms spin matter. Bears on guest frame/vblank pacing, which is one of the timing leads listed
   for BUG-001 (no causal claim).
9. **Validation**: measure vblank interval distribution (log `MarkVblank` timestamps or a perf
   counter) before/after; check CPU usage of the "GPU VSync" thread.

## 5. Patch 0005 — disc-image-game-root

1. **Function** (ESTABLISHED): `game_data_root` may be a regular file → mounted with
   `DiscImageDevice` as `\Device\Harddisk0\Partition1`; `ReXApp` accepts a file as root and skips the
   host-side entry XEX existence check when the root is an image.
2. **Justification**: README (".iso as game root"). Inherited Windows patch; no F-entry. Linux
   protocol stages modules from the ISO (`tools/stage_edition.py`); whether the Linux runs use an
   ISO or a folder as `game_data_root` was **not established** in what I read.
3. **Upstream** (ESTABLISHED): **f24653ae** (2026-11-22, Cioscos, *feat(filesystem): accept a disc
   image as the game root*, with tests) — first tag **v0.13.0** (so in v0.13.1); generalised by
   **9b562519** (2026-12-05, Tom, *feat(filesystem): mount a disc image or package as the game*) —
   first tag **v0.14.0** (detects GDFX / STFS / SVOD by first bytes; writable overlay folder).
   Entry XEX check is done through the VFS (`GetFileSystem()->Stat("game:\…")`) in
   `title_state.cpp`, so it works with images.
4. **Differences**: equivalent at v0.13.x; v0.14.0+ is a superset (packages, write overlay). Ours
   uses `is_regular_file` only, no content sniffing.
5. **Conflict**: FAIL at all refs (`runtime.cpp`, `rex_app.cpp` absent).
6. **Residual necessity**: needed at v0.11.0/v0.12.0; none at ≥ v0.13.0.
7. **Removal**: at ≥ v0.13.0 none; below, an ISO root would be refused at start.
8. **Platforms**: neutral.
9. **Validation**: launch with an ISO root and with a folder root; confirm `game:` mount log line
   and XEX load.

## 6. Patch 0006 — frame-rate-limit-and-swap-count

1. **Function** (ESTABLISHED): cvar `frame_rate_limit` (0–240, GPU category); `VdSwap_entry`
   holds the **guest presenting thread** so swaps are ≥ 1/limit apart (sleep then yield-spin,
   restart after a stall); atomic `vd_swap_count` exported as
   `rex::kernel::xboxkrnl::VdSwapCount()`.
2. **Justification**: README: the launcher's 30 fps option and the FPS counter. Consumers (read):
   `launcher/Settings.cs` writes `frame_rate_limit = …`, `pc/src/fps_overlay.cpp` calls
   `VdSwapCount()`, `pc/src/fifawc10_app.h` logs the cvar.
3. **Upstream** (ESTABLISHED): **partial / different design**. Since **v0.11.0**
   (**71d87f88**, with `b0b39a81`): `GraphicsSettings::frame_limit` (f64, 0–1000, "Most presents per
   second") applied in the **host present thread** (`src/gpu/present_thread.cpp`), and
   `IGraphicsSystem::GetFrameStats()` → `FrameStats{frame_time_ms, fps, frame_count}`
   ("title frames since launch"), counted by the present thread when `WaitForFrame` reports a new
   swap. `71a2d5c3` (2026-12-06, v0.14.0, *per frame counter CSV, run limits…*) adds perf counters.
   No guest-side limiter in `VdSwap` at any ref (read at development).
4. **Differences**: ours throttles the **guest** in VdSwap; upstream throttles **host presents**.
   Whether upstream's limit back-pressures the guest is **HYPOTHESIS (not verified)**; if not, the
   game would keep running its own pace and only presentation would be limited. Upstream
   `frame_count` coalesces swaps that arrive between two present-thread wakeups, so it can be lower
   than a VdSwap count (ESTABLISHED from the code shape; magnitude not measured). Key name differs
   (`frame_rate_limit` vs `gpu.frame_limit`), so `launcher/Settings.cs` would need changing.
5. **Conflict**: FAIL at all refs (`include/rex/kernel/xboxkrnl/video.h` gone; `xboxkrnl_video.cpp`
   exists but conflicts: 2 conflict blocks with 3-way partial).
6. **Residual necessity**: **still needed** if the 30 fps option must pace the **game** exactly as
   today and if the FPS overlay must count VdSwap calls; the counter part is replaceable by
   `GetFrameStats()`.
7. **Removal**: launcher 30 fps option silently ineffective (unknown key) unless mapped to
   `frame_limit`; FPS overlay must be rewritten (its header and API are gone anyway). Behavioural
   difference of guest vs host throttling is unmeasured.
8. **Platforms**: neutral code (std::chrono / std::this_thread). Launcher is Windows-only; on Linux
   the cvar is set by config file.
9. **Validation**: at 30 fps limit, measure VdSwap interval and game-logic speed (match clock vs
   wall clock) on both designs; compare overlay FPS with an independent present counter.

## 7. Patch 0007 — dialogs-without-continuous-repaint

1. **Function** (ESTABLISHED): `ImGuiDialog::WantsContinuousPaint()` (default true);
   `ImGuiDrawer::Draw` requests a UI repaint only if some dialog wants it. Our `FpsOverlay` returns
   false.
2. **Justification**: README: an overlay that only changes with the game's frames should not keep
   the window repainting at display refresh.
3. **Upstream** (ESTABLISHED): equivalent API since **v0.11.0** via **adcfb164** (2026-11-03,
   Tom, *feat(ui): add the UI system and the SDL3 UI driver*): `IDialog::NeedsContinuousPaint()`,
   `DialogBase` default **true**, achievement toast overrides it; unit test
   `tests/unit/ui/imgui_dialog_test.cpp`. **But** at v0.11.0, v0.14.0 and development
   `ImGuiHost::NeedsContinuousPaint()` has **no caller** in `src/` or `include/` (grep). Upstream
   overlays are drawn by the present thread's `overlay_hook` on each present, and that loop wakes on a
   new frame or a 100 ms timeout (read in `present_thread.cpp`), so there is no display-rate UI
   repaint loop for the flag to suppress (HYPOTHESIS on runtime behaviour; read only).
4. **Differences**: name (`NeedsContinuousPaint` vs `WantsContinuousPaint`), base class
   (`DialogBase`/`IDialog` vs `ImGuiDialog`), and upstream's flag appears not to drive anything.
5. **Conflict**: FAIL at all refs (both files gone).
6. **Residual necessity**: none at ≥ v0.11.0 (the mechanism it tames is gone — HYPOTHESIS above).
7. **Removal**: at the pin, removal → FPS overlay makes the UI repaint at display refresh (extra
   CPU/GPU load; pin behaviour, HYPOTHESIS on magnitude). After upgrade: port overlay to `DialogBase`.
8. **Platforms**: neutral (presenter is Vulkan on Linux/macOS, D3D12 on Windows).
9. **Validation**: with `show_fps` on, compare present/paint rate and CPU usage with overlay
   shown vs hidden.

## 8. Patch 0008 — aggregate-enumerator-user-saves

1. **Function** (ESTABLISHED): `XamContentAggregateCreateEnumerator` maps xuid `0`, `-1` or
   "low 32 bits of the signed-in xuid with high bits zero" to the signed-in user's xuid
   (`B13EBABEBABEBABE` default); `content_type == 0` enumerates SavedGame, Marketplace, Publisher;
   always adds common (xuid 0) content; logs at INFO.
2. **Justification**: README: the game passes `00000000BABEBABE`, found no save, asked for the
   profile setup each start and wrote a new save each time. **F-061** (Trial 2 session B): save
   found across a restart, no profile setup, file not rewritten — "patch 0008's symptom not
   happening". Bears on the save path, which is a lead area for BUG-005 / BUG-004 (no causal claim).
3. **Upstream** (ESTABLISHED): **not integrated** at any ref. Development's
   `src/xam/xam_content_aggregate.cpp` still passes the caller's `xuid` unchanged to `ListContent`,
   uses a single `content_type`, and adds common content only when `profile_xuid != 0`.
   `ContentManager::ResolvePackageRoot` formats `{:016X}` of the given xuid (no normalisation);
   default profile xuid still `0xB13EBABEBABEBABE` (`src/xam/user_profile.cpp`). The file's
   history since the pin is refactors only.
4. **Differences**: n/a (ours is the only implementation).
5. **Conflict**: FAIL at all refs (file moved to `src/xam/`, API renamed: `REX_KERNEL_STATE()` →
   `CurrentXAM()`, enumerator built with `StaticItemList`/`CreateEnumerator`). Must be re-written.
6. **Residual necessity**: **still needed** on every upstream version for this game (ESTABLISHED
   that the code path is unchanged; game behaviour without it was the README symptom).
7. **Removal**: return of "profile setup on every start / new save each time" (expected from the
   README record; not re-measured on upstream).
8. **Platforms**: neutral (affects all OSes equally).
9. **Validation**: start, save, restart: no profile prompt; save listing unchanged (same files,
   sizes, mtimes) as in F-061; log line with `xuid=00000000BABEBABE … added N items`.

## 9. Patch 0009 — spirv-fetch-exp-adjust-word

1. **Function** (ESTABLISHED): SPIR-V translator reads texture-fetch exponent adjust (bits 13:18)
   from fetch-constant **word 3** instead of word 4.
2. **Justification**: **F-003** (accepted 2026-12-06): Vulkan-only defect at the pin; DXBC already
   used word 3; reserve: effect on this game inferred from another title, not measured.
3. **Upstream** (ESTABLISHED): **71275d34a4d3** (2026-10-15, Alex Abbatiello, *fix(gpu): use
   fetch_constant_word_3 for the exponent bias*), first tag **v0.11.0**; still present at
   development (`fetch_constant_word_3_signed` used in the `Ldexp`).
4. **Differences**: ours is the same change adapted to pin paths/member names (`builder_`,
   `id_vector_temp_`) — functionally identical (read).
5. **Conflict**: FAIL at all refs (path `src/graphics/…` → `src/gpu/xenos/…`; remapped forward and
   reverse both fail because surrounding code changed; no `index` line, so no 3-way).
6. **Residual necessity**: none at ≥ v0.11.0.
7. **Removal**: drop at upgrade. At the pin, removal reintroduces the 2^(LOD-bias bits) scaling on
   Vulkan (bears on texture sampling, a lead area for BUG-003; no causal claim).
8. **Platforms**: **Linux and macOS** (Vulkan/MoltenVK); no effect on the Windows D3D12 build.
9. **Validation**: shader translation unit test / dump of a fetch with non-zero exp_adjust; visual
   check of affected scenes.

## 10. Patch 0010 — request-the-range-when-a-vertex-fetch-goes-out-of-sync

1. **Function** (ESTABLISHED): removes the per-fetch `VertexBufferState` cache in both command
   processors, so an out-of-sync slot always calls `SharedMemory::RequestRange` before being marked
   in sync.
2. **Justification**: **F-015** (prepared), **F-018** (independent corroboration by another port
   on D3D12), **F-021** (registered, extended to D3D12, build-time check, nine-patch reference),
   **F-034** (check made structural via `tools/check_vertex_fetch_sync.py`; reserve: no test runs a
   stale range; no run without the fix exists).
3. **Upstream** (ESTABLISHED): **cf75b896f43e** (2026-10-15, Tom, *fix(gpu): request the shared
   memory range when a vertex fetch goes out of sync*), first tag **v0.11.0**; development has no
   `vertex_buffer_states_` anywhere, and the residency helpers have moved to the shared base
   `src/gpu/xenos/command_processor.{h,cpp}` with a gathered per-draw loop
   (`vfetch_gathered`) in both renderers.
4. **Differences**: ours = cf75b89 adapted to pin paths and to `REXGPU_ERROR`/`return false`
   instead of `REX_FAIL`; same logic (diff read side by side).
5. **Conflict**: FAIL at all refs (4 files moved; on development the code shape changed again).
   Note: `nix/rexglue-sdk.nix` postPatch greps `src/graphics/...` paths and
   `check_vertex_fetch_sync.py` reads the old loop shape — both would have to be re-targeted
   (HYPOTHESIS that the script would not recognise development's gathered loop; not run).
6. **Residual necessity**: none at ≥ v0.11.0.
7. **Removal**: drop at upgrade together with its two guard rails. At the pin, removal brings
   back the stale-vertex-range mechanism (lead area for missing/incorrect geometry; no symptom
   attributed).
8. **Platforms**: Vulkan half → **Linux/macOS**; D3D12 half → **Windows** (read, never compiled on
   Windows per README).
9. **Validation**: re-target or retire the source checks; draw-correctness smoke on scenes with
   dynamic vertex buffers.

## 11. Patch 0011 — load-a-recompiled-module-from-the-folder-of-the-executable

1. **Function** (ESTABLISHED): adds `DynamicLibrary::LoadNamed(name)` and
   `NamedLibraryPath(name)`. POSIX: one absolute path `<exe folder>/lib<name>.so|.dylib`, nothing
   else; refuse empty or `/`-containing names. Windows: bare name unchanged to `LoadLibrary`.
   `kernel_state.cpp` uses it for recompiled modules; five CTest cases (probe + fixtures).
2. **Justification**: **F-029** (route A workaround: bare name to `dlopen` finds nothing),
   **F-030** (superseded design), **F-032** (accepted 2026-12-07, R-08…R-11), test counts
   1682/1673/5/4; F-055/F-061: Trial 0/1 module loaded with neither workaround; not the cause of
   BUG-001..003 (they appear without it; influence not measured, R-38).
3. **Upstream** (ESTABLISHED): `DynamicLibrary::LoadNamed` exists **since v0.11.0**, not v0.13.1 as
   F-032 states: introduced by **20157132** (2026-11-01, Tom, *feat(base): add rexbase with modules,
   settings, logging and the platform layer*) as `Load(GetExecutableFolder() / LibraryFileName(name))`
   — the same rule as ours; changed by **cf76aa0a** (2026-11-11, *fix(build): build the Linux
   packages against libstdc++ 13 and install libraries to lib*) to search **the folder of the
   rexbase library first, then the executable folder**, and if neither has the file, load
   `<first folder>/<file>` (fails). Used by `ModuleRegistry::LoadUserModule` since **b0b39a81**
   (2026-11-02). All three first tagged **v0.11.0**; `src/base/library_name.cpp` identical at
   v0.11.0 and development.
4. **Differences** (ESTABLISHED): (a) upstream searches `GetLibraryFolder()` (folder of rexbase)
   before the exe folder — in our Nix layout rexbase is in the store, so a module there would win
   (HYPOTHESIS: none is placed there); (b) upstream on **Windows** passes an absolute
   `<folder>\<name>.dll` (ours: bare name, unchanged); (c) upstream does not refuse names with `/`
   or empty names explicitly; (d) no `NamedLibraryPath` and no error text naming the path; (e) no
   upstream test of `LoadNamed` (only "the library folder is the folder rexbase was loaded from");
   (f) upstream also has a build-config postfix (`d`/`rd`) for `ModuleFileName`, not used by
   `LoadNamed`.
5. **Conflict**: FAIL at all refs (`dynlib.h` context differs; `src/core/dynlib_*`,
   `kernel_state.cpp` gone; `tests/unit/CMakeLists.txt` context differs). Our Nix postPatch greps
   for `src/system/kernel_state.cpp` and `src/core/dynlib_posix.cpp` would fail.
6. **Residual necessity**: none for loading at ≥ v0.11.0 (upstream does the job); the five tests
   and the "nothing but the exe folder" guarantee are ours only.
7. **Removal/adaptation**: at upgrade drop the code; decide whether to port the five tests against
   upstream's two-folder rule (two of them — `ambient-only`, `shadow` — still hold in spirit; `shape`
   and `absent` would need rewriting). Test totals in `nix/rexglue-sdk.nix` change in any case.
   Route A stays required for the milestone build (F-029/F-031).
8. **Platforms**: **Linux and macOS** (dlopen); Windows unchanged by construction (ours), changed
   to absolute path by upstream.
9. **Validation**: module load with `LD_LIBRARY_PATH` unset; `/proc/<pid>/maps` shows module from
   exe folder; on macOS `DYLD_LIBRARY_PATH` behaviour under SIP (F-032 open point).

---

## 12. Summary table

| # | Patch | Upstream equivalent (first tag) | v0.11.0 | v0.12.0 | v0.13.1 | v0.14.0 | dev | `apply --check` v0.14.0 / dev | Still needed after upgrade? | OS relevance |
|---|---|---|---|---|---|---|---|---|---|---|
| 0001 | usbcam exports | 99745357 (v0.11.0), identical | yes | yes | yes | yes | yes | FAIL / FAIL; `--3way` = empty diff | No | all |
| 0002 | module by file name | 4dd9c9c1 (v0.12.0), partition-prefix strip | **no** | yes* | yes* | yes* | yes* | FAIL / FAIL (file moved) | No at ≥ v0.12 (for this manifest) | all |
| 0003 | function_table_base | 55ef3ecc (v0.12.0), macro renamed, validation added | **no** | yes | yes | yes | yes | FAIL / FAIL (7 files moved; add/add conflicts) | No at ≥ v0.12; regenerate code | all |
| 0004 | precise vblank | ecf56926 + 07b6be0d/ded3f1e7 + 71d87f88 (v0.11.0) | yes* | yes* | yes* | yes* | yes* | FAIL / FAIL (file moved) | No | Windows mainly |
| 0005 | ISO game root | f24653ae (v0.13.0); 9b562519 (v0.14.0) superset | **no** | **no** | yes | yes+ | yes+ | FAIL / FAIL (files moved) | No at ≥ v0.13 | all |
| 0006 | frame_rate_limit + VdSwapCount | partial: `gpu.frame_limit` (host presents) + `GetFrameStats` (v0.11.0) | partial | partial | partial | partial | partial | FAIL / FAIL (header gone; conflicts) | **Yes, if guest pacing must stay** | all |
| 0007 | no continuous repaint | `NeedsContinuousPaint` (adcfb164, v0.11.0); flag has no caller | yes* | yes* | yes* | yes* | yes* | FAIL / FAIL (files gone) | No (port overlay) | all |
| 0008 | aggregate enumerator saves | **none** | no | no | no | no | no | FAIL / FAIL (moved, API changed) | **Yes, re-write** | all |
| 0009 | SPIR-V exp adjust word | 71275d3 (v0.11.0), identical logic | yes | yes | yes | yes | yes | FAIL / FAIL (moved) | No | Linux/macOS |
| 0010 | vertex fetch range | cf75b89 (v0.11.0), identical logic | yes | yes | yes | yes | yes | FAIL / FAIL (moved; dev reshaped) | No (retire guard rails) | Linux/macOS + Windows |
| 0011 | LoadNamed from exe folder | 20157132 + cf76aa0a + b0b39a81 (v0.11.0), lib-folder-then-exe | yes* | yes* | yes* | yes* | yes* | FAIL / FAIL (moved) | No for loading; tests ours only | Linux/macOS |

`*` = equivalent for this game with documented differences; `+` = superset.
At the pin (`bd833a2`) all eleven apply in sequence and alone (ESTABLISHED).

### Key findings (ESTABLISHED)

- **No patch applies textually** to any upstream tag ≥ v0.11.0, even after path remapping: the
  whole tree was moved and restyled. Moving the SDK means **re-writing 0006 and 0008** and
  **re-targeting** host glue (`pc/`, launcher key, Nix checks), not rebasing.
- **Nine of eleven** have an upstream equivalent at **v0.13.1+** (0001, 0002, 0003, 0004, 0005,
  0007, 0009, 0010, 0011); at **v0.11.0** only six (0002, 0003, 0005 are missing).
- **0008 has no upstream counterpart anywhere**; 0006's guest-side limiter has none either.
- **Correction to F-032**: upstream `DynamicLibrary::LoadNamed` is in **v0.11.0** (20157132,
  2026-11-01; behaviour changed by cf76aa0a, 2026-11-11), not first in v0.13.1.
- **0002 depends on 0003** (it passes `image_info->function_table_base`, which only 0003 adds).

### Validations required before any SDK move (proposed)

1. Regenerate code with the new codegen (`REX_FUNCTION_TABLE_BASE`) and confirm table placement.
2. Module load of `fifadllzf.xex` by bare name (0002/4dd9c9c1) and from the exe folder (0011/upstream).
3. Re-written 0008: profile prompt absent across restart, save files unchanged (F-061 protocol).
4. Re-written or replaced 0006: 30 fps option effect on game speed; FPS overlay against
   `GetFrameStats`.
5. Vblank pacing timing measurement (0004 vs upstream).
6. Retarget or retire `nix/rexglue-sdk.nix` postPatch greps and `tools/check_vertex_fetch_sync.py`;
   recompute expected ctest totals.
7. Windows build (0010 D3D12 half and 0011 Windows half were never compiled — README).
