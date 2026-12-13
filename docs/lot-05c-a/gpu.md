> **Annex A of the LOT-05C-A dossier** (`docs/LOT-05C-A_SDK_STUDY.md`). A working annex prepared by a read-only research pass over public sources on 2026-12-13; the items the dossier relies on were re-read by its author (dossier §2). Local paths of the study environment are elided as `scratchpad/…`. **No statement here closes or attributes any anomaly.**

# LOT-05C-A — Upstream ReXGlue SDK, GPU / graphics side, bd833a2..origin/development

Scope: every upstream commit between the pin `bd833a2` (== v0.10.1) and `origin/development` @ `0e2b759a`
that touches the GPU side (Vulkan/D3D12 command processors and pipelines, SPIR-V/DXBC translation, texture
cache, resolve/EDRAM/render-target cache, depth/stencil, blend, presenter/swapchain/pacing, draw extent
estimation, shared memory/memexport, MoltenVK/macOS). Read-only study; nothing here is a confirmed cause of
any BUG. "B2" = bears on a lead for BUG-002 (confetti in front), "B3" = bears on a lead for BUG-003 (grey
haze / blur), "mac" = bears on LOT-06 (MoltenVK).

## 0. Method

* `git log --no-merges bd833a2..origin/development` restricted to `src/graphics include/rex/graphics src/gpu
  src/xenos include/rex/gpu include/rex/xenos src/ui/{vulkan,d3d12,presenter*,shaders,surface_*}
  include/rex/ui` (150 commits), union with a subject grep
  (gpu|vulkan|d3d12|shader|texture|render|resolve|edram|depth|blend|msaa|presenter|swap|moltenvk|metal|apple|
  macos|spirv|dxbc|xenos|graphics|draw|stencil|gamma|srgb|frame|vsync|present) and a file-name grep
  (vulkan|moltenvk|metal|xenos|gpu|graphics|d3d12|spirv|shader|presenter), hand-filtered to 166 commits.
  The first containing release tag was taken with `git tag --contains --sort=creatordate` (nightly tags ignored;
  `git describe --contains` fails on these commits because the branch is merged, so it was not used).
* Pickaxe searches (`-G`) on depth state (depthTestEnable/zfunc/z_enable/early_z...), blend state
  (blendEnable/colorWriteMask/BlendFactor/alpha_test/alpha_to_mask), gamma/PWL/exp_bias, half-pixel/LOD/
  anisotropy/resolution scale, float24/D24FS8 host depth, point sprites/rect lists/quad lists, to find
  behavioural changes hidden in large commits.
* Every fix judged relevant was read as a diff and its "before" code was looked up at the pin with
  `git show bd833a2:<old path>` (the pin uses `src/graphics/...`, `include/rex/graphics/...`,
  `src/ui/vulkan/...`, class names `SpirvShaderTranslator`, `uint32_t`, `REXCVAR_*`).
* Our own configuration was read (read-only) to know which code paths are live: the app forces
  `execute_unclipped_draw_vs_on_cpu = true` (`pc/src/fifawc10_app.h:72-73`); no `render_target_path` is set
  anywhere, so on Vulkan the pin selects **host render targets (FBO path)**, not FSI
  (`bd833a2:src/graphics/vulkan/render_target_cache.cpp:209-213`: only the literal "fsi" selects FSI);
  `gamma_render_target_as_unorm16` defaults to true (`bd833a2:src/graphics/flags.cpp:24`);
  `vulkan_dynamic_rendering` defaults to true (`bd833a2:src/graphics/vulkan/command_processor.cpp:67`).
  The Windows launcher writes `resolution_scale = 2` by default (`launcher/Settings.cs:16,99`); whether the
  Linux runs use a scale > 1 was not checked here.

ESTABLISHED = read in source/diff. HYPOTHESIS = plausible link, not demonstrated. No statement below says
that any commit fixes a BUG.

## 1. Headline findings (ordered by relevance to BUG-003 / BUG-002 / macOS)

### 1.1 `87bf97d2` — 8888 <-> 8888_GAMMA render-target transfer converts gamma the wrong way (B3, strongest lead)
* 2026-12-06, "fix(gpu): decode gamma when an 8888 render target is transferred to a gamma one (#728)",
  first tag **v0.14.0**. Files: `src/gpu/xenos/vulkan/render_target_cache.cpp`,
  `src/gpu/xenos/d3d12/render_target_cache.cpp` (1 line each).
* Mechanism (ESTABLISHED): in the host-render-target path an EDRAM range can change owner between a
  `k_8_8_8_8` RT and a `k_8_8_8_8_GAMMA` RT; the transfer shader then converts colour space. With
  `gamma_render_target_as_unorm16` (default true) the GAMMA RT is a separate `R16G16B16A16_UNORM` image
  holding *linear* values, while 8888 holds the raw (PWL-gamma-encoded) bits; `GetColorResourceFormat`
  only aliases the two when the storage is not separate (`bd833a2:include/rex/graphics/pipeline/render_target/cache.h:626-632`).
  The pin tests `dest_color_format != k_8_8_8_8` and then applies **LinearToPWLGamma** when the destination is
  GAMMA (should decode) and **PWLGammaToLinear** when the destination is 8888 (should encode). The fix flips
  the test to `==`.
* Present at pin: **yes** — `bd833a2:src/graphics/vulkan/render_target_cache.cpp:3507-3519` (Vulkan) and
  `bd833a2:src/graphics/d3d12/render_target_cache.cpp:3044-3055` (D3D12, i.e. the Windows build has it too).
* Consequence (HYPOTHESIS): whenever the title re-uses an EDRAM range written as 8888 as an 8888_GAMMA target
  (or the reverse) — common in multi-pass post-processing that aliases EDRAM — the transferred image is
  gamma-encoded twice (lifted mid-tones: washed-out, greyish look) or decoded twice (darkened). A grey veil
  limited to certain scenes (replays, cut-ins, coaches) fits "only when a given pass sequence aliases
  EDRAM", but this is not demonstrated. Test: RenderDoc capture of a hazy frame, look for transfer passes
  from 8888 into an R16G16B16A16_UNORM RT; or run once with `gamma_render_target_as_unorm16 = false` (then the
  conversion code is not reached because both share one R8G8B8A8 resource) and compare.
* Backport: trivial (one comparison in each backend; independent of every refactor).

### 1.2 `c760562e` — 64bpp clear value halves swapped; Vulkan resolve shaders: 16_16 EDRAM unpack, DXT3A_AS_1_1_1_1 (B3)
* 2026-12-06, "fix(gpu): take a 64bpp clear's low half from RB_COLOR_CLEAR_LO, unpack 16_16 EDRAM down to
  -32 and fix the DXT3A_AS_1_1_1_1 bit order", first tag **v0.14.0**. Files: `draw_state.h`
  (`ResolveRequest::GetColorClearValue/GetColorClearShaderConstants`), both `render_target_cache.cpp`,
  10 regenerated Vulkan `resolve_full_*_cs.h` (incl. `_scaled_`), `texture_load_dxt3aas1111_argb4_cs.h`.
  Only the **Vulkan** SPIR-V headers were regenerated; the DXBC ones were not touched.
* Mechanism (ESTABLISHED): (a) for 64bpp colour formats (16_16_16_16, 32_32_FLOAT) D3D writes the low 32 bits
  of the clear to RB_COLOR_CLEAR_LO and the high 32 bits to RB_COLOR_CLEAR; the pin packed them the other
  way round both in the resolve-clear shader constants and in the host-RT clear (`clear_values[1] =
  rb_color_clear | lo << 32`), so a resolve-with-clear of a 64bpp RT writes R,G <-> B,A swapped clear values;
  (b) the Vulkan resolve compute shaders unpacked 16_16(_16_16) fixed EDRAM data clamped too high (range
  should reach -32); (c) the DXT3A_AS_1_1_1_1 texture-load shader used the wrong bit order.
* Present at pin: **yes**. `bd833a2` clear code is the old packing; the SPIR-V words of
  `resolve_full_32bpp_cs.h`, `resolve_full_64bpp_cs.h` and `texture_load_dxt3aas1111_argb4_cs.h` at the pin
  are word-for-word identical to the pre-fix versions (compared after stripping comments).
