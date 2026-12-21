# LOT-05C-C annex A — Every upstream commit since v0.14.0, classified

Generated from a public, read-only clone of `rexglue/rexglue-sdk` on 2026-12-21 with
`git log --no-merges --reverse` and `git show --name-only` (the script is not kept: it only
maps each changed path to an area by its folder). **The areas are mechanical** — the folders a
commit touches, most-touched first — and say nothing about relevance, which the study
(`docs/LOT-05C-C_SDK_V0150_STUDY.md`) weighs. Dates are commit dates.

Area keys: `codegen` = `src/codegen` and `resources/templates/codegen` (changes the generated
code); `gpu` = `src/gpu`; `audio` = `src/apu`; `kernel` = `src/kernel`; `base` = `src/base`;
`app` = `src/app`; a commit under `src/kernel/xma` or `src/kernel/xboxkrnl/xboxkrnl_audio*` is filed as `audio` when it touches nothing else of the kernel (the mapping is by path prefix: `src/kernel/xboxkrnl/xboxkrnl_audio` matches before `src/kernel`, `src/kernel/xma` does not, so `7e3ecfa5` and `7098dd81` are **XMA decoder** commits whatever their area column shows); `ui` = `src/ui`; `input` = `src/hid`; `storage` = `src/filesystem`;
`ppc` = `src/ppc`; `api` = `include/rex` (the installed headers a port compiles against);
`tool` = `src/rexglue`; `build` = `cmake`, `CMakeLists.txt`; `other` = anything else
(`src/xam`, `.clang-tidy`, ...).

## A.1 `v0.14.0` (`54dc932`) → `v0.15.0` (`0a5135f`): 71 commits, plus the release merge `0a5135fa`

`v0.14.0` is an ancestor of `v0.15.0`. `v0.15.0` is `development` at `77a1becb` plus the release
commit; it is **not** an ancestor of `development` (the release commit is on `main` only).

