> **Annex E of the LOT-05C-A dossier** (`docs/LOT-05C-A_SDK_STUDY.md`). A working annex prepared by a read-only research pass over public sources on 2026-12-13; the items the dossier relies on were re-read by its author (dossier §2). Local paths of the study environment are elided as `scratchpad/…`. **No statement here closes or attributes any anomaly.**

# Other public ports of FIFA World Cup 2010 (and close relatives) — comparison

Study date: 2026-12-13. Read-only, passive consultation of public sources. Nothing was run, built,
opened as an issue, commented, starred or forked. All clones are in
`<scratch>/ext/<name>`.
Builds on `docs/THIRD_PORT_STUDY.md` and `docs/UPSTREAM.md` (2026-12-06/07), which are not repeated.

Labels: **ESTABLISHED** = read in source, diff, git metadata or a public issue text (quoted source given).
**HYPOTHESIS** = inference, not verified. No item below is claimed to fix any BUG; at most it
"bears on mechanism X, which is a lead for BUG-00N".

**Every address, hook target, override, setting value and hash below is edition-specific and must
never be transposed automatically.** Where an address belongs to *our* edition, that is said
explicitly; it still has to be re-checked against our image before any use.

---

## 0. Summary table

| Project | Head read (date) | Licence | SDK | Edition | Renderer | Relevance |
|---|---|---|---|---|---|---|
| CalinGraphics/fifa-world-cup-2010-recompiled (upstream) | `498d18ae09175d4991b24b633a9a5f2e0e1cc73e` (2026-10-26) | BSD-3 | `bd833a2` + 8 patches | 0.0.0.2 PAL (D0DF5465…/462676F9…) | D3D12 | **No new commit since our fork point** |
| RamiChaaben8/Fifa_World_Cup_2010_PC_Port | `7ca2bea8675ccc4dda4b911938a0110a32a5ac27` (2026-11-04, tag v0.8) | MIT | `c94f5eb` (Release v0.10.0) + local patches | 0.0.0.2 PAL; USA/Asia in progress | D3D12 | **No new commit**; 29 issues, 2 PRs since — audio and HUD reports |
| **camillerobin/wc10-recomp-android** | `4d1eab6b7545ae16045708e22b8f013a684f911e` (2026-12-03) | BSD-3 text identical to the SDK's LICENSE (see §3) | **v0.11.0** vendored + Android/game changes | **= OURS** (DCE08CE3…/788474D3…) | **Vulkan** | **Highest**: same edition, Vulkan, start-up race hook (BUG-007 shape), EDRAM wrap setting, audio pacer |
| **eliasantoniorodrigues1/Fifa_World_Cup_2010_PC_Port** (fork of Rami, "earlog") | `b1c605225a625bc9c6cb7e816581589925d6b2cd` (2026-12-01) | MIT | `c94f5eb` + Rami patch + `rexglue-linux.patch` | 0.0.0.2 PAL (inherits Rami) | **Vulkan on Linux** | High: Linux/Vulkan graphics settings (`fsi`, occlusion), /dev/shm leak, audio crackle note |
| HossEz/fifa-world-cup-2014-recompiled | `d495768d524e7e54de1d42abd7a88de19b03441c` (2026-11-25) | BSD-3 | **`bd833a2`** (our pin) + 46 patches | 2014 WC (other game) | D3D12 | Medium: same pin, same EA engine family; FMA/audio patch, resolve fixes, boot-race hooks |
| Chrs2324/FIFA10Recomp | `e90adb06b0713a864493c4f223bea86e84b3fde2` (2026-11-29) | **none published** | v0.10.1 (`546a082a`) + one patch | FIFA 10 (other game) | own D3D12 "ReGPU" + classic | Low; read only |
| Simon3Sarkis/fifa-street-3-rexglue-sdk (commit by mchughalex) | commit `0607275fba48eee848e30259735e159c2bb4dd0a` (2026-07-11) only | not checked (fork) | older SDK layout `src/audio/sdl` | FIFA Street 3 | — | Medium for BUG-001 mechanism (silence splices under large PipeWire quanta) |
| camigraham440-netizen/2010-FIFA-WORLD-CUP-Andriod- | `334d1e8f5439563c271465736bc7a4cf0395392a` (2026-11-09) | none | names `c94f5eb` | — | — | None: scaffold ("No APK has been built", `STATUS.txt`) |
| madkils/FIFA-World-Cup-2010-PC-Port | `e83e06a` (2026-10-22) | none | — | — | — | None: 1-byte README |
| heslermoradel-design/Fifa_World_Cup_2010_PS4 | empty repository | — | — | — | — | None |
| heslermoradel-design/-FIFA-World-Cup-2010-y-m-s-… | `52e0b34` (2026-11-16) | none | — | — | — | None: README only |
| Forks of Rami: pontapaul (=`7ca2bea`), miguel-gl (`04afd60`, v0.7), akhtaramir03-spec (`88c6ef7`, v0.6-era), raufnkeler (`b7e5673`, adds a user `worldcup2010.toml` only) | — | MIT | — | — | — | None beyond Rami |
| RyuuzakiL5/fifa-world-cup-2010-recompiled (fork of Calin) | `498d18a` | BSD-3 | — | — | — | None: identical to upstream |

