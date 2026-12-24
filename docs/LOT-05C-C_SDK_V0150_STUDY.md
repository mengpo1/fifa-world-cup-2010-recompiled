# LOT-05C-C part 2 — ReXGlue v0.15.0 as a C-candidate: the differential study, the patch matrix, and A, B and C compared

> **Mandate.** The owner, 2026-12-21: *"2. PRÉPARATION DU LOT-05C-C. Réaliser exclusivement dans le
> cloud : étude différentielle v0.14.0 vers v0.15.0 ; analyse des changements intervenus depuis
> v0.15.0 ; matrice de compatibilité des onze correctifs historiques et des six correctifs
> supplémentaires ; analyse séparée du correctif expérimental 0201 ; identification des correctifs
> intégrés en amont, devenus inutiles, incompatibles ou encore nécessaires ; analyse des évolutions
> audio XMA, GPU, Vulkan, codegen, synchronisation, chargement des modules, stockage et compatibilité
> macOS Apple Silicon ; compilation et tests synthétiques du candidat C lorsque réalisables ;
> comparaison argumentée des candidats A, B et C ; évaluation des coûts et risques de migration."*
> Recorded in `docs/DECISIONS.md` **F-099**. Part 1 (the local results) is
> `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` (F-098); part 3 (the weekly watch) is handled
> elsewhere and is **not** touched by this work.
>
> **Restrictions kept** (§5 of the mandate): **no merge; no change to any existing pull request; no
> migration of the reference SDK; no regeneration of the game; no private data; no anomaly closed;
> the game not launched; nothing done on the Linux machine.** The C-candidate is a **new, separate**
> flake attribute; the nine-, ten- and eleven-patch SDKs, the A-candidate's three builds and the
> B-candidate keep their store paths (§9.3). Everything here was done in the cloud.
>
> **Classes**, as in LOT-05C-A: **ESTABLISHED** (read in a source, a diff, a log or a build, with its
> reference), **HYPOTHESIS** (fits the facts, not shown), **NOT VERIFIABLE HERE** (needs the owner's
> machine, the private trees, the game or a GPU). **Every link from an upstream change to one of our
> anomalies is a hypothesis.**
>
> **Annex**: `docs/lot-05c-c/upstream_commits.md` — the 105 upstream commits since v0.14.0,
> classified by the folders they touch.

---

## 0. References

| | Reference |
|---|---|
| this work's base | `claude/project-thread-l19fgq` @ **`8fbd2f111b4f2db06c7b97862b7a77e295826925`** — the head of LOT-05C-B's draft pull request nº 4, itself based on `lot-05c-a-sdk-study` (PR nº 3, `ccaf5aa`) — **read, not modified**. Work branch `claude/project-thread-29r6j0`; its own draft pull request targets `claude/project-thread-l19fgq`, so that its diff is this lot's work alone and neither PR nº 3 nor PR nº 4 changes (§12) |
| the reference SDK | `bd833a2` (v0.10.1) + the eleven patches — **unchanged**, `/nix/store/wdj0wmbh…-rexglue-sdk-0.10.1-eleven` |
| A-candidate | the eleven-patch SDK + `patches/rexglue-sdk-candidate-a/0101–0106` (F-094) |
| B-candidate | upstream **v0.14.0** `54dc932a01b044847f022810a6abbb9d4f8ca4d4` (2026-12-09), no patch (F-095) |
| **C-candidate** | upstream **v0.15.0** **`0a5135fadf3befbf7782a7417cef68c730c5b443`** (2026-12-13, the release merge on `main`), no patch — **this lot** |
| upstream read | a public clone of `rexglue/rexglue-sdk`, read-only, 2026-12-21: `main` = v0.15.0; `development` = **`173734e08603ea5890e5c731fb9526e51424553e`** (2026-12-20); the newest tag `nightly-20261219-98d64e9e` (a lightweight tag on `98d64e9e`). Detached worktrees at `bd833a2`, v0.14.0, v0.15.0 and `development` for reads and apply trials |
| volume | **v0.14.0 → v0.15.0: 71 non-merge commits** + the release merge; v0.14.0 **is** an ancestor of v0.15.0. **After v0.15.0: 34 commits** on `development` (from `77a1becb`, the commit v0.15.0 merged), **none released**; 18 of them are in `nightly-20261219-98d64e9e` |
| a subtlety | v0.15.0 is **not** an ancestor of `development` (the release merge is on `main` only); its content is `development` at `77a1becb`. Every "since v0.15.0" statement below means `77a1becb..173734e0` |

---

## 1. Decision summary

1. **v0.15.0 builds and passes its own suite in the Nix sandbox** (§9.2, run 2, on the committed
   tree): **4 904 tests, 4 890 passed, 0 failed, 14 skipped**, every skip named. A CI job is added;
   its first run is the second measurement. It is
   the B-candidate's derivation re-pointed at v0.15.0 with nothing else changed — the release's build
   needed no new workaround.
2. **No one of the seventeen patches applies to v0.15.0, nor to `development`** — `git apply --check`
   fails for all eleven historical patches, the six A-candidate patches and 0201 (§5, §6). As at
   v0.14.0, any patch carried across is **rewritten**, not rebased.
3. **What v0.15.0 adds over v0.14.0 that bears on our anomalies** is concentrated in four places, each
   a **HYPOTHESIS** as a link: the **XMA decoder** (`7e3ecfa5` context merge, drain and init offset,
   `7098dd81` split XMA1 headers — `BUG-001`); the **jump-table bounds** of the code generator
   (`5f7e1d4b`, `7d8175ef`, `aeaeaddb`, `ee8bbf4f`, *development-only* at LOT-05C-A's date, **released
   in v0.15.0** — generated-code correctness, `BUG-007` H1/H3 only remotely); **keyboard-only
   keystroke queries** (`8409ef10` — `BUG-006`); and the **physical-heap write listeners** (`0cb389b4`
   — memory, not shown to touch `BUG-008`'s line).
4. **v0.15.0 also costs more than v0.14.0 to adopt**: a **section-digest check** refuses a game
   executable whose sections differ from the recompiled code (`c2cc6aef`), the generator writes **one
   tree per variant** (`576ec3d3`), modules are declared with `rex::Module` / `REX_SERVES` /
   `REX_NEEDS` (`fcc64b31`) and started in dependency order, and the **API floor is 0.15**
   (`0c497709`). For the port this is the B-candidate's migration (application API, settings,
   regeneration) **plus** these. Nothing of it can be compiled in the cloud: it needs generated code.