| Commit | Date | Subject | Areas | Files |
|---|---|---|---|---|
| `7098dd81` | 2026-12-08 | fix(xma): handle split XMA1 frame headers across 2 KB packets (#737) | kernel, tests | 2 |
| `7e3ecfa5` | 2026-12-09 | fix(xma): free the AVPacket, keep the init read offset and fix the context merge and drain (#738) | kernel, audio, tests | 4 |
| `5f7e1d4b` | 2026-12-09 | fix(codegen): take a jump table bound from the branch before the dispatch | docs, codegen, tool, tests | 6 |
| `7d8175ef` | 2026-12-09 | fix(codegen): accept only an mtspr to CTR as the jump table mtctr | codegen, tests | 2 |
| `aeaeaddb` | 2026-12-09 | fix(codegen): read a shifted halfword jump table two bytes per entry | codegen, tests | 3 |
| `ee8bbf4f` | 2026-12-09 | refactor(codegen): find index register writes in DetectJumpTable from the decoder | codegen, tests | 2 |
| `467f4a82` | 2026-12-09 | test(codegen): tag the scanner cases with their folder only | tests | 1 |
| `757c7a89` | 2026-12-10 | fix(tests): use rex::MoveOnlyFunction in the heap allocation test (#747) | tests | 1 |
| `2e70d747` | 2026-12-11 | feat(app): add the OnTitleUnload hook and TitleRuntime::OnTitleStopped | kernel, docs, api, tests, app | 10 |
| `2737103a` | 2026-12-11 | feat(filesystem): read the section digest of an XEX and of a game executable | tests, api, storage, docs | 8 |
| `8080d38e` | 2026-12-11 | feat(codegen): write the section digest of each binary into its PPCImage | codegen, api, docs, kernel, tests | 10 |
| `c2cc6aef` | 2026-12-11 | feat(kernel): refuse a game executable whose section digest differs from the recompiled code | tests, kernel, docs | 10 |
| `fa3a7cff` | 2026-12-11 | feat(base): add IModuleLoader and a lock over the module group lists | base, tests, api | 6 |
| `d21d8a72` | 2026-12-11 | feat(kernel): add IRecompiledImage and RecompiledModule | kernel, tests, api | 7 |
| `f490093f` | 2026-12-11 | feat(kernel): load the recompiled code through a module that TitleApp adds to the module group | tests, docs, api, codegen, kernel, app, other | 38 |
| `17e5ac0f` | 2026-12-11 | fix(base): skip a module in lookups until its Init returns | base, tests | 2 |
| `576ec3d3` | 2026-12-11 | feat(codegen): write one generated tree per variant of the manifest | codegen, docs, kernel, tests, api, tool | 39 |
| `40c7f18c` | 2026-12-11 | feat(ppc): bind hooks and host calls to the selected variant | tests, codegen, api, kernel, docs, ppc | 29 |
| `e8b02711` | 2026-12-11 | feat(codegen): resolve named guest addresses per variant | codegen, tests, docs, api, kernel, ppc | 42 |
| `445a8a53` | 2026-12-11 | feat(app): select the variant module by section digest | docs, api, app, kernel, tests | 12 |
| `dcce4a1b` | 2026-12-11 | test(app): run a title with two variants | tests | 6 |
| `fcf7cb5d` | 2026-12-11 | fix(xam): route RtlDebugPrint to the title debug output | kernel, docs, tests | 5 |
| `e3d2e949` | 2026-12-11 | refactor(base): remove the REX_COMPILER_MSVC branches | api, base | 2 |
| `ce86f371` | 2026-12-11 | test: remove the timing assumptions from the remaining sync and audio tests | tests | 2 |
| `796d9db6` | 2026-12-11 | test(kernel): release the helper threads and bound the rounds of the critical section contention tests | tests | 1 |
| `505d9c64` | 2026-12-11 | fix(kernel): TitleState::Shutdown clears the process runtime after the title stopped callback | tests, api, kernel | 4 |
| `ff5423b8` | 2026-12-11 | fix(kernel): GuestGlobal GetHost and TryGetHost read through the process runtime on a thread with no ThreadState | api, tests | 2 |
| `26cd19ee` | 2026-12-11 | feat(kernel): REX_GUEST_PTR and REX_GUEST_LOAD read guest memory through the process runtime from any thread | docs, api, tests | 4 |
| `17f450d5` | 2026-12-11 | fix(ui): return from DrawOverlays while a title unloads | ui, tests, docs, api, kernel | 10 |
| `a7ab7c5a` | 2026-12-11 | feat(app): add REX_UI, REX_INPUT, REX_GRAPHICS, REX_AUDIO and REX_FILES | api, docs, codegen, tool, tests | 10 |
| `cd1c020f` | 2026-12-11 | fix(app): discard a title exit queued by an earlier launch in TitleApp | app, tests | 2 |
| `737aed29` | 2026-12-11 | feat(app): add RequestTitleRestart | app, docs, api, tests | 6 |
| `d2180219` | 2026-12-11 | feat(app): add SaveSettings | app, docs, api, tests | 6 |
| `96dfcc17` | 2026-12-11 | refactor(kernel): require only settings, logger and filesystem and unbind XAM forwards on a failed Init | tests, kernel | 5 |
| `704ff3b5` | 2026-12-11 | feat(base): stop the modules after a mark in ModuleGroup and skip disconnected modules in lookups | tests, base | 7 |
| `9cdb7979` | 2026-12-11 | feat(base): keep core modules loaded across runs with Config::core_modules and rex::UnloadToCore | base, api, tests | 5 |
| `a40b6280` | 2026-12-11 | feat(app): reload the runtime above core in the same process with rex::app::RequestReload | tests, base, app, docs, api | 20 |
| `1f288172` | 2026-12-11 | test(app): reload a title app to core twice | tests | 2 |
| `42c98136` | 2026-12-11 | tests: fix CHECK macro parsing in variant test | tests | 1 |
| `71a2d5c3` | 2026-12-12 | feat(perf): add per frame counter CSV, run limits and GPU timing to the command processors (#736) | gpu, tests, base, docs, other, build, api, app, ui | 64 |
| `d80ca1de` | 2026-12-12 | test(perf): register the counters of the other tests before filling the counter table | tests | 1 |
| `bcc3e9d5` | 2026-12-12 | feat(rexglue): discover project manifests and allow init without an existing XEX (#745) | docs, tool, tests | 4 |
| `50afe3e7` | 2026-12-12 | fix(base): count a host thread from its creation until its exit signal | base, api, tests | 5 |
| `0c497709` | 2026-12-12 | chore: bump API floor to 0.15 | docs, build | 3 |
| `a8d5bf29` | 2026-12-12 | refactor(base): hold the core boundary in ModuleGroup | base, tests | 4 |
| `fcc64b31` | 2026-12-12 | feat(base): declare a module in its class with rex::Module and the REX_SERVES and REX_NEEDS macros | tests, input, gpu, other, audio, ui, docs, kernel, api, app, base, storage | 54 |
| `47ca3c8d` | 2026-12-12 | feat(base): start modules in the order of their declared needs | docs, base, tests, api | 7 |
| `c039547d` | 2026-12-12 | feat(kernel): require the XAM interfaces at Connect | kernel, tests, docs | 5 |
| `4603464f` | 2026-12-12 | docs(app): document the module lists as sets | api | 2 |
| `00ff242a` | 2026-12-12 | test(app): select another variant after a reload | docs, tests, api, app | 7 |
| `9882047b` | 2026-12-12 | docs(kernel): document title.update_root as the update: mount only | docs, api | 4 |
| `b20cd66b` | 2026-12-12 | perf(gpu): reuse Vulkan descriptors across draws (#752) | gpu, tests, docs | 16 |
| `a76ac54c` | 2026-12-12 | perf(gpu): end Vulkan submissions without waiting for pipeline creation (#753) | gpu, docs | 6 |
| `84f1c449` | 2026-12-12 | perf(gpu): share pipelines across alpha factors and D3D12 depth bias, and translate stored shaders on several threads (#754) | gpu, tests, docs | 21 |
| `9081b98d` | 2026-12-12 | perf(gpu): specialize FSI pixel shaders for the draw's fixed function state (#755) | gpu, tests, docs | 14 |
| `3c435833` | 2026-12-12 | perf(gpu): specialize ROV pixel shaders for the draw's fixed function state (#756) | gpu, tests, docs, api | 22 |
| `695e8878` | 2026-12-12 | perf(gpu): skip the shared memory lock when every requested page is valid (#757) | gpu, tests | 11 |
| `8328622d` | 2026-12-12 | feat(kernel): unload a title with a reason | tests, api, app, kernel, docs, codegen | 25 |
| `e371fe60` | 2026-12-12 | feat(kernel): send title launch and unload to modules that serve ITitleEvents | docs, api, kernel, tests, base, app | 20 |
| `7c22a5c4` | 2026-12-12 | feat(base): order a module after a named module with REX_AFTER_MODULE | tests, base, docs, api | 13 |
| `0e2b759a` | 2026-12-12 | fix(gpu): use local dxgi_output reference in Presenter::DXGIUITickThread (#746) | gpu | 1 |
| `510311a4` | 2026-12-13 | perf(gpu): recheck only the used texture bindings when a texture becomes outdated (#762) | tests, gpu, docs | 7 |
| `e7f7b1da` | 2026-12-13 | perf(gpu): reuse idle host render targets when a surface moves its EDRAM base (#765) | gpu, tests, docs | 10 |
| `8409ef10` | 2026-12-13 | fix(xam): return DEVICE_NOT_CONNECTED for keyboard-only keystroke queries without mnk_passthrough (#759) | other, tests | 2 |
| `b319ecd1` | 2026-12-13 | perf(gpu): cut the CPU work of shader analysis and the draw extent estimate (#766) | gpu, tests, docs | 11 |
| `0cb389b4` | 2026-12-13 | perf(gpu): add exact write invalidation and fix the physical heap write listeners (#761) | gpu, tests, docs, api, kernel | 20 |
| `d3c0c71b` | 2026-12-13 | perf(gpu): write register runs in bulk and publish the PM4 read pointer on time (#763) | gpu, tests, docs | 7 |
| `7d94ffa0` | 2026-12-13 | perf(gpu): reuse the host viewport between draws (#764) | gpu, tests, docs | 10 |
| `3bcddc42` | 2026-12-13 | ci: remove the mac-amd64 release build | ci | 3 |
| `85de8268` | 2026-12-13 | test(gpu): fail before reading a counter that FindCounter did not find | tests | 2 |
| `77a1becb` | 2026-12-13 | ci: build the tests after a failed clang-tidy step | ci | 1 |

## A.2 After `v0.15.0`: `development` from `77a1becb` to `173734e0` (2026-12-20), 34 commits

Read on 2026-12-21. `173734e0` is the head of `development` that day; `main` is still `v0.15.0`.
The only tag after `v0.15.0` is **`nightly-20261219-98d64e9e`**, on `98d64e9e` below. **None of
these commits is in a release.**

| Commit | Date | Subject | Areas | Files |
|---|---|---|---|---|
| `f2325c3e` | 2026-12-18 | fix(gpu): fix Vulkan write access, device requests, pipeline storage versions and shader publishing (#785) | gpu, tests | 25 |
| `f2bcaeb4` | 2026-12-18 | feat(gpu): report occlusion, visibility and screen extent queries from what is drawn (#786) | gpu, tests, docs | 14 |
| `7e31d553` | 2026-12-18 | feat(gpu): write memory exports where and when the guest expects them (#787) | gpu, tests, docs, other, api | 49 |
| `917e2d77` | 2026-12-18 | feat(gpu): translate shaders and create pipelines off the draw thread (#788) | gpu, tests, api, kernel | 17 |
| `ddc05f73` | 2026-12-18 | feat(gpu): resolve render targets straight into shared memory and fix texture layouts (#789) | gpu, tests, api, other, docs | 50 |
| `005f7031` | 2026-12-18 | fix(gpu): fix MIN and MAX blending, bound DXBC indices and add console ALU precision (#790) | gpu, tests, other, docs | 49 |
| `5b831bdd` | 2026-12-18 | feat(gpu): add the guard band, the console's sample positions and dual-source blending (#791) | gpu, tests, other | 49 |
| `8f4ba352` | 2026-12-18 | feat(gpu): share guest memory with the GPU and copy resolves back when the CPU reads them (#792) | gpu, tests, docs, api, base | 23 |
| `d0379220` | 2026-12-18 | feat(gpu): complete texture fetches and control flow in SPIR-V shaders (#793) | gpu, tests, other, docs, base | 45 |
| `aee7113c` | 2026-12-18 | feat(gpu): complete the render target formats, EDRAM aliasing and primitive types on Vulkan (#794) | gpu, tests, other, api | 40 |
| `65c133a9` | 2026-12-18 | feat(gpu): keep small surfaces at 1x and cover whole guest pixels with resolution scaling (#795) | gpu, tests, docs | 8 |
| `a754d13b` | 2026-12-18 | feat(gpu): bring Direct3D 12 up to the Vulkan features and build the resolve shaders from source (#796) | gpu, tests, docs | 40 |
| `789240f0` | 2026-12-18 | fix(gpu): fetch vertices and textures like the console (#797) | gpu, tests, api, other, docs, base | 171 |
| `f0fee03b` | 2026-12-18 | fix(gpu): store, resolve and present colors like the console (#798) | gpu, tests | 9 |
| `36145758` | 2026-12-18 | fix(gpu): do shader math, draw primitives and tessellate like the console (#799) | gpu, tests | 38 |
| `61a0caf3` | 2026-12-19 | feat(codegen): implement vrlb (#806) | codegen, tests | 3 |
| `1cce86e4` | 2026-12-19 | fix(xam): implement XUserMuteListQuery in XLiveBaseApp::DispatchMessageSync (#760) | other, tests | 2 |
| `98d64e9e` | 2026-12-19 | fix(hid): post SDL_PumpEvents to the UI thread in SDL3InputDriver::State::Pump (#772) | input | 1 |
| `f82c5707` | 2026-12-19 | fix(xenos): keep float16 denormals with a power of two mantissa in HalfToFloat | api, tests | 2 |
| `40a04b14` | 2026-12-19 | fix(gpu): read vertex and texture fetch constants of every type and remove allow_invalid_fetch_constants | gpu, tests, docs, base | 11 |
| `42528e4c` | 2026-12-19 | fix(gpu): skip the texture exponent bias for a bias of 0 in the DXBC and SPIR-V fetch | gpu | 2 |
| `1ba3b813` | 2026-12-20 | fix(gpu): read the resolve rectangle through a fetch constant of every type | gpu, tests | 2 |
| `e9569cb9` | 2026-12-20 | fix(gpu): round the 2-bit channel of 2_10_10_10_AS_16 fractions on the 10-bit grid | gpu, tests | 2 |
| `130ba12d` | 2026-12-20 | fix(gpu): reject texture fetch constants with impossible dimension fields or a footprint past 512 MB (#739) | gpu, other, tests | 3 |
| `6a8af441` | 2026-12-20 | test(gpu): check that the 32 and 64 bpb texture load shaders swap the bytes of each 32-bit word | tests | 1 |
| `778e888a` | 2026-12-20 | fix(gpu): blend stacked texture layers in 1/32 steps, read the border past the end under clamp modes 4 and 5 and wrap NaN layer coordinates to layer 0 | gpu, tests | 4 |
| `5c7edef7` | 2026-12-20 | fix(gpu): write w of the second dst operand to the w of the DXBC dst result | gpu, tests | 2 |
| `4fb250cf` | 2026-12-20 | fix(gpu): gather pixel shader vertex fetch constants of every type and limit each range to the end of physical memory | gpu, tests | 2 |
| `b4450574` | 2026-12-20 | fix(gpu): compute snapped texture fractions of 9 to 11 bits on the grid without a float divide | gpu, tests | 5 |
| `a42a8bc0` | 2026-12-20 | fix(gpu): decode half float vertex fetches in SPIR-V with integer operations to keep denormals | gpu, tests | 6 |
| `d38f79aa` | 2026-12-20 | refactor(gpu): move the shader front end to rexxenos | gpu, tests, other, docs | 61 |
| `953764b2` | 2026-12-20 | test(gpu): move CPUCodeEmitter to cpu_code_emitter.h | tests | 2 |
| `dd1c28ae` | 2026-12-20 | feat(gpu): add the float16 decode shader code steps with console fixtures | tests, other | 8 |
| `173734e0` | 2026-12-20 | refactor(gpu): convert float16 vertex fetches with the shared decode steps in DXBC and SPIR-V | gpu, tests, other | 10 |