Discovery sources (ESTABLISHED): GitHub search API (`gh api -X GET search/repositories`, queries
"fifa 2010 recomp", "fifa world cup 2010", "wc10 recomp", "fifa-world-cup-2010-recompiled in:name
fork:true", "Fifa_World_Cup_2010 in:name fork:true", "rexglue", "xbox 360 recomp", ~25 in all) and
code search (`search/code q=fifadllzf`, which also found FIFA 10 and FIFA Street projects using a
module named `fifadllzf`).

---

## 1. CalinGraphics (upstream) — what is new since 498d18a

**ESTABLISHED: nothing.** Fresh clone 2026-12-13: `origin/main` = `498d18ae09175d4991b24b633a9a5f2e0e1cc73e`
(2026-10-26, "Launcher: updates from GitHub Releases in one click"), one branch, no tags. The GitHub
search API reports `pushed_at = 2026-10-26T10:31:09Z`. Issue search (`repo:… is:issue`) and PR
search both return **total 0** (issues may be disabled; not verifiable — see §9).

The only fork found (RyuuzakiL5) is byte-identical at `498d18a`. Upstream's hash gate
(`launcher/GameSource.cs:20-21`) still expects `D0DF5465…337D` / `462676F9…905D` (0.0.0.2).

"confetti" / "haze" / "blur" hits in upstream are launcher decoration only
(`launcher/MainWindow.Stadium.cs:12,34,153,220`) — **not** related to BUG-002/BUG-003.

## 2. RamiChaaben8 — what is new since 7ca2bea8

**ESTABLISHED: no new commit.** `origin/main` = tag `v0.8` = `7ca2bea8…` (2026-11-04); search API
`pushed_at = 2026-11-04T11:28:27Z`. Activity since then is issues/PRs only (read via the search
API `search/issues`, bodies from the API; comments of #20/#24/#27 via WebFetch summaries):

| # | Date | Content (ESTABLISHED, issue text) | Bears on |
|---|---|---|---|
| [#24](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/24) | 2026-11-08 | Installer log: ISO `2010 FIFA World Cup South Africa (Europe) (Fr,De,It).iso` → `default.xex` `dce08ce3…6de287`, `fifadllzf.xex` `788474d3…736485` → "Unsupported game version (module hash mismatch)". One "Same here" (2026-11-25). No maintainer reply. | **Edition identity of our copy** (§2.1) |
| [#27](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/27) | 2026-11-16 | Installer log: ISO `(Europe) (En,Es,Nl)` → `d0df5465…` / `462676f9…` "Module hashes verified: supported PAL release"; then a build failure (Clang 20 vs MSVC STL). | Reference edition identity |
| [#22](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/22) | 2026-11-07 | **Linux/Vulkan build of v0.8** (ReXGlue `c94f5eb` + `rexglue-v0.3-local.patch`, clang 20, PAL): in matches, commentary and stadium announcer play **lower in pitch, slower, "with some crackle"**; menu/in-game music normal. Reporter dumped all XMA PCM: **speech does not go through XMA** (EA `.ast` streams in `data6.big` decoded by the game). No host underruns (queue 60/64 with `audio_maxqframes = 64`); nice -15, 50 Hz, timebase ruled out. perf: `RwAudioCore Dac` thread in `sub_82F975A8` (16 %), `sub_82F93BF0` (12 %, `fnmsubs`/`fmadds`), `sub_82F8E168`, `sub_82F94A50`. Host `Audio Worker` ~60 % spinning in `WaitMultiple`/`pthread_mutex_trylock`. 0 comments. | **BUG-001** (§7) — addresses are **0.0.0.2-specific** |
| [#23](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/23) | 2026-11-08 | "audio stuttering / freezing" on i7-3770 (no AVX2); says the same happened in the 2014 port and was fixed there. | BUG-001; points to HossEz patch 0035 (§5) |
| [#28](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/28) | 2026-11-20 | HUD/scoreboard disappears after the first match; crash possible on next match load; shader cache files implicated by the reporter (unverified). | Same symptom as Rami's stale-vertex-buffer lead (F-015); not one of our BUGs |
| [#19](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/19) | 2026-11-04 | "black screens at the entrance of the cinematics when going out to the match" (Spanish). | Compare camillerobin's "half-time, replays, training ground black" (§3.3) — HYPOTHESIS same family |
| [#20](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/20), [#7](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/issues/7), #6, #15, #18, #30 | 10-28..11-24 | USA/Asia ISO crashes at `INVALID INDIRECT CALL target=82964568`. Comment by Miguel0827 (2026-11-10): `default.xex` identical across regions, `fifadllzf.xex` laid out differently; of 292 PAL override entries, 4 land in gaps, 254 inside USA functions, 34 partially; Round-32 hook `0x8323FB38` is a different function in USA; also a null read at guest `0xCC`. `true_vsync = true` took menus from ~14 to ~59.5 fps. | Confirms per-edition addresses (THIRD_PORT_STUDY §2.2/§6) |
| [PR #26](https://github.com/RamiChaaben8/Fifa_World_Cup_2010_PC_Port/pull/26) | 2026-11-10, **closed, not in main** | USA/Asia `fifadllzf.xex` SHA-256 `701b4737…`; 326-entry USA override list; tools `Dump-GuestImage.ps1`, `Find-MissingFunctions.ps1`. | A third edition exists; method again runtime-dump based |

### 2.1 Correction to THIRD_PORT_STUDY §6 (ESTABLISHED, from public logs)

The repository source has no hash gate (unchanged), **but the released v0.8 installer does verify
module hashes**: logs in #24 and #27 print "Verifying extracted game modules… Module hashes verified:
supported PAL release" and reject our hashes with "Unsupported game version (module hash mismatch).
This installer accepts an unmodified PAL copy or the USA/Asia (En,Fr,Es) copy". The check lives in
release binaries not present in the repo (`git grep d0df5465` over all history finds it only in
`NOTES.md:177`). So the README's "any region" is still inaccurate, but users of the release are
protected.

### 2.2 Edition identity (ESTABLISHED from two independent public sources; disc names are from ISO file names)

| Disc (Redump-style ISO name as given by users) | `default.xex` SHA-256 | `fifadllzf.xex` SHA-256 | Source |
|---|---|---|---|
| (Europe) (En,Es,Nl) = reference 0.0.0.2, Media ID 24473D52 | `d0df5465…971337d` | `462676f9…a34905d` | Rami #27 log; Calin `GameSource.cs` |
| **(Europe) (Fr,De,It) = ours**, 0.0.0.3, Media ID 6CCD3565 | **`dce08ce3…aa6de287`** | **`788474d3…74736485`** | Rami #24 log; camillerobin `GameBuild.java:52-53` + README |
| (USA, Asia) (En,Fr,Es) | not stated | `701b4737…` (truncated in source) | Rami PR #26 |

Our hashes match ours character for character (THIRD_PORT_STUDY §1: `DCE08CE3…E287`, `788474D3…6485`).
**Refinement** of THIRD_PORT_STUDY §1 ("a later build of the same PAL release"): the two are
**different European language SKUs** (En,Es,Nl vs Fr,De,It) whose executables differ by version
0.0.0.2 vs 0.0.0.3. HYPOTHESIS: the SKU names rely on users' file names following Redump naming;
the hashes themselves are established.

## 3. camillerobin/wc10-recomp-android — **same edition as ours, on Vulkan**

Read at `4d1eab6b7545ae16045708e22b8f013a684f911e` (2026-12-03, 2 commits: `1d3dfc6` "WC10 for
Android 0.4", 1285 files; `4d1eab6` README "works only with the Europe disc").

- **Edition — ESTABLISHED = ours.** `android/java/com/wc10/community/GameBuild.java:50-53` accepts only
  `default.xex dce08ce3…6de287` and `fifadllzf.xex 788474d3…736485`; README: "Europe disc only …
  `2010 FIFA World Cup South Africa (Europe) (Fr,De,It)`". **This is the only public project found
  that runs our 0.0.0.3 image.** Its addresses therefore refer to our image (still to be re-checked
  before any use).
- **Licence — ESTABLISHED:** `LICENSE` is byte-identical to the ReXGlue SDK v0.11.0 `LICENSE`
  (BSD-3, "Copyright (c) 2026, Tom Clay … derived from the Xenia project"). No separate licence
  statement covers `wc10/` and `android/`. HYPOTHESIS: the author intends BSD-3; treat as
  **read-only / method-only until clarified** (we do not contact anyone).
- **SDK — ESTABLISHED:** vendored `rexglue-sdk/` = **v0.11.0** (`a3e1d82678ca…`, 2026-11-14)
  ("ReXGlue SDK v0.11.0 with the Android port", README; manifest header "Generated by ReXGlue v0.11.0
  on 2026-11-26"; `find_package(rexglue 0.11.0)`). Third-party commits pinned in
  `scripts/fetch_deps.sh`. Measured: `diff -r` against `git archive v0.11.0` (excluding thirdparty,
  tests, tools, scripts): 74 entries differ/added; full diff (1662 lines) saved at
  `<scratch>`.
- **Renderer:** Vulkan (`--gpu.driver=vulkan`, `GameActivity.java:574`), Adreno/Turnip.
- **Manifest (edition-specific, our image):** `wc10/wc10_manifest.toml`: one function seed
  `0x83357C98 = {}` ("Shared tail: sub_83357D00 branches into the end of sub_83357B98").
  `REX_FUNC_TABLE_BASE=0x86100000u` (`wc10/CMakeLists.txt`) — **same value as our
  `pc/config/default.toml:6`** (convergent).

### 3.1 Start-up race hook in default.xex — **closest public match to BUG-007's signature**

`wc10/src/wc10_hooks.cpp` (ESTABLISHED, quoted):

> "A worker thread started early calls this with an object whose fields +76 and +80 the main thread
> fills a moment later. On the console the main thread always gets there first; on the phone the
> worker sometimes wins the race and **reads guest address 4**. Wait for both fields (at most two
> seconds), as the console's scheduling would."

`REX_HOOK_RAW(sub_82050908)`: if `r3 != 0`, poll `*(r3+76)` and `*(r3+80)` (big-endian u32) every
1 ms, up to 2000 iterations, then call the original.

Relation to BUG-007 — **HYPOTHESIS only**: BUG-007 is "read of guest 0x00000004", from start-up,
intermittent (2/20 sessions), on one guest thread, first-violation cause unknown; H1 in
`docs/BUG-007_DIAGNOSIS.md` is a start-up race and R-26 demotes "null dereference" to a hypothesis.
camillerobin reports, **on the same image**, an intermittent start-up race whose symptom is a read
of guest address 4. That is a concrete, checkable candidate for the *first* violation:

- check whether `0x82050908` is a registered function in our generated `default.xex` code and what
  its prologue loads (static, no run needed);
- check whether the thread `0xF800002C` runs it (needs the faulting PC, which our log does not print
  — `BUG-007_DIAGNOSIS.md:352`).

What is NOT established: that BUG-007's faulting instruction is in `sub_82050908` or its callees;
that the race reproduces on x86-64 Linux; that the hook is correct for us. The hook also does not
address the **repeat mechanism** (POSIX dispatcher returns without changing context), which is
separate and SDK-side. `default.xex` is byte-for-byte the same code geometry in 0.0.0.2 and 0.0.0.3
(THIRD_PORT_STUDY §1.1), so this address would also exist in the reference edition — HYPOTHESIS
that upstream's Windows timing simply never loses the race.

### 3.2 Other game hooks (fifadllzf.xex, our image)

`wc10/src/fifadllzf_hooks.cpp` (ESTABLISHED): `sub_82658B88` frame-pacing busy-wait turned into
host sleeps (also changes cut-scene/replay divisor 40 → 120 unless `WC10_CINE_DIV`);
`sub_82724130` ring-buffer wait, 50 µs sleep per poll. Power/thermal fixes, not bug fixes. Note:
the replay divisor change alters replay frame pacing — any replay-related observation on such a
build is not comparable to ours.

### 3.3 Graphics: settings passed on every launch (ESTABLISHED, `GameActivity.java:557-596`)

| Setting | Value | Their stated reason (quoted/paraphrased) | Exists at our pin `bd833a2`? |
|---|---|---|---|
| `gpu.xenos.edram_wrap_render_targets` | **false** (new setting, their SDK patch) | "Half-time, replays and the training ground clear stencil with a 4x MSAA depth-only quad whose estimated extent runs past the end of EDRAM. **Wrapping it onto tile 0 took the final color image from the frame and the screen stayed black.**" | **The wrapping code exists** (`src/graphics/pipeline/render_target/cache.cpp:657`, `kEdramTileCount + edram_bases_sorted[0].first`); the setting does not. Upstream `origin/development` still wraps (`src/gpu/xenos/pipeline/render_target/cache.cpp:537`). |
| `gpu.xenos.allow_invalid_fetch_constants` | true | "The game binds fetch constants of the 'invalid' type in a match (hundreds per frame). Skipping them … dropped those textures." | Yes (`gpu_allow_invalid_fetch_constants`); our app already sets true (`pc/src/fifawc10_app.h:78-79`) |
| `gpu.xenos.clear_memory_page_state` | false | ~25 % of frame on the device; "the game draws correctly without" | — (perf) |
| `gpu.anisotropic_override` | -1 | keep game's filtering | — |
| `gpu.xenos.readback_resolve` | fast | team-select globe reads a small resolve on CPU | — |
| `gpu.xenos.readback_resolve_max_bytes` | 65536 (new setting, their patch in `vulkan/command_processor.cpp:4155`) | read back only small resolves | no |

The EDRAM change is a 4-line patch in `pipeline/render_target/cache.cpp` plus a `REX_SETTING` in
`xenos_settings.h` (diff ESTABLISHED). **Bears on mechanism "render-target EDRAM range / overlap
between a depth-only MSAA target and the colour target at tile 0", which is a lead for BUG-003**
(render-target management is in BUG-003's lead list; their symptom is *black*, ours is *grey haze*
or blur, in the **same situations — replays**). HYPOTHESIS: a partial overwrite rather than a full
one could look like a wash rather than black. Not established; needs a capture.

### 3.4 Audio (ESTABLISHED in diff; relation to BUG-001 HYPOTHESIS)

- `src/apu/audio_system.cpp`: new "pacer" thread. Quoted: "The device pulls in bursts (768 samples
  on Android, three frames back to back). **A title that wakes its mixer with an auto-reset event per
  callback renders one frame for the whole burst and fills the rest with silence**, so the pacer
  spreads the callbacks out at the frame rate, as the console's audio hardware does." Plus a 5 s
  underrun/latency debug report.
- `src/apu/sdl3/sdl3_audio_driver.cpp`: Android only, clamp to 2 channels (Android plays only the
  first two of a 5.1 stream on a stereo device).
- README: "Sound — 5.1 mixed down to stereo (centre voice kept)".

At our pin the architecture differs: `src/audio/sdl/sdl_audio_driver.cpp:181-224` pops one queued
frame per 256-sample chunk, **writes silence when the queue is empty mid-callback** (lines 184-193),
and releases a counting semaphore once per frame (line 222). So the "burst → silence" mechanism has a
counterpart at our pin (silence splices when a device callback asks for more than is queued). Whether
the guest coalesces wakeups is not established. **Bears on mechanism "device-callback burst size vs.
guest mixer wakeups / silence splicing", a lead for BUG-001** (our endpoint: 6 ch 48 kHz; 3D-scene
dependence would fit a heavier mixer — HYPOTHESIS).

### 3.5 Threading (ESTABLISHED in diff)

- `src/base/threading_posix.cpp`: `DrainStaleWakeups()` — "No suspend count, so nothing waits on
  the semaphore: drop a stale Resume token", called in two suspend paths. Local, not upstream at
  v0.11.0. Bears on the **stale suspend token** mechanism (H-hypothesis tied to upstream `d48a36c`,
  2026-12-06, first in `nightly-20261207-1067d550`, not in any v0.x tag yet by `tag --contains`).
- `kernel_thread.cpp`: `IsParkedInSuspend` registry; `title_state.cpp`: background-suspend of all
  guest threads (Android only); `TitleState::WorkspaceRelay` ("Crash in `XamAlloc` — XAM goes
  through the current workspace").

### 3.6 Known problems of this project (ESTABLISHED, search API)

[#1](https://github.com/camillerobin/wc10-recomp-android/issues/1) (2026-12-08) Fr,De,It ISO not
recognised on Samsung SM-S928B; [#2](https://github.com/camillerobin/wc10-recomp-android/issues/2)
(2026-12-08) closes on start (OnePlus, Android 11). No graphics/audio reports. Releases page not
readable (API blocked).

## 4. eliasantoniorodrigues1 — Linux / SteamOS port of Rami (Vulkan)

Read at `b1c605225a625bc9c6cb7e816581589925d6b2cd` (2026-12-01). 7 commits on top of Rami's
`7ca2bea` (ancestor verified), all by "Elias Rodrigues" (credited as "earlog"), 2026-11-30..12-01:
`4533ac7` native Linux build fixes and CPU busy-wait reductions; `e8d7977` Linux/SteamOS build
scripts; `fc3cc93`/`4653e79` README, artwork; `d67a167` frame-limiter override without the
Windows-only host offset; `bf694bf` "fake occlusion queries by default, optional RenderDoc
capture"; `b1c6052` "fix guest memory leak in /dev/shm, cut GPU-thread and call overhead".
Licence MIT (inherited). 0 issues, 0 PRs.

- **SDK — ESTABLISHED:** `linux/build_linux.sh:22-23` clones `rexglue/rexglue-sdk` at
  `c94f5ebdcb3c9d1a460ca48e04f9758448f8d518` (2026-08-21, "Release v0.10.0"; `describe` =
  `v0.10.0-2-gc94f5ebd`), applies `patches/rexglue-v0.3-local.patch` (Rami) +
  `patches/rexglue-linux.patch` (499 lines: `function_dispatcher.{h,cpp}` per-thread indirect-call
  cache with generation counter, `dynlib_posix.cpp`, `memory_posix.cpp`, `perf/counter.cpp`,
  `threading_posix.cpp` sub-ms sleep rounding, `command_processor.cpp`, `xboxkrnl_threading.cpp`
  zero-delay sleep option `REX_ZERO_DELAY_SLEEP_US`, `game_ui_fonts.cpp`).
- **Edition:** inherits Rami → 0.0.0.2 PAL (overrides are 0.0.0.2 addresses). Not ours.
- **Renderer/config — ESTABLISHED (`linux/worldcup2010.toml`):**
  - `render_target_path_vulkan = "fsi"` — quoted: "exact Xbox 360 pixel formats (needs fragment
    shader interlock …). **Fixes the blue wash over the pre-match presentation screens.** `fbo` —
    faster approximation … with colour errors on some screens."
  - `occlusion_query_enable = false` — "With real queries the **minimap and the ball landing marker
    disappear** in matches on the Vulkan backend."
  - `mnk_mode = true`, `input_backend = "sdl"`.
  - Both settings exist at our pin (`render_target_path_vulkan` in
    `src/graphics/vulkan/render_target_cache.cpp:40`, default "" ; `occlusion_query_enable` in
    `src/graphics/command_processor.cpp:45`, default true). Our app sets neither (grep of `pc/`).
  - **Bears on mechanism "Vulkan render-target path (FBO approximation vs FSI exact formats)", a lead
    for BUG-003**: on the same game and the same backend, someone observed a colour *wash* over some
    screens that `fsi` removed. HYPOTHESIS: our grey haze/blur could belong to the same family
    (format/blending approximations of the FBO path). Not established; a controlled A/B with
    `render_target_path_vulkan=fsi` (driver must expose fragment shader interlock) would test it.
    Note that upstream SDK after our pin has many FSI fixes (e.g. `50659196` 2026-12-07 "apply the
    blend factors to MIN and MAX on FSI and host render targets", `d6138745`, `5e9b5c3a`,
    `ad758465` 2026-12-06), so FSI at `bd833a2` is the older implementation.
  - Also bears on BUG-002 (confetti in front) only weakly: occlusion queries affect visibility of
    markers, not depth ordering — HYPOTHESIS, low.
- **/dev/shm — ESTABLISHED:** quoted: "Unlinking only in CloseFileMappingHandle left a multi-GB
  /dev/shm object behind after every run that ends with a hard exit or a crash (the usual way the
  game closes) … until /dev/shm filled up and guest memory writes died with SIGBUS." Their fix:
  `shm_unlink` right after creation. At our pin `src/core/memory_posix.cpp` unlinks only in
  `CloseFileMappingHandle` (lines ~477-494) → same exposure, and our exit path is a hard exit in
  201 ms (BUG-005 note). Upstream fixed it differently: `48846eeb` (2026-10-15, "fix(memory): remove
  shared memory names left behind by dead processes", first tag **v0.11.0**, **not in `bd833a2`**)
  and `c26ba914` (2026-12-01, macOS unlink-at-create). Not one of BUG-001..008, but a Linux-only
  hazard worth an F-entry; HYPOTHESIS that it could manifest as SIGBUS after many runs on our build.
- **Known issues (ESTABLISHED, README diff):** "matches run at the game's 30 FPS … on a Legion Go a
  TDP limit of 15 W drops frames and **makes the audio crackle**; 25-30 W holds 30 FPS", and "the
  minimap and the marker above the controlled player flicker". Bears on BUG-001 (crackle under CPU
  starvation in matches, menus fine) — HYPOTHESIS that our crackle is CPU-budget related.

## 5. HossEz/fifa-world-cup-2014-recompiled — same SDK pin, sibling EA title

Read at `d495768d524e7e54de1d42abd7a88de19b03441c` (2026-11-25, v0.3.2), 152 commits from
`ac6712f` (2026-10-17). BSD-3 (HossEz). D3D12. Layout mirrors CalinGraphics (launcher, installer,
pc, patches, tools) — HYPOTHESIS: same author family or derived. **SDK base ESTABLISHED:
`patches/rexglue-sdk/README.md`: "Base: rexglue-sdk `development` @ `bd833a2`" — our pin.** 46 SDK
patches. Game: 2014 FIFA World Cup Brazil — **nothing address-related transfers**.

Patches that bear on our mechanisms (all ESTABLISHED as text; relation HYPOTHESIS):

| Patch / commit | What | Bears on |
|---|---|---|
| `0035-single-precision-fma-inline` (`46c3007`, 2026-10-26) | `fmadds/fmsubs/fnmadds/fnmsubs` lowered as `double(float(a*b+c))` instead of `double(float(std::fma(...)))`: "std::fma would be a call into the C library (the game is built for SSE4.2, without the FMA instruction) … 30% of the game's audio mixer thread, which then couldn't keep up on a 2-core laptop (**robotic, slowed audio**)". Changes rounding in a tie ~1/2^29. | **BUG-001** (CPU cost of the EA audio mixer — Rami #22's profile shows `fmadds`/`fnmsubs` in `RwAudioCore Dac`). At our pin `src/codegen/builders/floating_point.cpp:208-214` is the `std::fma` form (verified). Whether our Linux build compiles with `-mfma` (then `std::fma` inlines) is not checked — HYPOTHESIS. |
| `0001-gpu-resident-resolve-data` | FIFA reads resolves on the CPU (`memcpy`, `XGUntileSurface`) for kit composites, shadow and **stadium lighting maps**; stale data gives "black stadium, dark shadows, wrong kits". | BUG-003 lead "render target management / resolve" — HYPOTHESIS that a CPU-read resolve (e.g. luminance/post-processing input) could feed a haze. |
| `0014-clear-msaa-redirect` | D3D9 clears drawn as 4x/2x MSAA rectangles on a half-size surface; rewritten to single-sample. | Same EDRAM/MSAA clear family as camillerobin §3.3 |
| `0006-texture-changed-while-loading` | race between CPU writes and texture load → stale glyph textures | not our BUGs |
| `0012-vpkd3d128-same-register` | codegen bug when dest = src in `vpkd3d128` (vertex half-floats) | recompilation-defect class (BUG-007 H-list mentions recompilation defects; no link claimed) |
| `0039-shadow-slope-bias`, `0040-resolve-downscale-average`, `0016`, `0009` | resolution-scale correctness | only if we scale resolution |
| `pc/fixes/boot_race_fixes.cpp` | two **start-up races** in that game's `default.xex` "that the console's thread timing never exposes": heap set-up thread vs first allocation (null vtable call), delete before global allocator exists. | Same *class* as camillerobin §3.1 → corroborates H1 (start-up race) as plausible for EA titles on PC — HYPOTHESIS for BUG-007 |
| `0005-invalid-call-callers` | logs LR, r3/r30/r31 and guest back-chain on invalid calls | diagnostic method for BUG-007 (faulting PC missing) |

Issues (search API, 34): [#33](https://github.com/HossEz/fifa-world-cup-2014-recompiled/issues/33)
"Jerseys are pink in the replay" (open); [#24](https://github.com/HossEz/fifa-world-cup-2014-recompiled/issues/24)
0xC0000005; [#17](https://github.com/HossEz/fifa-world-cup-2014-recompiled/issues/17) DEVICE_HUNG;
[#5](https://github.com/HossEz/fifa-world-cup-2014-recompiled/issues/5) Linux black screen with audio
(Vega 3); [#10](https://github.com/HossEz/fifa-world-cup-2014-recompiled/issues/10) "slow motion".
Bodies not read beyond titles.

## 6. Others

- **Simon3Sarkis/fifa-street-3-rexglue-sdk**, commit `0607275fba48eee848e30259735e159c2bb4dd0a`
  (author mchughalex, 2026-07-11, "Audio: fix credit-pacing starvation on large device quanta
  (robotic/slowed audio)"; **not in upstream rexglue**). Quoted: PipeWire "force-quantum / Bluetooth
  / HDMI sinks can request more audio per callback than the credit pool depth, so the queue
  legitimately runs dry mid-request … Waiting a few ms for those beats **splicing silence**".
  Older SDK layout (`src/audio/sdl/sdl_audio_driver.cpp`), like our pin. **Bears on mechanism
  "silence splicing when a large host callback outruns the queue", a lead for BUG-001 on Linux**
  (our pin writes silence when `frames_queued_` is empty mid-callback, §3.4). Licence of that fork
  not checked → method only.
- **Chrs2324/FIFA10Recomp** (FIFA 10; also has a module `fifadllzf`): no LICENSE → read only. SDK
  v0.10.1 (`546a082a`) + `patches/rexglue-sdk.patch`; own D3D12 renderer "ReGPU" claims "no shader
  hitches or missing effects". No haze/DoF/confetti/XMA notes found by grep. Not useful for our BUGs.
- Code search for `"Write to unknown register" XMA` returns only SDK/Xenia copies — the message is a
  generic XMA register-write log, no project reports it as a cause of crackle (ESTABLISHED: search
  results only).
- Web search ("2010 FIFA World Cup … recompiled … haze blur", "World Cup 2010 recomp rexglue Linux
  Vulkan") found no relevant report (WebSearch, 2026-12-13).

## 7. BUG-by-BUG findings

| BUG | Anything resembling it elsewhere | Available solution? | Status |
|---|---|---|---|
| **BUG-007** read of guest 0x4, loop | **camillerobin `sub_82050908` hook, same image**: start-up race where a worker "reads guest address 4" (§3.1). HossEz boot races in WC2014 (§5). Rami `round30-1-fault-loop-and-safe-dump.patch`: a fault loop of 14,284 repeats caused by their own diagnostic reading guest 5 in the null page; they terminate when "the same guest register context [is] seen three times in a row on one thread" — **method** for breaking an infinite AV loop (Windows-only code). | A *candidate* first-violation site to verify statically on our image; a *method* (repeat detection) for the loop. No fix. | HYPOTHESIS (strongest lead found) |
| **BUG-003** grey haze / blur | Linux fork: `fsi` "fixes the blue wash over the pre-match presentation screens" (Vulkan, same game). camillerobin: EDRAM wrap of a 4x MSAA depth-only clear quad overwrote the final colour at tile 0 in **half-time, replays, training** (black). Rami v0.6: bloom/DoF/replay RTs kept native under upscale ("Missing UI elements addressed via upscale threshold 640"; `RELEASE_NOTES_v0.6.md:20`) — D3D12, resolution-scale only. HossEz 0001: CPU-read resolves → dark/black stadium. | Settings to A/B: `render_target_path_vulkan=fsi`; an `edram_wrap_render_targets=false`-like patch (not present at our pin). | HYPOTHESIS |
| **BUG-002** confetti in front | Nothing found resembling it. Occlusion-query toggle (Linux fork) affects marker visibility, not depth order. | None | not found |
| **BUG-001** audio crackle in 3D scenes | Rami #22 (Linux/Vulkan, same game, 0.0.0.2): commentary low/slow "with some crackle" in matches only; speech not via XMA; `RwAudioCore Dac` hot on `fmadds`/`fnmsubs`. Rami #23: stutter on non-AVX2 CPU. Linux fork: crackle at 15 W TDP in matches. HossEz 0035: `std::fma` libcall cost → robotic audio; Simon3Sarkis/mchughalex: silence splices under large PipeWire quanta; camillerobin pacer: burst callbacks + auto-reset wakeups → silence fill. | Three distinct mechanisms to check: (a) CPU cost of FMA lowering at our pin (`std::fma`), (b) host callback size vs queue (silence splice, pin lines 184-193), (c) guest-wakeup coalescing. | HYPOTHESIS |
| **BUG-008** BaseHeap::Release not region start | Rami NOTES.md:271: one `[error] BaseHeap::Release (teardown)` during codegen-time guest memory teardown, called "Cosmetic" by them. Different context (codegen tool, not a match). | None | weak, not same context |
| **BUG-005** settings not persisted | Rami NOTES.md:73-115: 64-bit XUID truncated to 32 bits → game never sees its saves (content enumerated under `00000000BABEBABE`); fixed by their XUID shim. CalinGraphics' patch 0008 (aggregate enumerator user saves) is the analogue already in our tree. Linux /dev/shm leak on hard exit (§4) is exit-path related but not settings. | No match for "unsaved settings not persisted". | not found |
| **BUG-006** keyboard | All projects: `mnk_mode` default false; Linux fork and raufnkeler set `mnk_mode = true` in config. No report about gamepad+keyboard coexistence. | Config only | consistent with ours |
| **BUG-004** rmcsave ResolvePath before symlink | Rami NOTES mention `rmcsave` mounts/`ResolvePath … device not found` for `E:\dvdini` (NOTES.md:1484), not `rmcsave:`. | None | not found |

## 8. Edition-specific values (never transpose automatically)

- camillerobin (**our image**, 0.0.0.3, still to re-verify): `sub_82050908` (default.xex, fields
  +76/+80), `sub_82658B88`, `sub_82724130` (fifadllzf), manifest seed `0x83357C98`, table base
  `0x86100000`, settings in §3.3 (Vulkan/Adreno-tuned; `clear_memory_page_state=false` is a perf
  trade-off measured on a phone).
- Rami / Linux fork / PR #26 (**0.0.0.2 or USA**): `sub_82F975A8`, `sub_82F93BF0`, `sub_82F8E168`,
  `sub_82F94A50`, `0x82964568`, `0x8296C15C`, `0x8323FB38`, `sub_82723220`, the 291/326 override
  lists, `true_vsync`.
- HossEz (**other game**): every `sub_…` and `0x83D568F4`, shader hashes in 0014.
- Settings values everywhere are tied to their renderer (D3D12 vs Vulkan), device and SDK version.

## 9. What could NOT be accessed

- `api.github.com/repos/<o>/<r>/…` (repo metadata, issue comments, releases, forks lists) returned
  403 "GitHub access to this repository is not enabled for this session" for every repo, via `gh`
  and via curl. **Search endpoints worked** (repositories, code, issues, commits).
- Issue **comments** were read only for Rami #20, #24, #27 via WebFetch (summaries, not verbatim);
  all other comments unread. HossEz issue bodies not read (titles only).
- Release notes / assets on GitHub Releases pages (Rami v0.8 installers, camillerobin APK) not read;
  the installer's hash table is known only from user logs.
- CalinGraphics: issue count 0 via search — cannot tell whether issues are disabled.
- Simon3Sarkis fork licence and the rest of its history not read; only `0607275fba` inspected.
- Discord/Reddit/forums: not searched beyond two WebSearch queries (no hits).
- Nothing was executed; no claim about runtime behaviour of any project was verified.