5. **The strongest new lead is not in v0.15.0.** Upstream added, on **2026-12-18 and on
   `development` only** (`aee7113c`, #794), the **halving of shader-written float24 depth on the
   Vulkan path** that the Direct3D 12 path already had. Read in the source (`docs/LOT-05C-C_LOCAL_RESULTS_20261214.md`
   §5), its absence **would be** a mechanism for the **doubled depth** (the read-back step is a
   HYPOTHESIS: no read-back code is cited) the owner's M3-B-R analysis measured in
   all 15 captures. **No release carries it**, so neither B nor C has it; A could have it only as a
   back-port. That is a choice for the owner (§13, arbitrage C-3).
6. **`development` after v0.15.0 is not a candidate now**: over three days of commit dates (2026-12-18 to 12-20) it
   rewrote much of the GPU — **247 files under `src/gpu` changed, +56 988 / −44 397 lines** — in a
   wave titled *"… like the console"* (#785–#799), moved the shader front end (`d38f79aa`), and
   removed a setting (`allow_invalid_fetch_constants`, `40a04b14`). It is unreleased and moving daily.
7. **Recommendation (§10): keep A as the working candidate; make C, not B, the reference for the
   eventual migration; do not migrate now.** C supersedes B: it is B plus 71 commits, three of whose
   groups (XMA, jump tables, keystrokes) touch our anomalies, at a modest extra migration cost. The
   decisions are the owner's (§13).

---

## 2. Sources and method

| Source | How it was read | For |
|---|---|---|
| upstream `rexglue/rexglue-sdk` | public `git clone --filter=blob:none`; `git log --no-merges`, `git show`, `git merge-base --is-ancestor`, `git diff --shortstat`; four detached worktrees | §3–§8 |
| our patches | `patches/rexglue-sdk/0001–0011`, `patches/rexglue-sdk-candidate-a/0101–0106`, `patches/rexglue-sdk-experimental/0201` at `8fbd2f1` | §5–§7 |
| our record | `docs/LOT-05C-A_SDK_STUDY.md` (§3–§5, §10), `docs/LOT-05C-B_IMPLEMENTATION.md`, `docs/LOT-05C-B_LOCAL_MANDATES.md`, `docs/ANOMALIES.md`, `docs/BUG-007_DIAGNOSIS.md`, `flake.nix`, `nix/*.nix`, `pc/` | throughout |
| the owner's local results | as reported, `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` | §7, §10 |
| a Nix build | `nix build .#rexglue-sdk-candidate-c -L` in this environment's sandbox | §9 |

**Not used**: anything on the owner's machine, any generated code, any capture, any game file. **No
upstream developer was contacted**; reading public repositories is passive.

---

## 3. v0.14.0 → v0.15.0, by domain

All 71 commits are in annex A §A.1. **What each says is ESTABLISHED** (subject, diff, ancestry);
**its relevance to us is a HYPOTHESIS** unless stated.

| Domain | Commits (all in v0.15.0, none in v0.14.0) | What changes | Bears on |
|---|---|---|---|
| **audio, XMA** | `7e3ecfa5` (#738) free the AVPacket, keep the init read offset, fix the context **merge and drain**; `7098dd81` (#737) **split XMA1 frame headers across 2 KB packets**. Both add decoder tests (450 lines). `src/apu/audio_system.cpp` (the host driver, and its underrun counter) is **byte-identical** to v0.14.0 | the guest-side decoder, not the host driver | **`BUG-001`** (crackle): the strongest audio lead upstream offers; whether our title's streams hit either case is **not verifiable here** |
| **GPU — performance** | `b20cd66b` reuse Vulkan descriptors; `a76ac54c` end submissions without waiting for pipeline creation; `84f1c449` share pipelines across alpha factors and D3D12 depth bias, translate stored shaders on several threads; `9081b98d`, `3c435833` specialise FSI / ROV pixel shaders; `695e8878` skip the shared-memory lock when every page is valid; `510311a4`, `e7f7b1da`, `b319ecd1`, `d3c0c71b`, `7d94ffa0` | cost, not rendering — by their subjects. `695e8878` **restructures the loop of `cf75b89`** (= our 0010), behaviour declared kept | frame time; 0010's pin-specific check (§5) |
| **GPU — correctness** | `0cb389b4` (#761) exact write invalidation and **the physical heap's write listeners fixed**: a write-watched host page stays read-only so the watch fires, and listeners are called for the whole range of a page made valid; `0e2b759a` a D3D12/DXGI presenter reference (Windows) | stale GPU copies of CPU-written memory | `BUG-002`/`BUG-003` only remotely; `BUG-008` **not** (the `Release failed …` path is not what it changes) |
| **render targets** | `src/gpu/xenos/pipeline/render_target/cache.cpp` +77/−12 (`e7f7b1da` +72/−12, reuse idle host render targets when a surface moves its EDRAM base; `71a2d5c3` +5). **The EDRAM-wrap expression 0201 changes is unchanged** (`cache.cpp:531`, §7) | — | `BUG-003` remotely |
| **codegen** | jump tables: `5f7e1d4b` bound from the branch before the dispatch (closes upstream #740), `7d8175ef` only an `mtspr` to CTR is the `mtctr`, `aeaeaddb` shifted half-word tables read 2 bytes per entry, `ee8bbf4f` index writes found from the decoder; `8080d38e` the **section digest** of each binary written into its `PPCImage`; `576ec3d3` **one generated tree per variant**; `e8b02711` named addresses per variant. `src/codegen` + templates: **42 files, +1 680 / −193** | **changes generated code** | jump-table misreads would be **wrong control flow in the recompiled title** — a class of defect H1/H3 of `BUG-007` cannot rule out; **not shown** to concern any table of ours |
| **kernel, modules, loading** | `f490093f` recompiled code loaded through a module `TitleApp` adds; `d21d8a72` `IRecompiledImage`, `RecompiledModule`; `fa3a7cff` `IModuleLoader` and a lock over the module lists; `47ca3c8d` modules started in the order of declared needs; `fcc64b31` `rex::Module`, `REX_SERVES`, `REX_NEEDS`; `c039547d` XAM interfaces required at Connect; `9cdb7979`/`a40b6280`/`737aed29` core modules kept across runs, in-process reload, title restart; **`c2cc6aef` refuses a game executable whose section digest differs from the recompiled code**; `0c497709` **API floor 0.15** | the module system a port plugs into | migration cost (§11); `fifadllzf.xex` is a second module (F-023) and will be loaded through `RecompiledModule` |
| **synchronisation, threads** | `50afe3e7` a host thread counted from creation to its exit signal; `ce86f371`, `796d9db6` timing assumptions removed from sync and audio tests. `src/kernel/kernel_thread.cpp` **unchanged**; `src/base/threading_posix.cpp` changed **only** by `50afe3e7` (+3/−1, thread accounting: `AddThread`/`RemoveThread`) | test robustness more than runtime | F-042's class of flaky test, upstream |
| **PowerPC atomics, the global lock** | **none.** `REX_ENTER_GLOBAL_LOCK` is still `ctx.msr &= ~0x8000` at v0.15.0 and at `development` (`resources/templates/codegen/pch_h.inja:253`), as from v0.11.0 | — | **H3/H6**: M1 found a **recursive mutex** in our builds (part 1, result 1 — **reported by the owner, not verified here**), so **any** migration (B or C) still **removes the process-wide serialisation** of `mtmsrd r13` regions — the regression risk LOT-05C-A §4 named stands, unchanged by v0.15.0 |
| **storage, saves** | `bcc3e9d5` project manifests discovered, `init` without an XEX; `9882047b` `title.update_root` documented as the `update:` mount only; `d2180219` `SaveSettings` (the **host app's** settings). **The content-enumeration files are unchanged** except an unrelated `RtlDebugPrint` route (`fcf7cb5d`) | — | `BUG-005` concerns the **title's** settings; `SaveSettings` is not shown to touch them (HYPOTHESIS that it does not). **0008's case is still not handled** (§5) |
| **input** | `8409ef10` (#759) **`DEVICE_NOT_CONNECTED` for keyboard-only keystroke queries without `mnk_passthrough`** (`src/xam/input_convert.h`, with a test) | how a keyboard-only query is answered | **`BUG-006`** (keyboard): to be read against F-077's one-line configuration; a lead, not a finding |
| **macOS Apple Silicon** | `3bcddc42` **the mac-amd64 release build removed**: v0.15.0 is released for `win-amd64`, **`mac-arm64`**, `linux-amd64`, `linux-arm64` | Intel Macs dropped upstream; Apple Silicon kept | LOT-06 targets Apple Silicon only — no loss |
| **perf instrumentation** | `71a2d5c3` per-frame counter CSV, run limits, GPU timing in the command processors | — | could replace part of our `perf_log`/0006 frame counting later (HYPOTHESIS) |

---

## 4. After v0.15.0 — `development`, `77a1becb..173734e0`, 34 commits, none released

Annex A §A.2 lists them. They fall in three groups.

| Group | Commits | What it is | For us |
|---|---|---|---|
| **the GPU wave, 2026-12-18** | `f2325c3e` (#785) to `36145758` (#799), 15 pull requests: Vulkan write access and device requests; occlusion and extent queries from what is drawn; memory exports where and when the guest expects; shader translation and pipeline creation **off the draw thread**; **resolves straight into shared memory**; MIN/MAX blending and console ALU precision; the **guard band, the console's sample positions, dual-source blending**; **guest memory shared with the GPU** and resolves copied back on CPU read; SPIR-V texture fetches and control flow completed; **render-target formats, EDRAM aliasing and primitive types on Vulkan (`aee7113c`, #794)**; small surfaces kept at 1×; **D3D12 brought up to Vulkan**; vertex and texture fetches, colour store/resolve/present, shader math and tessellation *"like the console"* | **the largest GPU change since the pin's v0.11.0 restructuring**: under `src/gpu` alone **247 files, +56 988 / −44 397** from `77a1becb` | **`BUG-002`, `BUG-003`**: `aee7113c` carries the **oDepth halving** (§7.2). The rest may touch both anomalies; nothing is shown. It also names **MoltenVK** explicitly (124 vertex-output components on Apple GPUs; clip distances standing in for cull distances; `VK_KHR_portability_subset` features) — written for macOS, **not tested by us** |
| **GPU fixes, 2026-12-19/20** | `40a04b14` fetch constants of every type read, **`allow_invalid_fetch_constants` removed**; `42528e4c` exponent bias of 0 skipped (the code our 0009 back-ported is touched again); `130ba12d` impossible texture fetch constants rejected; `778e888a` stacked layers in 1/32 steps; `e9569cb9`, `b4450574`, `a42a8bc0`, `f82c5707`, `173734e0`, `dd1c28ae` float16 and fraction rounding; `4fb250cf`, `1ba3b813`, `5c7edef7`; `d38f79aa` the shader front end moved to `rexxenos` | correctness at the bit level | a migration to this would re-open 0009's and 0010's ground |
| **other** | `61a0caf3` codegen `vrlb` implemented (#806); `1cce86e4` `XUserMuteListQuery`; `98d64e9e` (#772) `SDL_PumpEvents` posted to the UI thread (input) | — | `98d64e9e` touches the SDL input pump — `BUG-006` remotely |

**Reading.** This is the stretch upstream is moving fastest on, in the three days before this study. It holds
the one change most directly tied to the owner's M3-B-R measurement, but as part of a commit of
40 files. **Adopting `development` is not proposed**; **back-porting one hunk of `aee7113c` is** put
to the owner (§13, C-3), with its limits.

---

## 5. The eleven historical patches against v0.15.0 — matrix

**ESTABLISHED by trial**: against v0.14.0, v0.15.0 and `development`, **all eleven fail
`git apply --check`**. Their files no longer exist under the paths they name (`src/graphics/…`,
`src/system/…`, `src/core/…` became `src/gpu/xenos/…`, `src/kernel/…`, `src/base/…` from v0.11.0).
"Upstream equivalent" is checked by **ancestry** (`git merge-base --is-ancestor <commit> v0.15.0`) and,
where marked, by reading v0.15.0's code.

| # | Function | Upstream equivalent in v0.15.0 | Verdict for C | Changed since the B analysis? |
|---|---|---|---|---|
| **0001** usbcam exports | the title imports USB-camera exports | `99745357` (v0.11.0) — ancestor of v0.15.0 | **integrated upstream → not needed** | no |
| **0002** module by bare file name | `fifadllzf.xex` loaded by bare name | `4dd9c9c1` (v0.12.0) — ancestor | **integrated → not needed** (for our name; HYPOTHESIS for others, as before) | v0.15.0 adds a **section-digest refusal** to that load path (`src/kernel/module_registry.cpp`, `c2cc6aef`): a module built from another executable is refused — protective, and our edition check (F-020) must then agree with it |
| **0003** `function_table_base` | the two modules' dispatch tables must not collide (F-023) | `55ef3ecc` (v0.12.0) — ancestor; key read at `src/codegen/config.cpp:160` | **integrated → not needed**; configuration key carried | no |
| **0004** precise vblank | Windows timer granularity | `ecf56926`, `71d87f88` (v0.11.0) — ancestors | **integrated → not needed** | no |
| **0005** ISO as game root | the disc image as game folder | `f24653ae` (v0.13.0) — ancestor | **integrated → not needed** | no |
| **0006** frame-rate limit + swap count | the 30 fps option paces the **guest** | **partial**: `gpu.frame_limit` paces host presents (`src/gpu/present_thread.cpp:72`); **nothing in `VdSwap`** (`src/kernel/xboxkrnl/xboxkrnl_video.cpp` has no limit, sleep or pacing) | **still needed** for a guest-side limit — **to be rewritten** | `71a2d5c3` adds per-frame counters that may replace the **swap-count half** (HYPOTHESIS) |
| **0007** dialogs without continuous repaint | overlays repaint with the game's frames | `adcfb164` (v0.11.0) has `NeedsContinuousPaint`; the five occurrences at v0.14.0 are the same five at v0.15.0 and `development` | **still needed — to be ported** (not re-read in depth: LOT-05C-A's finding that nothing calls the host-level check is **carried, not re-verified**) | `17f450d5` changes `DrawOverlays` during unload only |
| **0008** aggregate enumerator, user saves | the title asks with "any user" or a 32-bit-truncated xuid | **none.** Read at v0.15.0 `src/xam/xam_content_aggregate.cpp:73–120`: the **raw `xuid`** is passed to `ListContent`; no `0` / `-1` / truncated-xuid mapping; no "type 0 = every type". Unchanged on `development` | **still needed — to be rewritten** for the new API. **The one patch with no upstream equivalent anywhere** | no |
| **0009** SPIR-V exponent adjust word | texture fetch exponent from word 3 | `71275d3` (v0.11.0) — ancestor | **integrated → not needed** | `development` touches the same code again (`42528e4c`) |
| **0010** request the range of an out-of-sync vertex fetch | stale vertex data | `cf75b89` (v0.11.0) — ancestor; **`695e8878` restructures its loop and is now released in v0.15.0** | **integrated → not needed**; `tools/check_vertex_fetch_sync.py`'s pin-specific check would be retired on a migration (that file is **not** modified here) | yes: the restructuring was development-only for B, it is in C |
| **0011** module from the executable's folder | deterministic module location | `20157132`, `cf76aa0a`, `b0b39a81` (v0.11.0) — ancestors. `src/base/library_name.cpp` **unchanged** v0.14.0 → `development`; its header says it loads *"from the folder rexbase was loaded from, or else from the executable folder"* | **integrated for loading; our five tests exist only in 0011**; upstream's **order** differs from ours (SDK folder first) — the same reserve as for B | no |

**Summary for C**: **integrated, not needed** — 0001, 0002, 0003, 0004, 0005, 0009, 0010 (and 0011
for loading); **still needed, to rewrite** — **0006** (guest limiter), **0007** (overlay), **0008**
(saves); **incompatible as written** — all eleven (paths, API). **Identical to the B verdict**, with
two refinements: 0002's path gains the digest check, 0010's loop is restructured in the release.

---

## 6. The six A-candidate patches against v0.15.0 — matrix

They apply on the eleven-patch tree, so failing on v0.15.0 is expected; the question is what each
**does** at v0.15.0.

| # | What it does on the pin | At v0.15.0 | Verdict for C |
|---|---|---|---|
| **0101** report the first unclaimed fault once, with its context | records PC, module/offset, stack words, guest thread, `lr`, `ctr`, `r0`–`r31`, once; the handler still returns (arbitrage 4) | upstream **forwards** an unclaimed fault and **reports with PC, then stops after 64 repeats** (`1f2fabaf`, `506e6a41`, v0.11.0 — ancestors). `src/base/exception_handler_posix.cpp` is **byte-identical** v0.14.0 → v0.15.0 → `development` (`ForwardUnclaimed`, `:71`, `:446`) | **partly covered upstream** (host PC, fatal); the **guest register context, once, without stopping** is ours alone. **Still needed as a diagnostic**, rewritten, if the owner wants BUG-007's first fault observed on C without the process stopping |
| **0102** context of a refused heap release | after `BaseHeap::Release failed …`, region, state, guest thread, host chain | the line is **still bare** at v0.15.0 (`src/kernel/memory.cpp:1509`) and `development` (`:1549`) | **still needed as a diagnostic** for `BUG-008`, rewritten |
| **0103** count spliced silence in the SDL audio callback | counters and a periodic `[audio-underrun]` line | upstream **counts underruns** in the driver (`src/apu/audio_system.cpp:62`, `:160`, `:195`, `underruns` in its stats) since `f80eb587` (v0.11.0); the file is **unchanged** v0.14.0 → `development` | **largely covered upstream** — a statistic exists; ours logs it periodically and separates the first-buffer silence. **Probably unneeded** on C, or reduced to logging upstream's counter (HYPOTHESIS that the two count the same thing) |
| **0104** gamma on an 8888 → gamma transfer (`87bf97d2`) | `!=` → `==` | `87bf97d2` is an **ancestor of v0.15.0** (v0.14.0) | **integrated → not needed** |
| **0105** stop freeing title-owned APCs (`4c26323f`) | no free after delivery | `4c26323f` ancestor (v0.11.0) | **integrated → not needed** |
| **0106** remove dead processes' shared-memory names (`48846eeb`) | named `xenia_memory_<pid>_<hex>`, dead names removed | `48846eeb` ancestor (v0.11.0); `src/base/memory_posix.cpp:415` `kill(process_id, 0) == -1 && errno == ESRCH`; `kFileMappingPrefix = "xenia_memory_"` (`src/kernel/memory.cpp:62`) | **integrated → not needed** |

**Summary**: **integrated** — 0104, 0105, 0106 (the three back-ports, by construction); **largely
covered** — 0103; **still needed as diagnostics** — 0101 (in part), 0102. None is needed for
**function**; 0101 and 0102 are instruments for `BUG-007` and `BUG-008`.

---

## 7. The experimental patch 0201, and the depth lead — separately

### 7.1 0201 — the EDRAM wrap setting

| | |
|---|---|
| what it is | an init-only setting `edram_wrap_render_targets`, default `true` (= the SDK); `false` stops the last render target's range at the end of EDRAM instead of wrapping to the first one's base. After camillerobin's Android port of our edition, who reported **black** half-time, replay and training screens fixed by turning the wrap off (an observation of theirs, not ours) |
| upstream, any reference | **no such setting** at v0.14.0, v0.15.0 or `development`. The expression it changes — `(xenos::kEDRAMTileCount + edram_bases_sorted[0].first)` — is **present unchanged** at v0.15.0 and `development`, `src/gpu/xenos/pipeline/render_target/cache.cpp:531` (with its sibling at `:497`). `aee7113c`'s *"EDRAM aliasing"* does **not** touch that line |
| applies? | **no** (`git apply --check` fails everywhere: path `src/graphics/…`, and the cvar API `REXCVAR_DEFINE_BOOL` became `REX_SETTING`) |
| verdict for C | **still meaningful, to rewrite** — a small change (one call site, one pure function, one test) — **if** the owner keeps the lead |
| weight after M3-B-R | **lower, by reading** (HYPOTHESIS): M3-B-R places the haze and the blur in passes that read the **doubled depth**, not in a wrapped render target, and camillerobin's symptom was black screens, not haze. Nothing **excludes** an EDRAM-wrap effect elsewhere. 0201 stays outside every candidate, off, untried |

### 7.2 The doubled depth — what the candidates carry

From the cloud reading of part 1 §5 (**ESTABLISHED from the source; its effect on the title is the
owner's measurement, its link to the symptoms a HYPOTHESIS**):

| | Vulkan halves shader-written float24 depth? | How to test the lead on it |
|---|---|---|
| **A** (pin + 11 + 6) | **no** — the pin's SPIR-V path does not; D3D12 does | (i) the owner's proposed session with `--depth_float24_convert_in_pixel_shader` on the **current** candidate, no rebuild; (ii) a **back-port** of `aee7113c`'s hunk as a seventh A patch (0107), runtime only, `src/` outside `src/codegen/` — so the generated text stays identical (F-096's condition); **not written** — the owner's (C-3) |
| **B** (v0.14.0) | **no** | the same setting; or a patch |
| **C** (v0.15.0) | **no** — v0.15.0 has the same gap | the same setting; or a patch |
| `development` | **yes**, since `aee7113c` (2026-12-18) | — (not a candidate) |

**Consequence for the comparison**: on the lead M3-B-R makes the strongest, **C has no advantage over
A or B**. The two quickest tests — the setting (a launch the owner authorises) and a back-port on A —
both stay on the pin.

---

## 8. The domains asked for, in one table

| Domain | v0.14.0 → v0.15.0 | after v0.15.0 (unreleased) | A has it? |
|---|---|---|---|
| **audio XMA** | `7e3ecfa5`, `7098dd81` + tests | — | **no** (pin: neither) |
| **GPU** | perf stack (11 commits); `0cb389b4` write listeners | the GPU wave (§4) | only 0104 |
| **Vulkan** | descriptors, submissions, pipelines (perf) | `aee7113c` oDepth halving, formats, EDRAM aliasing, MoltenVK limits | **no** |
| **codegen** | jump tables ×4, section digest, per-variant trees | `vrlb` | **no** — and A must not have them: they change generated code (F-096) |
| **synchronisation** | `50afe3e7`, test timing | — | v0.14.0's three revisions (`d48a36c`, `8585745`, `5899c92`) are in B and C, **not in A** |
| **global lock** | unchanged: an `msr` bit | unchanged | A keeps the **mutex** (M1, reported) |
| **module loading** | module system, digests, reload, API floor | — | A keeps 0002/0003/0011 |
| **storage** | manifests, `update:` mount doc, `SaveSettings` (host) | — | A keeps 0005, 0008 |
| **macOS Apple Silicon** | `mac-arm64` kept, `mac-amd64` dropped | MoltenVK-specific paths in #791/#794 | the pin predates `8b1933da` (arm64 fault decoding, v0.13.0) and the MoltenVK packaging (v0.13.1) — **LOT-06 on the pin would need back-ports** (LOT-05C-A §4) |

---

## 9. The C-candidate built and tested in the cloud

### 9.1 What was added

| | |
|---|---|
| flake input | **`rexglue-src-v0150`**, `git+https://github.com/rexglue/rexglue-sdk?rev=0a5135fadf3befbf7782a7417cef68c730c5b443&submodules=1&shallow=1`. `flake.lock` gains **that node only** (`narHash sha256-D7LGcCojeenYJQj82weFY6wiMZ850uXaViRQf7ZXcEg=`); the `nixpkgs`, `rexglue-src` and `rexglue-src-v0140` nodes are untouched |
| derivation | **`nix/rexglue-sdk-candidate-c.nix`**, a file of its own, derived from the B-candidate's by substituting the release (version check `0.15.0`, name `0.15.0-candidate-c`, record line). **No patch.** The B-candidate's file is **not** modified, nor `nix/rexglue-sdk.nix` |
| figures | **`nix/rexglue-sdk-candidate-c-figures.nix`**, measured on this release (§9.2) |
| attribute | `packages.x86_64-linux.rexglue-sdk-candidate-c`; not the default |
| recognition | `tools/check_sdk_variant.py --expect candidate-c` (one new record line, `CANDIDATE_C_RECORD`), with tests that it is recognised as itself, refused as any other variant, and that a record naming another commit, a record followed by a patch, or the name alone is refused |
| evaluation | `nix/candidate-sdk.json` lists it; `tools/check_candidate_a.py evaluate` checks it evaluates to a build of its own |
| CI | a `candidate-c` job, the same two steps as `candidate-b` |

### 9.2 Measured

| Run | Where, as whom | Tests | Passed | Failed | Skipped | Verdict |
|---|---|---|---|---|---|---|
| 1 | **Nix sandbox**, unprivileged build user, with the **B-candidate's figures** standing in (4 522 / 4 509 / 13) | **4 904** | **4 890** | **0** | **14** | ctest exit 0; **refused by the derivation's own check** — *"REFUSED: 6 anomaly(ies)"*: the totals, the passes and the skip count differ from the expectation. The check works on this release; the run gave the figures |
| 2 | Nix sandbox, with the figures of run 1 written into `nix/rexglue-sdk-candidate-c-figures.nix` — the committed tree | **4 904** | **4 890** | **0** | **14** | **accepted**: ctest exit 0; *"OK: 4904 tests, 4890 passed, 0 failed as expected, 14 skipped, 1 name(s) shared as declared; the log and the JUnit report hold the same tests with the same verdicts"*; *"OK: 4904 verdicts; … the 14 skipped test(s) are the ones named; 3121 'unit.*', 1756 'ppc.*', 14 'init audit *', …"*. `tools/check_sdk_variant.py --expect candidate-c` accepts `/nix/store/9nniddc2pdjaq3dl0xfva5rhxgwmnhzq-rexglue-sdk-0.15.0-candidate-c`. **CI is the second measurement** (below) |

**In CI, on `a55400b`** (runs nº 87, `push`, and nº 88, `pull_request`): the `candidate-c` job
passed in both, with the same two OK lines and **the same store path**,
`/nix/store/9nniddc2pdjaq3dl0xfva5rhxgwmnhzq-rexglue-sdk-0.15.0-candidate-c`, recognised by
`check_sdk_variant.py`. Every other job of run nº 87 passed at its first attempt. In run nº 88,
`candidate-a (candidate-a-diag)` failed once with F-042's race alone (*OpenExisting write-only
handle writes at the requested offset*, the five expected failures present); by arbitrage 13 it
was re-run **once**, after its log was read, and passed; the occurrence is recorded in F-042.

**Read from run 1's log** (ESTABLISHED): every test belongs to one of the B-candidate's eight
families — `unit.` **3 121** (v0.14.0: 2 740), `ppc.` **1 756** (unchanged), `init audit ` **14**
(13), and the five small families unchanged — so the 382 new tests are 381 unit tests and one audit
test; **one name is still shared by two different tests** (`unit.a text prompt returns the accepted
text`), and no other; **no failure** (F-009's five stay fixed); the **14 skips** are the
B-candidate's 13, by name, **plus** *"A run limit stops the app with exit code 0"*, which skips
itself in a Release build (`SKIP("the run limit handler is compiled out of Release")`,
`tests/unit/app/app_test.cpp:306–313` at v0.15.0). The build needed **no** change to the B-candidate's
recipe: the same PowerPC binutils treatment (F-008), the same relative install folders, the same
`rexglue_tests` target, the PPC tests on.

### 9.3 What did not move — ESTABLISHED, run here

Run again on the committed tree, after run 2 (an earlier evaluation, before the figures were
written, gave the C-candidate the path of run 1's refused derivation, `0ilj9dqm…`):

```
tools/check_sdk_variant.py --evaluate
  ok    rexglue-sdk-nine  evaluates to the recorded nine-patch path /nix/store/9ylvyfp6…-rexglue-sdk-0.10.1-nine
  ok    rexglue-sdk-ten   evaluates to the recorded ten-patch path  /nix/store/l8k5skhg…-rexglue-sdk-0.10.1
  ok    rexglue-sdk       evaluates to /nix/store/wdj0wmbh…-rexglue-sdk-0.10.1-eleven, which is neither reference
tools/check_candidate_a.py evaluate
  ok    rexglue-sdk                    still /nix/store/wdj0wmbh…-rexglue-sdk-0.10.1-eleven
  ok    rexglue-sdk-candidate-a        /nix/store/8bsjj9ir…-rexglue-sdk-0.10.1-candidate-a, its own
  ok    rexglue-sdk-candidate-a-diag   /nix/store/1qd1na95…-rexglue-sdk-0.10.1-candidate-a-diag, its own
  ok    rexglue-sdk-candidate-b        /nix/store/sbya74qx…-rexglue-sdk-0.14.0-candidate-b, its own
  ok    rexglue-sdk-candidate-c        /nix/store/9nniddc2…-rexglue-sdk-0.15.0-candidate-c, its own
  ok    rexglue-sdk-experimental-edram /nix/store/09898jiv…-rexglue-sdk-0.10.1-experimental-edram, its own
```

The B-candidate's path is the one `docs/LOT-05C-B_IMPLEMENTATION.md` §6.2 recorded
(`sbya74qxhll6dsvgj1x9gd5iz46dy4lp`): adding an input did not move it.

### 9.4 What "synthetic tests" could and could not cover

| | |
|---|---|
| **covered** | the release's whole suite in the sandbox, **PPC instruction tests included** (the generator recompiles the suite's PowerPC test binaries and the results are checked instruction by instruction) — so v0.15.0's **code generator** is exercised on synthetic code, including its jump-table and variant changes, without any game |
| **not covered** | a **consumer** of the installed v0.15.0 SDK (the analogue of `nix/sdk-consumer-check`): that check is written against the pin's API (`rex::runtime`, `rex::platform::NamedLibraryPath`, the pin's `rexglue_configure_module_target`), and porting it is part of the port's own re-targeting (§11), not done here. The port itself, which needs generated code. **Anything at run time on a GPU** |

---

## 10. A, B and C compared

| Criterion | **A** — pin + 11 + 6 | **B** — v0.14.0 | **C** — v0.15.0 |
|---|---|---|---|
| state | built, tested, in CI; regeneration **authorised** (F-096); M4/M5 prepared | built, tested (4 522 / 4 509 / 0 / 13), in CI; port **not** re-targeted; regeneration **not** authorised | built, tested in the sandbox (4 904 / 4 890 / 0 / 14, §9.2 run 2); a CI job added by this lot; port **not** re-targeted; regeneration **not** authorised |
| generated code | **identical** to the current candidate (A's rule) | regenerated, different generator | regenerated, different generator **again** (jump tables, digests, variants) |
| comparability with LOT-05B and the 2026-12-14 sessions | **kept** | lost | lost |
| global lock | **mutex** (M1, as the owner reported it) | `msr` bit | `msr` bit |
| `BUG-001` audio | diagnostic 0103 only | v0.11–v0.13 XMA fixes | **+ `7e3ecfa5`, `7098dd81`** |
| `BUG-002`/`003` depth lead (M3-B-R) | **gap** — testable now by a setting or a back-port | gap | **gap** |
| `BUG-003` gamma | 0104 (= `87bf97d2`) | `87bf97d2` | `87bf97d2` |
| `BUG-006` keyboard | F-077's configuration | — | **+ `8409ef10`** |
| `BUG-007` | 0101 instruments the first fault without stopping | upstream stops after 64 repeats; `d48a36c`/`8585745`/`5899c92` | the same **+ jump-table fixes** |
| `BUG-008` | 0102 instruments; 0105 back-ported | `4c26323f`, `971e765a` | the same + `0cb389b4` (not shown to bear) |
| `BUG-005` saves | 0008 | 0008 needed, to rewrite | 0008 needed, to rewrite |
| macOS (LOT-06) | needs back-ports | arm64 fault decoding, MoltenVK packaging | the same; Intel dropped |
| patches to carry | 17 | 0006, 0007, 0008 to rewrite; 0101/0102 if wanted | **the same as B** |
| upstream supports it | no (two months behind) | superseded by v0.15.0 | the current release |

**Argument.**

* **C dominates B.** It contains every commit of B (ancestry), costs the same patch rewrites, and
  adds three groups that touch our anomalies (XMA, jump tables, keystrokes). Its extra costs — the
  digest check, variants, `rex::Module` — fall on the **same** re-targeting step B would need anyway.
  Nothing found here makes B preferable to C, **except** that B is a week older and the owner's
  authorisations name it.
* **A stays the working candidate.** It is the only one whose generated code is identical to what
  every measurement so far was taken on, and the only one for which regeneration is authorised. The
  depth lead — the most precise result of 2026-12-14 — is **as testable on A** as on C (§7.2), and
  more cheaply.
* **C is the better reference for the eventual migration**, and **not yet** a replacement: v0.15.0 is
  eight days old, and the GPU wave after it shows upstream's renderer about to change again.

---

## 11. Migration costs and risks — to C

| Step | Cost | Risk |
|---|---|---|
| re-target `pc/src` and `pc/CMakeLists.txt`: `REX_DEFINE_APP` → `REX_TITLE_APP`, `REXCVAR_*` → `REX_SETTING`, `REXLOG_*`, `REX_HOOK_RAW` (present at v0.15.0, redefined), module declarations (`rex::Module`, `REX_SERVES`/`REX_NEEDS`) | **medium** — `pc/src` uses `REX_DEFINE_APP` once, `REXCVAR_*` six times, `REXLOG_*` eleven; `pc/fixes` uses `REX_HOOK_RAW` twice, `REX_KERNEL_MEMORY` three times | compile-only in the cloud is impossible without generated code |
| the manifest: `sdk_version = "0.10.0"` → 0.15; per-variant trees; `function_table_base` kept | low | the digest written by the generator must match our edition's `default.xex` and `fifadllzf.xex` (F-020); a mismatch is **refused at start** (`c2cc6aef`) — protective |
| **regeneration** of both modules with v0.15.0's generator | **needs the owner's authorisation** (not given for B or C) | **every figure of LOT-05B and of 2026-12-14 restarts**; jump-table changes alter control flow where tables were misread before — a fix or a change in behaviour |
| rewrite 0006 (guest limiter), 0007 (overlay), 0008 (saves); 0011's tests re-expressed; 0101/0102 if wanted | **medium** | 0008's symptom returns if forgotten |
| the global lock becomes an `msr` bit | none to write | **H3/H6 regression risk**: the process-wide serialisation M1 found in our builds (reported) disappears (§3) |
| CI: `tools/check_vertex_fetch_sync.py` and the pin's figures retired, new figures | low | must be done **without** editing the protected tools in place (they stay for the pin) |
| Windows | upstream builds `win-amd64`; our `build.ps1` path untouched | not built here |
| macOS | upstream releases `mac-arm64` | MoltenVK paths are on `development`, not v0.15.0 |

**Order of magnitude** (HYPOTHESIS, no line count of a port that does not exist): the B-candidate's
step C6 of LOT-05C-A §11, plus the module-system changes — **days of work, then a full campaign**.

---

## 12. Branch and pull request — why this base

| Option | Effect on existing PRs | Chosen? |
|---|---|---|
| base on `lot-00-feasibility` | the diff would repeat LOT-05C-A and -B, and could not build the A-candidate or the B-candidate (they are not there) | no |
| base on `lot-05c-a-sdk-study` (PR nº 3) | lacks LOT-05C-B, whose flake, tools and figures this lot extends | no |
| **base on `claude/project-thread-l19fgq` @ `8fbd2f1` (PR nº 4's head), new branch, new draft PR targeting it** | **PR nº 3 and PR nº 4 are not touched**: their branches receive no commit; the new PR's diff is LOT-05C-C alone | **yes** |
| commit to PR nº 4's branch | modifies PR nº 4 — **forbidden** by the mandate | no |

If PR nº 4 later changes, this branch is merged forward from it (never rebased or force-pushed).

---

## 13. Arbitrages for the owner — grouped

Part 1's questions (Q-1 to Q-5, D-1 to D-3) are in `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` §6
and repeated in the report to the owner.

| | Question | Options | Recommendation |
|---|---|---|---|
| **C-1** | Which upstream release is the **reference for a future migration**? | (a) **v0.15.0 (C)** replaces v0.14.0 (B); B's attribute is kept for comparison, or retired; (b) keep B; (c) wait for the next release | **(a)** — §10 |
| **C-2** | Keep A as the **working candidate** for M4/M5? | (a) **yes**; (b) switch the work to C now (needs a regeneration authorisation) | **(a)** |
| **C-3** | The depth lead: how to test it first? | (a) the **setting** `--depth_float24_convert_in_pixel_shader` on the current candidate (M3-B-R's D-2), no rebuild; (b) a **back-port** of `aee7113c`'s oDepth halving as A patch 0107, runtime-only, built and tested in the cloud, then a session; (c) both, (a) first | **(c)** — (a) needs no code; (b) is the fix upstream chose, on the build every measurement shares |
| **C-4** | 0201: keep the experimental build? | (a) keep, untried; (b) retire it | **(a)**, lower priority (§7.1) |
| **C-5** | 0103 on a future C: keep our counter or use upstream's? | decide at migration | defer |

**The owner's decisions, 2026-12-21 evening (F-102).** **C-1 (a)**: v0.15.0 becomes the reference
for migration; **B is kept as the comparative reference**. **C-2 (a)**: A is kept for M4 and M5.
**C-3 (c)**: the setting, then the back-port 0107 — M3-C and M3-C2 were run with favourable results
(reported), and M3-D follows LOT-05C-D's arbitrages. **C-4 (a)**: 0201 kept, off, low priority.
**C-5 deferred** to the migration, taking account of the M8 diagnostic's results. **Clarified by the owner, 2026-12-21:** "M8" is the complementary audio diagnostic mandate for `BUG-001`, prepared locally on 2026-12-21, independent of LOT-05C's M1–M7 and of LOT-06's M8 milestone; it is **renamed AUDIO-01** (M8-A → AUDIO-01-A). Its aims: find the origin of the persistent crackle; record only the game's audio stream; measure underruns and overruns; examine the audio queues and execution delays; study the six-channel to stereo downmix; examine the XMA-decoding hypotheses; later, assess upstream fixes #737 and #738. State: protocol and instrumentation prepared locally, **diagnostic session not yet run** (REPORTED). C-5 stays deferred to the migration, AUDIO-01's results deciding between the local counter 0103 and upstream's. LOT-06's nomenclature is unchanged. Q-1 to Q-5 are
answered in `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` §7.

**Earlier the same evening.** The owner's LOT-05C-D message settles part of C-3 outside this
lot: option (a) was run locally (M3-C, M3-C2 — reported, on a local candidate whose identity with
the A-candidate is not established), and the back-port 0107 is taken up by LOT-05C-D under its own
arbitrages. C-1 to C-5 and Q-1 to Q-5 were still open at that point. M3-B-G is abandoned
for the scenes studied; M2-F is postponed; 0104 stays in the A-candidate.

---

## 14. Limits

* **Not verifiable here**: anything at run time — the game, a GPU, Vulkan or MoltenVK behaviour;
  the port against v0.15.0 (needs generated code); Windows and macOS builds.
* 0007's upstream status is **carried** from LOT-05C-A, counted but not re-read in depth.
* The links between upstream commits and our anomalies are **hypotheses** throughout.
* `development` was read at `173734e0`, 2026-12-20; it will have moved.
* The owner's 2026-12-14 results are **reported, not verified**.

---

## 15. The independent review

An independent reviewer — a separate agent with no part in the writing, given the commit and the
upstream sources, read-only — reviewed the first commit of this lot (`936fb6e`). **Verdict:
favourable with reserves.** It verified, against the upstream worktrees, the ancestry of every
commit cited, the commit counts (71 + the release merge; 34 after `77a1becb`; 18 in the nightly),
the GPU and codegen line counts, every file and line of the oDepth reading, the 0008, 0201, 0101,
0102, 0103 and 0106 reads, that no patch applies, the test figures against the log, the argument
formats of the protected checkers, that the protected files and the B-candidate's derivation are
byte-unchanged, and that no private path, name or file name appears. Its reserves, all treated in the
next commit:

| | Reserve | Treated |
|---|---|---|
| **R-47** | §9.2 run 2 and §15 were placeholders | filled: run 2's two OK lines and store path; this section |
| **R-48** | "builds and passes" and "in CI" were written when only run 1, **refused**, had finished | §1, §10, F-099 and the roadmap now cite **run 2** (accepted, on the committed tree) and say a CI job is **added**, its first run being the second measurement |
| **R-49** | §9.3 gave the C-candidate run 1's store path (`0ilj9dqm…`), not the committed tree's | evaluation run again on the final tree: `9nniddc2…`; the earlier path is named as such |
| **R-50** | the synchronisation row said `threading_posix.cpp` and `xthread.cpp` were unchanged | `threading_posix.cpp` is changed by `50afe3e7` only (+3/−1); `xthread.cpp` exists in neither release and is dropped; `kernel_thread.cpp` unchanged |
| **R-51** | *"mutex récursif confirmé"* was written as M1's outcome (a), and as a finding in this study | part 1 now says **consistent with** (a), the trees not being stated; here and in `BUG-007_DIAGNOSIS.md` the mutex is marked **reported** |
| **R-52** | the read-back half of the doubling mechanism had no code reference | classed a **HYPOTHESIS** in part 1 §5, in §1 and in F-098 ("would be a mechanism") |
| **R-53** | the SKIP line is `app_test.cpp:313`, not `:306` | `:306–313` |
| **R-54** | `cache.cpp` +77/−12 is `e7f7b1da` (+72/−12) **and** `71a2d5c3` (+5) | both named |
| **R-55** | the annex files `7e3ecfa5` as `audio` though its key defines audio as `src/apu` | the key now states the path-prefix rule that files XMA kernel commits as `audio` |
| **R-56** | the GPU wave spans three calendar days of commit dates | "over three days of commit dates" |

The review of this lot's **final** state is the owner's to have redone, as for every lot.

### 15.1 Final counter-review, 2026-12-21 evening (the owner's instruction after F-102)

An independent counter-review of `8fbd2f1..00cb090`, read-only. **Verdict: favourable with reserves,
no blocking finding.** Checked and held: no protected file changed (`nix/rexglue-sdk.nix`,
`nix/rexglue-sdk-candidate-b.nix`, `tools/check_ctest.py`, `tools/check_test_verdicts.py`,
`tools/check_vertex_fetch_sync.py`); `tools/test_check_sdk_variant.py` OK; no private path, user or
host name in added lines; the upstream spot-checks (`50afe3e7` +3/−1, `app_test.cpp:306–313`,
`pch_h.inja` still the msr bit in v0.15.0, `aee7113c` dated 2026-12-18); the expected 1 684 passed
tests of the fifth F-042 occurrence; the owner's words C-1 to C-5, Q-3, Q-4 and the restrictions
quoted faithfully. No anomaly closed, no merge, no migration recorded.

| | Reserve | Treated |
|---|---|---|
| **R-81** | "remain open" left in the present tense beside F-102 | past tense, pointing to F-102 (`DECISIONS.md` addendum; part 1 §6) |
| **R-82** | "eight occurrences in five sessions" for `BUG-008` was a derived sum mixing scopes the owner asked to keep apart | the sum is removed; **3 new on 2026-12-14** (M2-R, M2-G) and **5 historical** (22 sessions up to 2026-12-12) kept as separate lines, each with its scope (`ANOMALIES.md`; part 1 §7.1) |
| **R-83** | 629/734 and "5 outside" written as *belonging* to the old tree; the owner only said their provenance is to be corrected | reworded: provenance to be corrected (the owner); the old tree is a reading here, not stated (`BUG-007_DIAGNOSIS.md`; part 1 §7.2) |
| **R-84** | the hypothesis rows H3, H5, H6 and the R-30 row still presented the old tree as ours | a provenance pointer to F-102/Q-2 added in each row, the original text left visible; H5's analysed scope now old **and** current tree; H3's and H6's ranks from Q-4 noted |
| **R-85** | `BUG-003a`/`BUG-003b` missing from the register's summary table and the roadmap | rows added under `BUG-003`; roadmap's state line updated |
| **R-86** | the F-042 study's scope elided by "[…]" | quoted in full in F-102; pointers to F-102 in the F-042 row and in arbitrage 13's row |
| **R-87** | "M8" undefined in LOT-05C, confusable with LOT-06's M8 | recorded first as **MISSING, to be asked**; **then answered by the owner (2026-12-21)**: AUDIO-01, `BUG-001`'s audio diagnostic, prepared locally, not yet run; F-102's C-5 row and §13 updated |
| **R-88** | part 1 said M3-C/M3-C2 were recorded only in LOT-05C-D, while §7.5 records them; M3-C2 lacked the candidate-identity reserve; the `BUG-002` row lacked the figures | §6 row reworded; M3-C2 row carries the reserve; the `BUG-002` row carries the M3-C figures and the reserve |
| R-89 (remark) | decisions not carried to F-099's row and part 1 §2.4 | F-099's row: "decided by F-102"; §2.4 points to the postponement |
| R-90 (remark) | F-100 and F-101 skipped silently | a note under F-102: they are LOT-05C-D's |
| R-91 (remark) | the F-042 row cited F-099 for the fifth occurrence | it cites the occurrence table at the end of F-042 |
| R-92 (remark) | part 1's "D-1 to D-3" collided with LOT-05C-D's D-1 to D-4 | renamed "part-1 D-1 to D-3" with the distinction stated |
| R-93 (remark) | confirm `candidate-20261208-1715` is a label, not a private folder name | it is the owner's own label for the local candidate, quoted from the owner's message; kept |

Numbered R-81 to R-93: R-57 to R-80 are LOT-05C-D's (its two reviews,
`docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md` §15). The commit that treated these reserves (6f5b0ab)
names them by their earlier numbers R-57 to R-69. No merge is implied by this review.