* Consequence (HYPOTHESIS): wrong clear colour of a 64bpp intermediate (HDR/bloom/DOF buffers are typical
  64bpp users) could tint or veil a post-process output; the 16_16 range only matters for negative values.
* Backport: easy for the C++ part; the shader part means copying 11 generated SPIR-V headers (the shader
  sources are not in the repository, only the generated headers) — mechanical, but they must match the
  pin's resolve constant layout (they do not change it, the commit touched no constant struct).

### 1.3 `469b8c82` — negative window offsets and <32bpp resolve destination (B3, B2 secondary)
* 2026-12-06, "fix(gpu): keep the guest viewport at negative window offsets and resolve below 32 bpp to the
  point's offset (#726)", first tag **v0.14.0**. Files: `src/gpu/xenos/draw_state.{cpp,h}` (+test).
* Mechanism (ESTABLISHED): (a) `GetHostViewport` clamped the viewport origin to >= 0 and returned an
  unsigned offset; now the host viewport keeps a negative origin (`xy_offset` becomes `i32`), relevant when
  `PA_SC_WINDOW_OFFSET` is negative (tiled/predicated rendering and off-screen passes use window offsets);
  (b) `GetResolveInfo`: for non-array 2D destinations whose base address is not 4 KiB-subresource-aligned,
  the macro-tile phase in the low bits of `RB_COPY_DEST_BASE` is now moved into the X offset; the pin computed
  the destination address/extent ignoring it, so <32bpp resolves (8/16bpp formats) land at a shifted address.
* Present at pin: **yes** — `bd833a2:src/graphics/util/draw.cpp:381-387` (clamp) and `:978-1009` (resolve
  extents); `include/rex/graphics/util/draw.h:261` `uint32_t xy_offset[2]`.
* Consequence (HYPOTHESIS): a resolve written to a shifted address leaves the sampled texture stale or
  misplaced (smeared/blurred look in post-processing that reads 8/16bpp intermediates); the viewport clamp
  changes NDC compensation for negative-offset passes. Depth is not changed by this commit.
* Backport: easy-medium (self-contained in `draw.cpp`; consumers at the pin are `float(xy_offset[i])` in both
  command processors, `vulkan/command_processor.cpp:5675-5676`, which accept a signed value).

### 1.4 `30eaa073` — several unrelated real bugs under a D3D12-sounding subject (B2, B3)
* 2026-10-19, "fix(gpu): fix D3D12 bindless samplers, depth handling and tiled addresses", first tag
  **v0.11.0**. Files: `render_target/cache.h`, `primitive_processor.{cpp,h}`, `texture_layout.h`,
  `vulkan/command_processor.cpp`, `vulkan/texture_cache.cpp`, `host/vulkan/vulkan_presenter.cpp`, D3D12 files.
  All of the following are present at the pin (ESTABLISHED by `git show bd833a2:`):
  1. **Depth ownership (B2):** `OwnershipRange::IsOwnedBy` tests `host_depth_encoding_different && !key.is_depth`;
     the caller only sets `host_depth_encoding_different` when `dest.is_depth`
     (`bd833a2:src/graphics/pipeline/render_target/cache.cpp:1187-1188`), so the check is dead. It should
     force a transfer when the range is owned by the same depth RT but the last host-depth copy for that
     encoding (D24S8 vs D24FS8 emulated on a float32 host image) is a different RT. Pin:
     `include/rex/graphics/pipeline/render_target/cache.h:612`. HYPOTHESIS: after a title switches the same
     EDRAM depth between unorm24 and float24 (or reuses it through another RT), the host depth is not
     refreshed from the right copy -> stale/wrong depth for later depth-tested draws (particles tested against a
     depth buffer that does not hold the scene would draw "in front of everything").
  2. **Primitive-processor cache invalidation (B2):** `if (entry_end > physical_address_end)` should be
     `> physical_address_start`, so a cached converted index buffer overlapping the start of a CPU-written
     range is not invalidated (`bd833a2:src/graphics/primitive_processor.cpp:1502-1504`). HYPOTHESIS: stale
     indices for dynamic geometry.
  3. `GetTiledAddressLowerBound3D` masks `front & ~kTextureTileDepth` instead of `~(kTextureTileDepth-1)`
     (`bd833a2:include/rex/graphics/pipeline/texture/util.h:298`) — wrong lower bound for 3D/array
     resolves (B3, HYPOTHESIS).
  4. Vulkan scratch buffer: last stage/access masks swapped at creation
     (`bd833a2:src/graphics/vulkan/command_processor.cpp:3505-3506`) -> wrong barrier source scope.
  5. Vulkan descriptor sets: `descriptor_sets_kept` is computed but never applied to
     `current_graphics_descriptor_sets_bound_up_to_date_` (`...command_processor.cpp:3886-3896`). At the pin
     this is probably harmless because texture descriptor sets are rewritten and rebound on every draw
     ("TODO reuse", `:6561-6570`); it becomes essential after `b20cd66b` (dev-only), so any backport of
     `b20cd66b` must bring it.
  6. Vulkan presenter: `size()==1 || [0]==UNDEFINED` instead of `&&` when picking the swapchain format
     (`bd833a2:src/ui/vulkan/vulkan_presenter.cpp:1235`) — on a surface reporting a single format, the pin
     ignores it and picks its own 8888 default (mac relevance: MoltenVK reports several formats, so probably
     not hit).
* Backport: each item is a one-line change; trivial to port onto the pin paths.

### 1.5 `eb9d301e` + `ae083216` — CPU shader interpreter used by our forced unclipped-draw estimation (B2/B3)
* `eb9d301e` 2026-12-06 "fix(gpu): fix packed vertex fetches and the loop stack in the shader interpreter
  (#725)", first tag **v0.14.0**; `ae083216` 2026-10-10 "fix(gpu): fix D3D12 pipeline threads, cache
  insertion and render target depth", first tag **v0.11.0**.
* Mechanism (ESTABLISHED): `ShaderInterpreter` runs the guest vertex shader on the CPU to estimate the
  extent of unclipped draws when `execute_unclipped_draw_vs_on_cpu` is true — **our app forces it true**. At
  the pin (a) packed unsigned vertex formats (8_8_8_8, 2_10_10_10, 10_11_11, 11_11_10, 16_16...) are read
  without shifting by the component offset, so every component after the first is wrong
  (`bd833a2:src/graphics/pipeline/shader/interpreter.cpp:1110`), and `packed_offsets[0]` is uninitialised
  (`:970`); (b) `loop_start` increments the depth before the bound check and `GetLoopAddress` indexes
  `loop_constants[depth]` instead of `[depth-1]` (`interpreter.h:82-87`), so aL-relative addressing is wrong
  in every loop; (c) `ae083216`: the constant-operand absolute modifier of scalar ops with 2 operands was
  computed into unused locals.
* Consequence (HYPOTHESIS): a wrong CPU-estimated extent makes the render-target cache claim too much or
  too little EDRAM for unclipped (often full-screen / post-process) draws, which changes ownership
  transfers and what survives in EDRAM (BUILDING.md already records that the opposite estimation wiped the
  screen). This is only a lead; it needs a draw whose VS reads packed formats or uses loops.
* `d0f5fccd` (v0.12.0) made `execute_unclipped_draw_vs_on_cpu` default true upstream; nothing to backport
  for us (already forced).
* Backport: easy (local to `interpreter.{cpp,h}`).

### 1.6 `02f0093e` — SPIR-V loop with count 0 corrupts the loop stacks (B3)
* 2026-12-04, "fix(gpu): skip a SPIR-V loop with a count of 0 before pushing its loop stacks", first tag
  **v0.14.0**. File: `spirv_translator.cpp` (`ProcessLoopStartInstruction`).
* Mechanism (ESTABLISHED): the pin stores the pushed loop-count and aL stacks *before* the "count == 0 ->
  skip" branch (`bd833a2:src/graphics/pipeline/shader/spirv_translator.cpp:1371,1394` then `:1397-1423`), so a
  skipped loop leaves a pushed entry: subsequent loops and aL-relative register/constant accesses in the same
  shader use the wrong level. Vulkan only (DXBC is separate).
* Consequence (HYPOTHESIS): pixel shaders of blur / depth-of-field / bloom kernels typically loop over taps
  with counts from constants; a zero-trip loop earlier in such a shader would mis-address later taps.
* Backport: trivial (move two stores after the branch).

### 1.7 `f504ff6d` — bound relative register/constant indices; vector OpSelect conditions (B3, mac)
* 2026-12-04, "fix(gpu): bound relative register and constant indices in SPIR-V (#732)", **v0.14.0**.
  Out-of-range `a0`/`aL`-relative register or float-constant reads now return 0 (registers masked to 128,
  stores past the count go to a spare slot) instead of an out-of-bounds SPIR-V access (undefined: garbage or
  driver-dependent); also smears scalar conditions of `OpSelect` on vectors in the rectangle-list VS path and
  `EndianSwap128Uint4` (scalar condition with vector operands is only valid from SPIR-V 1.4; the pin can
  generate SPIR-V 1.0/1.3 on older drivers, `bd833a2:src/graphics/vulkan/pipeline_cache.cpp:1840-1848`).
  Present at pin: yes (`spirv_translator.cpp:512`, `:1057`, `:1087`). Consequence (HYPOTHESIS):
  driver-dependent garbage in shaders that index out of range. The rectangle-list *VS loop* path is the one
  MoltenVK uses (no geometry shaders) — mac relevance. Backport: easy-medium (several hunks, no dependency).

### 1.8 `67348278` — SPIR-V system constants not laid out per std140 (B2/B3 driver-dependent, mac)
* 2026-12-04, "fix(gpu): align the SPIR-V system constants for the standard uniform layout (#733)",
  **v0.14.0**. Adds `alignas(16)` to `user_clip_planes` and `texture_swizzled_signs`.
* ESTABLISHED (offsets computed by compiling the pin's struct): `user_clip_planes` at 28,
  `ndc_scale` (vec3) at 124, `ndc_offset` (vec3) at 140, `point_constant_diameter` (vec2) at 156,
  `point_screen_diameter_to_ndc_radius` (vec2) at 164 — all violate std140 base alignment; the SPIR-V
  `Offset` decorations are generated from `offsetof` (`bd833a2:src/graphics/pipeline/shader/spirv_translator.cpp:260-295`),
  so the module itself declares illegal offsets. Everything from `texture_swizzled_signs` (176) on is aligned.
* Consequence (HYPOTHESIS): drivers that honour explicit `Offset` (Mesa, NVIDIA appear to — the game renders
  at all) read correct values; a translator that re-packs (SPIRV-Cross for MoltenVK) or a strict driver could
  read wrong `ndc_scale/ndc_offset` (including Z, i.e. depth) or point sizes. Most likely a **macOS** risk,
  not a Linux one.
* Backport: trivial (two `alignas`), but it shifts the struct: the C++ writer uses the same struct, so no
  other change needed.

### 1.9 `f05a1259` (+ `e1d16b60`) — filtered sampling between stacked layers (B3)
* `f05a1259` 2026-11-21 "fix(gpu): blend stacked texture layers from the first layer in the Vulkan
  translator", **v0.12.0**: `sign_result = sign_result + lerp_difference` -> `lerp_first + lerp_difference`
  in `SampleTexture` (pin: `bd833a2:src/graphics/pipeline/shader/spirv_translator_fetch.cpp:2203-2209`,
  used at `:1790-1797`). So linear filtering across layers of a stacked (array) texture returned
  `2*second - first`-like extrapolation instead of a lerp. Present at pin: yes. Vulkan only.
* `e1d16b60` 2026-11-25 "return the border color for stacked texture layers outside the stack", **v0.12.0**,
  restructures the same code (both translators) — depends on `f05a1259`.
* Consequence (HYPOTHESIS): wrong colours from array/stacked textures with Z filtering (volume-like LUTs,
  animated texture stacks). Backport: `f05a1259` trivial; `e1d16b60` medium.

### 1.10 `36cd208e` — texture kept "up to date" over CPU-invalidated pages (B3)
* 2026-11-21 "fix(gpu): keep a texture outdated when the CPU writes it before it is watched", **v0.12.0**.
  `TextureCache::Texture::UpdateAndWatch` cleared `base_outdated_/mips_outdated_` and installed the watch
  without checking that shared memory still held valid data; adds `SharedMemory::IsRangeValid`.
  Present at pin: yes (`bd833a2:src/graphics/pipeline/texture/cache.cpp:692-698`). HYPOTHESIS: a texture
  the CPU rewrote between upload and watch keeps showing old contents (stale render-to-texture or dynamic
  textures). Backport: easy (needs the small `IsRangeValid` helper; pin lacks the watch_lock parameter, adapt).

### 1.11 `902c0a44` — Vulkan dynamic rendering: a draw re-used the ownership-transfer rendering scope (B2, weak)
* 2026-11-26, "fix(gpu): start a new Vulkan pass for a draw after an ownership transfer", **v0.12.0**.
* ESTABLISHED: with `vulkan_dynamic_rendering` (default on), the pin's draw entry returns early when
  `in_render_pass_ && current_framebuffer_ == framebuffer` (`bd833a2:src/graphics/vulkan/command_processor.cpp:3098-3102`),
  and the transfer entry does the same (`:3172-3176`), although a transfer scope attaches only the transfer
  destination (one colour or depth+stencil, `:3189-3233`). The fix tracks the transfer destination view.
* My reading: transfer framebuffers are keyed separately (colour transfers use
  `color_rts_use_transfer_formats=1`, `render_target_cache.cpp:4812-4830`), so a collision seems possible
  mainly for depth-only keys; impact therefore looks limited. Listed because a draw executing inside a scope
  that lacks its depth attachment would draw without depth testing. HYPOTHESIS, low confidence.
* Backport: trivial (one member, three assignments).

### 1.12 `11539bc1` — skip render targets for draws whose depth test never passes (B2/B3, EDRAM ownership)
* 2026-10-15, "Closes #508", **v0.11.0**. New `draw_state::IsRasterizationDone` (z_enable && zfunc==NEVER &&
  !stencil, no memexporting PS): the draw no longer binds RTs (so it no longer changes EDRAM ownership or
  triggers transfers). Present at pin: the NEVER test is absent (only `IsRasterizationPotentiallyDone`).
  HYPOTHESIS: if the title issues such draws (e.g. for queries), at the pin they move EDRAM ownership around
  and can trigger lossy transfers. Backport: easy.

### 1.13 Blend: `50659196` (both paths) and `551f550d` (D3D12)
* `50659196` 2026-12-06 "apply the blend factors to MIN and MAX on FSI and host render targets", **v0.14.0**:
  Xenos applies factors to MIN/MAX, host APIs ignore them. Host-RT fix: when RT0 uses MIN/MAX with
  SRC_ALPHA/ONE, the PS pre-multiplies by source alpha (new `Modification` bits, `kVersion` 13->14,
  `draw_state::GetMinMaxSourceAlphaPremultiply`); FSI fix: factors applied before MIN/MAX. Present at pin:
  yes. Relevance: only for MIN/MAX blends (HYPOTHESIS: some particle/glow effects). Backport: medium
  (touches the pixel-shader modification key; pin translator/pipeline-cache naming differs).
* `551f550d` constant alpha on D3D12 host RTs — D3D12 only (Windows reference).

### 1.14 Other shader-translation fixes present at the pin (lower relevance)
* `bc57536e` (v0.14.0) kill instructions now return 1/0 (pin returns 0 always) — matters if the result is used.
* `5888ccfc` (v0.14.0) vertex fetch words beyond the fetch constant's size read 0 (Vulkan); `c7a1a0ab` DXBC twin.
* `79f3f993` (v0.13.0) integer `num_format` textures scaled back to guest integer range (port of Xenia Canary
  d119505289; adds `kSystemConstantTextureIntegerScaleBits`, `FormatInfo::component_bits`) — medium-hard
  backport (system-constant layout + texture cache + both translators).
* `189b0f1d` (v0.13.0) transcendental results rounded to 21 mantissa bits (precision parity).
* `b5186e29` (v0.14.0) undefined fetch opcode = invalid ucode.
* `7226fa5f` (v0.12.0) Vulkan stencil-bit transfer from a depth source discards by stencil.
* `8f838214` (v0.11.0) Vulkan tessellation system constants; `c1e1eb3c` (v0.12.0) tessellated strips/fans.
* FSI-only (not our default path): `d6138745`, `5e9b5c3a`, `ad758465` (v0.14.0), `9081b98d` (dev, perf).
* D3D12-only: `6661ef6b`, `551f550d`, `0d5178cc`, `55b0e8cc`, `c7a1a0ab`, `3c435833` (ROV perf), `0e2b759a`.

### 1.15 Presenter / swapchain / pacing
* `18e45819` (v0.13.0): one present semaphore per swapchain image and `vkQueueWaitIdle` before retiring a
  swapchain — the pin reuses a per-submission semaphore (validation hazard; matters for MoltenVK resize/
  fullscreen). Medium backport (presenter is in `src/ui/vulkan/vulkan_presenter.cpp` at the pin; our patches
  0006/0007 touch neighbouring presenter/imgui code).
* `52b37d0c` (v0.12.0): with vsync on, prefer MAILBOX then IMMEDIATE over FIFO so presentation does not block
  the GPU queue (pacing; interacts with our patches 0004/0006 vblank/frame limit).
* `f52b398e` (v0.11.0): swapchain effect pipeline rebuilt every frame (format not stored) at the pin; also
  RenderDoc attach-only. `b0e4e2e7` present_aspect (feature). `0ea9f3b8` fence waits in chunks.
  `62b2c3f9` gpu.vblank_rate (overlaps patch 0004).
* No commit in range changes the guest-output gamma, the bilinear/FSR/CAS present effects or a
  post-processing stage of the presenter (ESTABLISHED by pickaxe on PWL/gamma and by the presenter log).

### 1.16 Command processor threading (not visual; cross-reference for others)
* `3ed27f37` (v0.11.0): at the pin `pending_fns_` (std::queue) is pushed from other threads and popped by the
  CP thread without a lock; ring-buffer setup and read-pointer write-back are written from the caller thread;
  shutdown order CP vs vsync thread. `b61e88cc`, `bc845798` (v0.11.0/v0.12.0) refine it. `c0070f84` atomics for
  GPU completion words. These are data races at the pin (ESTABLISHED) — not obviously related to BUG-007's
  read of 0x4, mentioned only for completeness.

## 2. Our two backports

* **71275d34** (patch 0009) "fix(gpu): use fetch_constant_word_3 for the exponent bias", 2026-10-15,
  first tag **v0.11.0** (contained in v0.11.0, v0.12.0, v0.13.0, v0.13.1, v0.14.0). Later commits touching
  the same code: none change it (`-G fetch_constant_word_3` hits only 71275d34 itself and an earlier rename);
  `79f3f993` inserts the integer-scale block immediately before the `result_exponent_bias` computation
  (context conflict only, if both are ported). Our patch matches upstream's change (word 3, bits 13..18).
* **cf75b896** (patch 0010) "fix(gpu): request the shared memory range when a vertex fetch goes out of
  sync", 2026-10-15, first tag **v0.11.0**. Later: `695e8878` (dev-only, 2026-12-12, perf) rewrites the same
  loop into `GatherVertexFetchRanges` + one `RequestRanges` call per draw and skips the shared-memory lock when
  all pages are valid; it keeps cf75b896's semantics (no address/size short-cut). `e3ad982a` (v0.12.0, perf)
  adds a single-range request path. No later commit reverts cf75b896.

## 3. MoltenVK / macOS / portability

* At the pin, portability-subset handling already exists (ESTABLISHED): `KHR_portability_subset` feature
  query (`bd833a2:src/ui/vulkan/vulkan_device.cpp:172-177, 311-355, 679-685`), `vulkan_require_geometry_shader`
  and `vulkan_require_fill_mode_non_solid` default to `!REX_PLATFORM_MAC` (`:33-39`), shader-side swizzle when
  `imageViewFormatSwizzle` is missing (`texture_swizzles` system constant), B4G4R4A4 expansion and sampler
  limits for MoltenVK (`vulkan/texture_cache.cpp:2408, 3152`), separateStencilMaskRef fallback
  (`vulkan/command_processor.cpp:5801`), and the rectangle-list VS loop that avoids `gl_PerVertex` arrays
  SPIRV-Cross rejects (`spirv_translator.cpp:517-526`).
* Upstream in range is mostly packaging: `64305994` (v0.11.0, Vulkan/VMA/loader/MoltenVK from the LunarG SDK
  instead of submodules), `de7bcc04` (v0.12.0, Vulkan-Headers/VMA back as submodules), `5f06b92f`
  (v0.12.0 CI), `26f9a5cf`, `bb768224` (v0.13.0, install MoltenVK and the loader in the macOS package),
  `8dc22742` (v0.13.1, select the MoltenVK dylib), `48ab1733` (v0.11.0, AppleClang 17, macOS 13.3 deployment
  target), `df45fc20`, `725e176e` (v0.11.0, POSIX core/tests build on macOS), `29512765` (v0.13.0, test
  only: shared memory with **16 KiB host pages** — `page_size_log2_` comes from the host page size at the pin
  too, `bd833a2:src/graphics/shared_memory.cpp:26`, so on Apple Silicon each upload/watch granule is 16 KiB).
* GPU-code fixes with a specific macOS angle: `67348278` (std140 offsets), `f504ff6d` (vector OpSelect,
  OOB indices; rectangle-list VS path), `18e45819` (present semaphores), `30eaa073` item 6 (swapchain format).
* No upstream commit in range adds a new MoltenVK/Metal feature fallback in the Vulkan device code
  (vulkan_device/instance/provider history contains only refactors, settings migration and logging).

## 4. Pure refactors / moves (no behaviour change found, but large and conflict-heavy)

`70e34cc1` (Xenos description -> rex::xenos), `cdd4afb9` (src/graphics -> src/gpu/xenos, register table split),
`1481965a` (library split per host API), `23e79f9d` (headers), `36624ca1` (rex types), `4ac26c09`, `653e7172`,
`fa241bfc`, `a24434a2`, `92d46161` (renames), `d61deac4`, `85e607f3` (clang-tidy), `72f6f986` (enum sizing,
explicit conversions — checked `xenos::Endian` stays u32), `878765e9`, `efcd130d`, `0cedc9b8`, `d05d8c06`
(`round_up` split into `round_up`/`round_up_nonzero`, call sites converted, behaviour kept), `24f61a97`,
`3906b753`, `91986995` (docs), `6bcd7f05`, `71d87f88` (cvars -> `REX_SETTING` settings owners; checked its
Vulkan pipeline-cache hunks: settings access only; setting defaults compared with the pin: unchanged except
`execute_unclipped_draw_vs_on_cpu` via `d0f5fccd`), `adcfb164`, `67d67343` (UI moves), `f1ac0c9d`,
`6da0681b` (logging). Perf-only: `ecf56926`, `33b6c1c2`, `e3ad982a`, `b4dde823`, `695e8878`, `84f1c449`,
`a76ac54c` (also contains two race fixes on the async placeholder pipeline flag), `b20cd66b`, `9081b98d`,
`3c435833`, `71a2d5c3`.

## 5. Backport difficulty onto bd833a2 (paths/names differ everywhere: `src/graphics/...`, `SpirvShaderTranslator`, `type_float4_`, `uint32_t`, `REXCVAR_GET`)

| commit | size | dependency on prior refactors | estimate |
|---|---|---|---|
| 87bf97d2 | 1 line x2 | none | trivial |
| 02f0093e | ~6 lines | none | trivial |
| f05a1259 | 1 line | none | trivial |
| 67348278 | 2 `alignas` | none | trivial |
| 902c0a44 | ~8 lines | none | trivial |
| 30eaa073 items 1-6 | 1 line each | none | trivial |
| eb9d301e | ~20 lines | none | easy |
| 11539bc1 | ~40 lines | none (add helper to `util/draw.cpp`) | easy |
| 469b8c82 | ~60 lines | none (`util/draw.cpp`, `draw.h` type change) | easy-medium |
| 36cd208e | ~40 lines | `WatchMemoryRange` signature differs (watch_lock param) | easy-medium |
| c760562e | C++ ~20 lines + 11 generated SPIR-V headers | headers must be copied byte-for-byte; check resolve constant layout unchanged | medium |
| f504ff6d | ~80 lines | `HasRegisterDynamicAddressing`, `GetConstantRegisterMap` exist at pin | medium |
| 50659196 | ~250 lines | Modification bitfield + pipeline cache; FSI part optional | medium |
| e1d16b60 | ~140 lines | needs f05a1259 | medium |
| 18e45819 | ~50 lines | presenter at `src/ui/vulkan`; near patches 0006/0007 | medium |
| 79f3f993 | ~250 lines | system constants, FormatInfo, texture cache bindings | medium-hard |
| 695e8878, b20cd66b, a76ac54c, 84f1c449 | large | depend on the whole Dec. refactor stack | hard / not advised |

## 6. What upstream does NOT contain (relevant negatives)

* No commit in range changes Vulkan host-RT depth state (depthTestEnable/WriteEnable/CompareOp, depth clamp,
  depth bias, early-Z) or the colour write mask / blend-enable logic except `50659196` (MIN/MAX) and
  `11539bc1` (NEVER) — ESTABLISHED by pickaxe. So if BUG-002 is a depth-state translation defect in our build,
  upstream has not (visibly) fixed it; the upstream candidates for BUG-002 are indirect (EDRAM ownership/
  transfers: `30eaa073` item 1, `902c0a44`, `11539bc1`; extent estimation: `eb9d301e`; driver-dependent
  constants: `67348278`).
* No commit touches point-sprite expansion, rectangle/quad-list conversion logic (besides `f504ff6d`'s select
  fix), half-pixel offset, LOD bias, anisotropy, mip selection or resolution-scale resolve maths (besides the
  regenerated `_scaled` resolve shaders in `c760562e` and `469b8c82`'s viewport scale).
* No depth-of-field / post-processing specific code exists in the SDK (post-processing is the title's shaders);
  BUG-003 leads in upstream are therefore all in the emulation of EDRAM/resolve/transfer/sampling.

## 7. Full table of GPU-side commits, grouped by first containing tag

Class legend: FIX-VK (Vulkan), FIX-D3D12, FIX-shared (both backends / common code), FIX-FSI, FIX-interp
(CPU shader interpreter), FIX-CP (command processor), refactor/move, perf, build-mac, feat, docs, test.
"files,+,-" is `git show --shortstat`. Bold notes are the ones detailed above.

### First contained in v0.11.0 (89 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| 646ab239 | 2026-09-28 | feat(core): add the module loader and load the Xenos GPU plugin through rex::Init | 44, 2121, 407 | feat | module loader |
| 6bcd7f05 | 2026-09-29 | feat(core): add the cvar registry and register Config structs through rex::Init | 177, 4650, 3921 | refactor | cvar registry |
| 2a85be41 | 2026-09-30 | feat!: split rexcore.dll out of rexruntime | 107, 7837, 4784 | refactor |  |
| 2f54d4c0 | 2026-09-30 | feat(ui): add a console model with saved history, completion help and undocking | 18, 1666, 453 | feat-ui |  |
| 70e34cc1 | 2026-09-30 | refactor(gpu): move the Xenos description into rex::xenos | 64, 4490, 4516 | refactor/move | Xenos description -> rex::xenos |
| 71851734 | 2026-09-30 | feat!: replace ReXApp with rex::App and TitleApp and fix shutdown and relaunch | 224, 6696, 2911 | refactor |  |
| a027590e | 2026-09-30 | refactor: merge the root and platform namespaces and rename the profiling macros | 183, 841, 882 | refactor |  |
| ae240769 | 2026-09-30 | feat(filesystem)!: move the filesystem into rexfilesystem.dll and switch the kernel to it | 145, 5475, 6164 | refactor-fs |  |
| b726cdd1 | 2026-09-30 | refactor!: remove the leftover JIT code, the save state code and the bump allocator | 51, 1753 | refactor |  |
| f1ac0c9d | 2026-09-30 | feat(log)!: replace spdlog with the core logger | 232, 6120, 5155 | refactor-log |  |
| 1f2fabaf | 2026-10-01 | refactor(mmio)!: classify MMIO at recompile time and remove the runtime MMIO handler | 35, 2490, 1184 | refactor | MMIO |
| 506e6a41 | 2026-10-01 | feat(core): report crashes from core for every kind of fault | 23, 1374, 136 | feat-core |  |
| a07615e0 | 2026-10-01 | refactor(kernel)!: replace the XObject classes with a handle table and KernelThread | 122, 7037, 4642 | refactor |  |
| b75ca552 | 2026-10-01 | refactor(runtime)!: replace KernelState with runtime interfaces owned by Runtime | 296, 7346, 6064 | refactor |  |
| 772e7fd3 | 2026-10-03 | refactor: move audio and input into the rex-apu and rex-hid modules | 134, 6877, 4414 | refactor |  |
| cdd4afb9 | 2026-10-03 | refactor(gpu): split the register table and host code into separate modules | 463, 5616, 6626 | refactor/move | register table/host split (src/graphics -> src/gpu/xenos) |
| 83fe5039 | 2026-10-04 | feat(gpu): add a null GPU to the runtime and a null host path to rex-gpu-xenos | 22, 562, 30 | feat | null GPU |
| b2363014 | 2026-10-04 | refactor(core): return Result from lookups and use be_ aliases | 58, 578, 403 | refactor |  |
| a795de17 | 2026-10-05 | build: use dashes in SDK binary names and pick the GPU host API at runtime | 97, 638, 11753 | build | GPU host API at runtime |
| 104a7052 | 2026-10-06 | refactor(core): export only marked symbols and rewrite the timer queue | 139, 757, 3903 | refactor |  |
| 67d67343 | 2026-10-06 | refactor(ui): move the window and overlays into rex-ui-sdl3 and add key chords | 141, 7733, 3117 | refactor-ui |  |
| 5b679377 | 2026-10-07 | refactor: replace fmt with std::format | 73, 331, 586 | refactor |  |
| 77bbb7d3 | 2026-10-07 | fix(ppc): shift vsl lanes by a runtime count on every architecture | 2, 3, 2 | codegen |  |
| d61deac4 | 2026-10-07 | refactor: apply the clang-tidy modernize checks | 679, 9463, 9049 | refactor |  |
| 24f61a97 | 2026-10-09 | docs: add the copyright block and Doxygen documentation to every file | 777, 21854, 115677 | docs |  |
| 36624ca1 | 2026-10-09 | refactor: use rex types in place of std types | 435, 12656, 12990 | refactor |  |
| 3ed27f37 | 2026-10-09 | fix(gpu): fix command processor and vsync threading, type 0 headers and Linux builds | 17, 209, 159 | FIX-CP | pending_fns_ queue race, vsync/CP shutdown order, type-0 one_reg |
| 426f7a4d | 2026-10-09 | refactor: remove unused code, shader bytecode and vendored sources | 29, 12001 | refactor | remove unused shader bytecode |
| 9553afc1 | 2026-10-09 | build: compile with warnings as errors and remove the MSVC only branches | 112, 560, 771 | build |  |
| c0070f84 | 2026-10-09 | fix: use atomics for overlapped results, spinlock owners and GPU completion words | 13, 190, 75 | FIX-atomics | GPU completion words atomics |
| e64978c0 | 2026-10-09 | fix(core): initialize missing fields and compare RtlCompareStringN lengths | 59, 332, 219 | FIX-misc | init fields |
| f03efd19 | 2026-10-09 | feat(gpu): dump translated SPIR-V when dump_shaders is set | 4, 39 | feat | dump SPIR-V |
| 157be0e7 | 2026-10-10 | fix(core): build with libc++ | 59, 634, 140 | build | libc++ |
| 4bbe7ef0 | 2026-10-10 | fix: handle every ignored result and failed object lookup | 92, 658, 370 | FIX-misc | ignored results |
| 4c26323f | 2026-10-10 | fix(runtime): stop freeing guest APCs after they are delivered | 18, 126, 89 | kernel |  |
| 5e0f4e59 | 2026-10-10 | fix: stop assertions, logging and teardown from throwing and report main exceptions | 140, 1841, 1270 | FIX-misc |  |
| 72f6f986 | 2026-10-10 | refactor: size enums to their range and make every conversion explicit | 465, 2579, 1924 | refactor | enum sizing (risk: explicit conversions) |
| ae083216 | 2026-10-10 | fix(gpu): fix D3D12 pipeline threads, cache insertion and render target depth | 16, 243, 63 | FIX-shared | TextureInfo ==/hash over padding; prim-cache commit order; interpreter abs const; D3D12 RT ptr |
| df45fc20 | 2026-10-10 | fix: build and run the SDK and its unit tests on macOS | 19, 207, 107 | build-mac | SDK + tests on macOS |
| 653e7172 | 2026-10-11 | refactor: rename value builders, kernel object names and macros | 467, 5934, 5703 | refactor |  |
| 878765e9 | 2026-10-11 | refactor: check the size of every guest layout struct at compile time | 33, 875, 832 | refactor |  |
| 94eb89dc | 2026-10-11 | refactor(kernel): make the kernel object functions methods of their objects | 68, 1105, 1345 | refactor |  |
| 0d5178cc | 2026-10-14 | fix(gpu): write the SV_SampleIndex semantic for sample rate memexport pixel shaders | 1, 1, 1 | FIX-D3D12 | SV_SampleIndex memexport |
| 4ac26c09 | 2026-10-14 | refactor: rename methods, accessors, constants, enumerators and hiding parameters | 724, 20817, 20644 | refactor | rename |
| 11539bc1 | 2026-10-15 | fix(gpu): skip render targets for draws whose depth test never passes | 9, 176, 6 | FIX-VK+D3D12 | B2 skip RTs for depth NEVER draws (EDRAM ownership) |
| 4677f75c | 2026-10-15 | refactor(core): use SIMDe for SIMD on every architecture | 10, 668, 592 | refactor | SIMDe |
| 71275d34 | 2026-10-15 | fix(gpu): use fetch_constant_word_3 for the exponent bias | 1, 14, 1 | FIX-VK | = patch 0009 (exp bias word 3) |
| 8f838214 | 2026-10-15 | fix(gpu): bind the Vulkan tessellation system constants correctly | 6, 338, 196 | FIX-VK | tessellation system constants |
| cf75b896 | 2026-10-15 | fix(gpu): request the shared memory range when a vertex fetch goes out of sync | 4, 8, 38 | FIX-VK+D3D12 | = patch 0010 |
| f52b398e | 2026-10-15 | fix(gpu): attach to RenderDoc only if loaded and build the paint pipeline once per format | 6, 52, 1 | FIX-presenter | paint pipeline rebuilt every frame; RenderDoc attach |
| 1481965a | 2026-10-16 | refactor(build): rename SDK libraries and split the Xenos module per host API | 116, 1519, 777 | refactor/build | split Xenos module per host API |
| 1f58bea5 | 2026-10-16 | feat(kernel): use ExCrypt for the XeCrypt exports and remove the vendored crypto sources | 60, 5056, 6046 | kernel |  |
| 23e79f9d | 2026-10-16 | refactor: reorganize the public headers by what they own | 527, 4050, 3459 | refactor | headers |
| 725e176e | 2026-10-16 | fix(build): build the POSIX core and the unit tests on macOS | 7, 15, 7 | build-mac | POSIX core on macOS |
| 0cedc9b8 | 2026-10-17 | refactor: reuse shared helpers instead of local copies | 103, 1178, 1404 | refactor |  |
| 3afb0458 | 2026-10-17 | fix(core): report failed host file writes and keep invalid UTF-8 and UTF-16 bytes | 9, 271, 36 | FIX-core |  |
| d05d8c06 | 2026-10-17 | fix(core): keep round_up of 0 at 0 and add round_up_nonzero | 22, 123, 87 | refactor | round_up split; behaviour preserved |
| ddcb8c7f | 2026-10-17 | refactor: rename the XMA packet, known function, interface and xcontent headers by contents | 192, 776, 1112 | refactor |  |
| d7b6c784 | 2026-10-18 | build(cmake): format and lint the SDK CMake files and pin the tool versions | 50, 2696, 2162 | build |  |
| efcd130d | 2026-10-18 | refactor: use named casts and make moves and key reads noexcept | 96, 946, 852 | refactor |  |
| 30eaa073 | 2026-10-19 | fix(gpu): fix D3D12 bindless samplers, depth handling and tiled addresses | 12, 96, 15 | FIX-VK+shared | **B2/B3** IsOwnedBy host-depth check never true; prim-cache invalidation; 3D tiled lower bound; scratch masks swapped; descriptor-set mask; swapchain format pick; present at pin |
| 3906b753 | 2026-10-19 | docs: document the public declarations with Doxygen | 469, 2393, 2280 | docs |  |
| fa241bfc | 2026-10-19 | refactor: rename misleading public names | 626, 8984, 8904 | refactor | rename |
| 91986995 | 2026-10-23 | docs: document the remaining public members with Doxygen | 78, 1403, 590 | docs |  |
| c2c9526d | 2026-10-23 | feat(core): share one unwind between App and rex::Shutdown and add IsTitleLaunched | 12, 159, 23 | feat-core |  |
| 088cf07f | 2026-10-24 | feat(memory): add the host allocator and allocation profiling | 42, 1596, 51 | feat-mem |  |
| 48bc75b5 | 2026-10-24 | fix(modules): order the module requirements and disconnect a failed GPU module | 11, 165, 13 | FIX-modules |  |
| db68c546 | 2026-10-24 | refactor(runtime): move the status types into xstatus.h | 87, 235, 193 | refactor |  |
| 0f56cc33 | 2026-10-25 | fix(codegen): format the disassembled operands by their text length | 6, 80, 17 | codegen |  |
| 98eb5e3a | 2026-10-25 | build: clean up the SDK CMake files | 18, 279, 599 | build |  |
| ecf56926 | 2026-10-25 | perf: wait for work instead of spinning in the Xenos workers and the null GPU | 4, 58, 15 | perf | wait instead of spin (Xenos workers) |
| 71d87f88 | 2026-11-02 | feat(gpu): add the graphics system and the Xenos drivers | 244, 10518, 11751 | refactor/move | graphics system + Xenos drivers; settings migration (cvars -> REX_SETTING); no depth/blend semantic change seen |
| adcfb164 | 2026-11-03 | feat(ui): add the UI system and the SDL3 UI driver | 129, 6852, 10343 | feat-ui | UI system/SDL3 (moves) |
| 22023c3c | 2026-11-04 | build: give every library a precompiled header and verify the public headers | 42, 255, 150 | build |  |
| 6da0681b | 2026-11-04 | refactor(log): write the log through spdlog and give each category its own macros | 201, 3657, 3277 | refactor-log |  |
| a24434a2 | 2026-11-04 | refactor: rename misleading names in the public API | 505, 1912, 1802 | refactor | rename |
| aef9457d | 2026-11-05 | feat(ui): add table, nav and rounding slots to the style | 3, 100 | feat-ui |  |
| ced53775 | 2026-11-06 | test(gpu): bound the frame limit from above | 1, 8, 1 | test | frame limit |
| 48ab1733 | 2026-11-07 | build: require AppleClang 17 and default the macOS deployment target to 13.3 | 1, 6, 2 | build-mac | AppleClang 17, macOS 13.3 |
| 5d9f974f | 2026-11-07 | ci: install the LunarG Vulkan SDK, use Visual Studio Clang and Ubuntu 24.04, run macOS by hand | 4, 58, 73 | ci | LunarG SDK |
| 60f6d145 | 2026-11-07 | refactor(base): move NativeWindow, IOverlayRenderer, IUIThread and AppInfo into rexbase | 31, 34, 34 | refactor |  |
| 64305994 | 2026-11-07 | build: take Vulkan, VMA, the loader and MoltenVK from the Vulkan SDK | 15, 42, 291 | build-mac | Vulkan/VMA/loader/MoltenVK from Vulkan SDK |
| 7147dd4b | 2026-11-07 | ci: build macOS on release tags and leave it out of the nightly | 3, 8, 2 | ci-mac |  |
| b61e88cc | 2026-11-07 | fix(gpu): queue ring buffer setup without waiting for the command processor | 3, 139, 3 | FIX-CP | ring buffer setup queued |
| e15f4d2b | 2026-11-07 | refactor(base): move the input key vocabulary into rexbase as rex::VirtualKey and friends | 46, 547, 562 | refactor |  |
| 85e607f3 | 2026-11-08 | fix: clear the clang-tidy findings | 107, 490, 373 | refactor | clang-tidy |
| 351bc94d | 2026-11-11 | build: set a project up with find_package and rexglue_project | 32, 296, 294 | build |  |
| cf76aa0a | 2026-11-11 | fix(build): build the Linux packages against libstdc++ 13 and install libraries to lib | 22, 326, 21 | build | Linux packages |
| 6757b29b | 2026-11-14 | fix(base): load modules on their interface versions and raise the interfaces that changed | 24, 308, 148 | refactor | interface versions |

### First contained in v0.12.0 (23 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| de7bcc04 | 2026-11-13 | build: pin the Vulkan headers and VMA as submodules | 10, 38, 66 | build | Vulkan headers/VMA submodules |
| 5f06b92f | 2026-11-14 | fix: add Vulkan VMA component for mac | 1, 5, 1 | build-mac | VMA component CI |
| 115171b4 | 2026-11-15 | docs: update docs for consistency across site and code | 47, 553, 497 | docs |  |
| 92d46161 | 2026-11-15 | refactor(base): rename SettingLife to SettingMode | 32, 394, 392 | refactor | rename |
| 8ba401c0 | 2026-11-18 | fix(settings): give settings a thread model with batches, group watches and a fair change call | 26, 2300, 291 | refactor-settings | settings threading (gpu settings touched) |
| b25227b5 | 2026-11-18 | fix(test): fix races and wrong expectations in the gpu ring, logger and clock tests | 3, 16, 7 | test | gpu ring races |
| b4dde823 | 2026-11-20 | perf(gpu): read dump_shaders only for an unanalyzed shader | 4, 83 | perf | dump_shaders read |
| e3ad982a | 2026-11-20 | perf(gpu): request a single shared memory range without a vector | 3, 155, 7 | perf | single range request |
| 0ea9f3b8 | 2026-11-21 | fix(gpu): wait for Vulkan submission fences in chunks | 1, 16, 9 | FIX-VK | wait fences in chunks |
| 36cd208e | 2026-11-21 | fix(gpu): keep a texture outdated when the CPU writes it before it is watched | 4, 88, 10 | FIX-texcache | **B3** texture marked up to date while CPU-written pages invalid; present at pin |
| 7226fa5f | 2026-11-21 | fix(gpu): discard by the source stencil in Vulkan stencil bit transfers | 1, 6 | FIX-VK | stencil-bit transfer from depth source |
| bc845798 | 2026-11-21 | fix(gpu): publish the read pointer as soon as its write back is enabled | 2, 31 | FIX-CP | read pointer publish (start-up) |
| cdc0d042 | 2026-11-21 | fix(gpu): flush shader storage without waiting for another write | 2, 2, 2 | FIX-cache | shader storage flush |
| f05a1259 | 2026-11-21 | fix(gpu): blend stacked texture layers from the first layer in the Vulkan translator | 1, 1, 1 | FIX-VK | **B3** stacked-layer lerp added diff to the wrong operand; present at pin; 1 line |
| 033a8d8d | 2026-11-24 | docs: Xenos Helpers | 2, 17 | docs | Xenos helpers |
| d0f5fccd | 2026-11-25 | fix(gpu): estimate the extent of unclipped draws on the CPU by default | 2, 2, 2 | default | execute_unclipped_draw_vs_on_cpu default true (our app already sets true) |
| e1d16b60 | 2026-11-25 | fix(gpu): return the border color for stacked texture layers outside the stack | 3, 142, 24 | FIX-VK+D3D12 | border color for stacked layers outside stack (needs f05a1259) |
| 52b37d0c | 2026-11-26 | fix(gpu): present without blocking the GPU queue when vsync is on | 4, 17, 7 | FIX-presenter | vsync -> mailbox/immediate instead of FIFO (pacing) |
| 55b0e8cc | 2026-11-26 | fix(gpu): end a D3D12 submission without waiting for async pipeline creation | 2, 7, 5 | FIX-D3D12 | async pipeline at submission end |
| 62b2c3f9 | 2026-11-26 | feat(gpu): add gpu.vblank_rate to set the guest vblank rate | 6, 84, 6 | feat | gpu.vblank_rate |
| 902c0a44 | 2026-11-26 | fix(gpu): start a new Vulkan pass for a draw after an ownership transfer | 2, 14, 2 | FIX-VK | **B2** dynamic rendering: draw reused transfer pass scope; present at pin |
| b0e4e2e7 | 2026-11-26 | feat(gpu): add gpu.xenos.present_aspect to present at another aspect ratio | 8, 240, 79 | feat-presenter | present_aspect |
| c1e1eb3c | 2026-11-26 | fix(gpu): draw tessellated triangle strips and fans as lists | 3, 246, 7 | FIX-prim | tessellated strips/fans as lists |

### First contained in v0.13.0 (21 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| 33b6c1c2 | 2026-11-22 | perf(gpu): write type 0 packets as a register range | 2, 236, 5 | perf-CP | type-0 packets as range |
| 18e45819 | 2026-11-27 | fix(gpu): wait for Vulkan presents before reusing a present semaphore or retiring a swapchain | 3, 33, 15 | FIX-presenter | **mac** per-image present semaphores, wait before swapchain retire |
| 530adab3 | 2026-11-27 | fix(gpu): log an invalid texture fetch constant once, not per draw | 1, 14, 11 | log | log once |
| e6eb9e91 | 2026-11-27 | feat(ui): let added dialogs claim exclusive input and add IsExclusiveInputActive | 11, 115, 9 | feat-ui |  |
| f355a700 | 2026-11-27 | feat(platform): add GetPreferredLocales for the host locales without the UI driver | 23, 403, 27 | feat |  |
| 6661ef6b | 2026-11-28 | fix(gpu): give back faces their own stencil reference on D3D12 | 6, 75, 12 | FIX-D3D12 | back-face stencil ref D3D12 only |
| 6a7c8436 | 2026-11-28 | feat(ui): show messages through the platform box when there is no window | 15, 143, 40 | feat-ui |  |
| 81e184c1 | 2026-11-28 | fix: use the error code overloads of std::filesystem | 17, 252, 55 | FIX-misc | std::filesystem error codes |
| b9211fe9 | 2026-11-28 | fix(gpu): unwatch a destroyed texture under the watch lock | 4, 51, 8 | FIX-texcache | unwatch under lock (race) |
| c472de8b | 2026-11-28 | feat(gpu): let a backend act during a WAIT_REG_MEM memory wait | 2, 33, 13 | feat-CP | backend hook in WAIT_REG_MEM |
| c627174f | 2026-11-28 | perf(base): cache REX_INTERFACE lookups per interface | 12, 219, 7 | perf |  |
| ff0d0b20 | 2026-11-28 | fix(gpu): exempt vkQueueWaitIdle from the member naming check | 1, 1, 1 | lint |  |
| 26f9a5cf | 2026-11-29 | fix(build): install MoltenVK from its target file on macOS | 1, 1, 3 | build-mac | install MoltenVK |
| 29512765 | 2026-11-29 | test(gpu): expect one whole page upload for a 4 KiB range on hosts with 16 KiB pages | 1, 3, 1 | test-mac | 16 KiB host pages in shared memory test |
| bb768224 | 2026-11-29 | fix(build): include the Vulkan loader in the macOS package | 1, 6, 2 | build-mac | package Vulkan loader |
| 189b0f1d | 2026-12-02 | fix(gpu): round transcendental shader results to 21 mantissa bits | 8, 230, 23 | FIX-shared | transcendental rounding to 21 mantissa bits |
| 36f6567f | 2026-12-02 | feat(ui): add a file dialog mode that picks one or more folders (#712) | 2, 5, 2 | feat-ui |  |
| 4e4396fe | 2026-12-02 | fix(gpu): back off between polls of a timed wait instead of sleeping its timeout | 1, 1, 7 | FIX-CP | timed wait polling |
| 56411295 | 2026-12-02 | feat(base): keep shader and pipeline caches under user_root by default | 4, 4, 4 | feat | shader/pipeline caches under user_root |
| 79f3f993 | 2026-12-02 | fix(gpu): scale integer num_format texture fetches to the guest range | 12, 245, 69 | FIX-VK+D3D12 | integer num_format texture fetch scaling (Canary port); adds system constant; medium-hard |
| 600d3211 | 2026-12-03 | chore(base): raise the audio, graphics, input and UI interface versions | 4, 4, 4 | chore | interface versions |

### First contained in v0.13.1 (1 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| 8dc22742 | 2026-12-05 | fix(build): select the MoltenVK dylib on macOS (#723) | 1, 6 | build-mac | select MoltenVK dylib |

### First contained in v0.14.0 (21 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| 02f0093e | 2026-12-04 | fix(gpu): skip a SPIR-V loop with a count of 0 before pushing its loop stacks | 2, 127, 11 | FIX-VK | **B3** zero-count loop pushes loop stacks before skip -> aL/loop count corrupted; present at pin |
| 5888ccfc | 2026-12-04 | fix(gpu): read 0 for vertex fetch words outside the fetch constant's buffer | 2, 93, 28 | FIX-VK | vertex fetch beyond fetch-constant size reads 0 |
| 5e9b5c3a | 2026-12-04 | fix(gpu): begin the fragment shader interlock before the kill check | 2, 110, 5 | FIX-FSI | FSI only |
| 67348278 | 2026-12-04 | fix(gpu): align the SPIR-V system constants for the standard uniform layout (#733) | 2, 81, 2 | FIX-VK | **B2/B3/mac** SPIR-V system constants violate std140 offsets (user_clip_planes@28, ndc_scale@124...) at pin |
| ad758465 | 2026-12-04 | fix(gpu): take guest sample 1 from host sample 3 for 2x MSAA on the fragment shader interlock path | 2, 60, 4 | FIX-FSI | FSI only, 2x MSAA sample mapping |
| bc57536e | 2026-12-04 | fix(gpu): write 1 or 0 as the result of SPIR-V kill instructions | 3, 153, 17 | FIX-VK | kill ops return 1/0 instead of 0; present at pin |
| d6138745 | 2026-12-04 | fix(gpu): merge the interlock sample mask after the alpha test and alpha to coverage | 2, 187, 12 | FIX-FSI | FSI only (not default path) |
| f504ff6d | 2026-12-04 | fix(gpu): bound relative register and constant indices in SPIR-V (#732) | 3, 247, 23 | FIX-VK | B3 relative register/constant index bounds; scalar-cond OpSelect on vectors (rect-list path) |
| 3f9f8433 | 2026-12-06 | chore(gpu): restore a Doxygen block and give the merged GPU tests one tag each | 5, 25, 31 | chore | tests/doc |
| 469b8c82 | 2026-12-06 | fix(gpu): keep the guest viewport at negative window offsets and resolve below 32 bpp to the point's offset (#726) | 3, 158, 28 | FIX-shared | **B3** viewport at negative window offset; resolve <32bpp dest address phase; present at pin |
| 50659196 | 2026-12-06 | fix(gpu): apply the blend factors to MIN and MAX on FSI and host render targets | 10, 275, 111 | FIX-shared | B2/B3 MIN/MAX blend ignored factors (host RT + FSI); present at pin; medium backport |
| 551f550d | 2026-12-06 | fix(gpu): blend with the constant alpha on D3D12 host render targets | 9, 128, 13 | FIX-D3D12 | constant alpha blend D3D12 only |
| 87bf97d2 | 2026-12-06 | fix(gpu): decode gamma when an 8888 render target is transferred to a gamma one (#728) | 2, 2, 2 | FIX-VK+D3D12 | **B3** 8888<->8888_GAMMA RT transfer: gamma encode/decode inverted; present at pin; 1-line backport |
| af8de624 | 2026-12-06 | fix(ui): size the window from the window size setting before the resolution preset and in every window state | 10, 177, 19 | FIX-ui | window size |
| b5186e29 | 2026-12-06 | fix(gpu): treat an undefined fetch opcode as invalid ucode (#727) | 3, 63, 13 | FIX-shared | undefined fetch opcode -> invalid ucode |
| c760562e | 2026-12-06 | fix(gpu): take a 64bpp clear's low half from RB_COLOR_CLEAR_LO, unpack 16_16 EDRAM down to -32 and fix the DXT3A_AS_1_1_1_1 bit order | 15, 14516, 14264 | FIX-VK+D3D12 | **B3** 64bpp clear halves swapped; Vulkan resolve SPIR-V (16_16 unpack, DXT3A_AS_1_1_1_1) regenerated; present at pin |
| c7a1a0ab | 2026-12-06 | fix(gpu): read 0 for vertex fetch words outside the fetch constant's buffer in DXBC | 1, 20, 2 | FIX-D3D12 | DXBC twin of 5888ccfc |
| d830505a | 2026-12-06 | feat(ui): add a monitor's usable area | 4, 72 | feat-ui |  |
| dcfd30d1 | 2026-12-06 | feat(ui): add ApplyWindowSize to size the window from the settings again | 7, 85, 13 | feat-ui |  |
| eb9d301e | 2026-12-06 | fix(gpu): fix packed vertex fetches and the loop stack in the shader interpreter (#725) | 3, 223, 16 | FIX-interp | **B2/B3** CPU shader interpreter: packed vfetch offsets ignored, loop stack off-by-one; used by execute_unclipped_draw_vs_on_cpu=true |
| 47f1115b | 2026-12-07 | docs: update and cleanup docs | 55, 2353, 1397 | docs |  |

### First contained in dev-only (11 commits)

| hash | date | subject | files,+,- | class | note |
|---|---|---|---|---|---|
| 71a2d5c3 | 2026-12-06 | feat(perf): add per frame counter CSV, run limits and GPU timing to the command processors (#736) | 64, 4212, 290 | feat-perf | per-frame counters |
| 17f450d5 | 2026-12-11 | fix(ui): return from DrawOverlays while a title unloads | 10, 257, 27 | FIX-ui |  |
| a7ab7c5a | 2026-12-11 | feat(app): add REX_UI, REX_INPUT, REX_GRAPHICS, REX_AUDIO and REX_FILES | 10, 116, 3 | feat |  |
| 3c435833 | 2026-12-12 | perf(gpu): specialize ROV pixel shaders for the draw's fixed function state (#756) | 22, 1648, 643 | perf-ROV | D3D12 ROV |
| 695e8878 | 2026-12-12 | perf(gpu): skip the shared memory lock when every requested page is valid (#757) | 11, 589, 115 | perf | shared memory lock skip; reworks code of patch 0010 |
| 84f1c449 | 2026-12-12 | perf(gpu): share pipelines across alpha factors and D3D12 depth bias, and translate stored shaders on several threads (#754) | 21, 767, 90 | perf | pipelines shared across alpha factors; stored shaders multi-thread |
| 9081b98d | 2026-12-12 | perf(gpu): specialize FSI pixel shaders for the draw's fixed function state (#755) | 14, 1720, 463 | perf-FSI | FSI specialisation |
| a76ac54c | 2026-12-12 | perf(gpu): end Vulkan submissions without waiting for pipeline creation (#753) | 6, 76, 271 | perf+FIX-VK | async pipeline creation; placeholder flag race fixes |
| b20cd66b | 2026-12-12 | perf(gpu): reuse Vulkan descriptors across draws (#752) | 16, 912, 121 | perf-VK | descriptor reuse (makes 30eaa073 mask essential) |
| fcc64b31 | 2026-12-12 | feat(base): declare a module in its class with rex::Module and the REX_SERVES and REX_NEEDS macros | 54, 501, 607 | refactor | module declaration |
| 0e2b759a | 2026-12-13 | fix(gpu): use local dxgi_output reference in Presenter::DXGIUITickThread (#746) | 1, 1, 1 | FIX-D3D12 | DXGI presenter |
