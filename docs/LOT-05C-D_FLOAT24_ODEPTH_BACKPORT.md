# LOT-05C-D — Patch 0107: the float24 oDepth halving of upstream `aee7113c`, back-ported alone

> **Mandate.** The owner, 2026-12-21: *"Rétroportage ciblé de la correction de profondeur 0107.
> […] Rétroporter uniquement la correction Float24 oDepth du commit amont
> aee7113c6ca18eb981d4b68edfd2b32ba96d6a27, ReXGlue #794. Ne pas importer l'intégralité du commit."*
> Requirements: study the fix's exact dependencies; create 0107 alone; keep the original
> A-candidate reproducible; prepare a distinct A+0107 variant; check that code generation does not
> change; adapt upstream's regression test; check there is no double conversion when the
> experimental setting is already on; check the float24 paths and the other formats; study the
> existing shader caches and whether they must be invalidated; compile and run the synthetic tests;
> compare with the original A-candidate; prepare the local protocol comparing with the setting;
> update the conclusions on 0104, `BUG-002` and `BUG-003`. Delivery: a new branch and a dedicated
> draft PR, an independent review and full CI, a report of results, limits and residual arbitrages.
> *"Aucune fusion. Aucune migration globale du SDK. Aucune donnée privée. Aucune régénération du jeu.
> Aucune clôture d'anomalie."* Recorded in `docs/DECISIONS.md` **F-100**.
>
> **The owner's local context, as reported on 2026-12-21 — NOT verified in the cloud**: *M3-B-R*,
> depth read back at twice its value in 15 captures; *M3-C*, `depth_float24_convert_in_pixel_shader`
> on: 20 concordant captures, the factor two, the excessive veil and the general blur gone; *M3-C2*,
> confirmation without RenderDoc, a satisfactory visual validation, no perceptible regression; the
> audio crackle persists.
>
> **Classes**, as in LOT-05C-A and -C: **ESTABLISHED** (read in a source, a diff, a log or a build,
> with its reference, or measured here), **HYPOTHESIS** (fits the facts, not shown), **REPORTED**
> (the owner's local result, not verified here), **NOT VERIFIABLE HERE** (needs the owner's machine,
> the game or a GPU). Everything below was done in the cloud; the game was not launched and no
> private data was read.

---

## 0. References

| | Reference |
|---|---|
| base | `claude/project-thread-29r6j0` @ **`a55400b74c4cf8e83a96fcb126a44a187962d05c`** — the head of LOT-05C-C's draft PR nº 5 — **read, not modified**. Work branch `claude/project-thread-sp9r9d`; its own draft PR targets `claude/project-thread-29r6j0`, so its diff is this lot alone and PR nº 1, 3, 4 and 5 do not change |
| upstream commit | **`aee7113c6ca18eb981d4b68edfd2b32ba96d6a27`** (2026-12-18, #794, Rien G, co-authored by Tom), *"feat(gpu): complete the render target formats, EDRAM aliasing and primitive types on Vulkan"*: **40 files, +3 481 / −219**, on `development` only, in no release. Read from a public clone, read-only |
| the pin | `bd833a2ab69d305f99ddf57418fc38ffec8af93d` (v0.10.1); the A-candidate = pin + 11 + `0101–0106` |
| A-candidate | `rexglue-sdk-candidate-a`, **`/nix/store/8bsjj9irdrh4zlndr9497f5c55x7yaai-rexglue-sdk-0.10.1-candidate-a`** — the path LOT-05C-C recorded, **unchanged** and now recorded in `nix/candidate-sdk.json` (`candidate_a`) |
| **A+0107** | `rexglue-sdk-candidate-a-depth`, `nix/rexglue-sdk-candidate-a-depth.nix`, patch `patches/rexglue-sdk-candidate-a-depth/0107-halve-shader-written-float24-depth-on-vulkan.patch` — **this lot** |
| **local mandate M3-D** | `docs/LOT-05C-D_M3-D_LOCAL_MANDATE.md` — authorised (F-101); session R-W run by the owner, first results in the mandate (reported on 2026-12-23, not verified in the cloud), the rest not reported |
| decisions | F-100 (this lot), **F-101** (the owner's arbitrages D-1 to D-4, 2026-12-21 evening) |

---

## 1. Summary

1. **The fix is 14 lines in one function**, `SPIRVShaderTranslator::CompleteFragmentShaderInMain`
   (upstream `spirv_translator_rb.cpp`, the `else if` added after the float24 conversion branch).
   **Every identifier it uses exists at the pin** under the pin's spelling; it depends on **no other
   hunk** of `aee7113c` (§2). ESTABLISHED.
2. **0107 is that hunk alone**, rewritten for the pin's names, plus upstream's test adapted and four
   more cases, in a test program of its own (§3). It touches **three files**: the SPIR-V render
   backend, the unit-test CMake file and the new test. No Direct3D 12 file, no installed header, no
   code generator (§4). ESTABLISHED (`tools/check_depth_fix.py patch`, `tools/check_candidate_a.py
   patches --dir …`).
3. **The A-candidate is untouched and reproducible**: its derivation, patch list and checker are not
   edited; it still evaluates to `8bsjj9ir…` (recorded and checked in CI); it was **rebuilt here**
   with the same figures as LOT-05C-B (1 698 tests, 1 689 passed, 5 known failures, 4 skipped) (§5).
4. **A+0107 is a distinct build**: 1 703 tests, 1 694 passed, the same 5 known failures, 4 skipped;
   **the five new tests pass**, and **the 1 698 other verdicts are identical to A's** (§5).
5. **Code generation does not change**, shown on the installed trees: between A and A+0107, **1 234
   files are byte-identical**, the code generator `bin/rexglue`, `librexruntime.so` and
   `libTracyClient.so` have **identical code and data** (only the loader's RUNPATH bookkeeping moved,
   because the two builds' own store paths differ in length), and only the Xenos GPU module differs
   (its code, `.ltext` +352 bytes, and the matching unwind data, `.eh_frame` +24, plus `.dynstr` +12)
   besides the build's two records (§6). ESTABLISHED.
6. **No double conversion**: the halving is the `else` of the conversion branch that
   `depth_float24_convert_in_pixel_shader` selects. Tested both structurally and on the SPIR-V: with
   the conversion modes, **A and A+0107 produce byte-identical SPIR-V** on the synthetic shaders
   tested (§7; measured once, scratch). ESTABLISHED by construction, measured on samples.
7. **Only float24 is halved**: the select is on `kSysFlag_DepthFloat24`, which the Vulkan command
   processor sets for `kD24FS8` only; for `kD24S8` the depth passes through unchanged. Colour-only
   shaders and the fragment-shader-interlock path produce **byte-identical SPIR-V** with and without
   0107 (§7). ESTABLISHED (translation); the effect on a GPU is NOT VERIFIABLE HERE.
8. **No shader cache needs invalidating**: the SDK's persistent storage holds **guest microcode and
   pipeline descriptions, never SPIR-V**, and re-translates at every start with the running
   translator; 0107 changes no stored layout (§8). ESTABLISHED. For clean comparisons the protocol
   uses a separate, empty cache folder per configuration anyway.
9. **The read-back half of the doubling is now cited in the source**: every Vulkan path that turns a
   host depth back into guest float24 — ownership transfers and the dumps to EDRAM before a resolve —
   assumes the halved convention (`remap_from_0_to_0_5 = true`), so an unhalved oDepth comes back
   **doubled**. This closes LOT-05C-C's reserve R-52 at the level of the source. Whether the title's
   frames go through it is the owner's measurement (§9).
10. **The local protocol M3-D** compares four configurations on M3-B-R's scenes — A, A with the
    setting, A+0107, A+0107 with the setting. **Authorised by the owner on 2026-12-21 (F-101)**,
    without regeneration; the executable mandate is `docs/LOT-05C-D_M3-D_LOCAL_MANDATE.md` (§10).
    **Not run.**

---

## 2. The fix and its dependencies

### 2.1 What upstream changed in that function

`aee7113c` touches `src/gpu/xenos/pipeline/shader/spirv_translator_rb.cpp` in **four** places
(+43 / −6). Only the fourth is the oDepth halving:

| Hunk | What | Imported? |
|---|---|---|
| `@@ -573` | alpha-to-coverage: divide the pixel position by the resolution scale | **no** — another fix (alpha to coverage at a resolution scale) |
| `@@ -643` | alpha-to-coverage thresholds reordered (0.25, 0.5, 0.75, 1.0) | **no** |
| `@@ -1331`, `@@ -1350` | premultiplied alpha with a 16-bit fixed source scaled by 32, and alpha times source alpha | **no** — needs a new modification bit (`premultiply_source_alpha_fixed16_scaled`); upstream's `Modification::kVersion` stays 15 in that commit, and the version it bumps is `PipelineDescription::kVersion` (0x20261208 → 0x20261214, with a new `provoking_vertex_last` bit) — neither is imported |
| **`@@ -1393`** | **`else if (GetCurrentShader().IsDepthWritten())`: *"Float24 oDepth is scaled 0...1 to host 0...0.5, viewport scaling skips oDepth"*; `depth * 0.5` selected by `kSysFlagDepthFloat24`** | **yes — 0107** |

The other 39 files of `aee7113c` (render-target formats, EDRAM aliasing, primitive types,
tessellation, the D3D12 alpha-to-mask and premultiply changes, 13 test files) are **not** imported.

### 2.2 What the hunk needs, and where the pin has it

| Upstream (at `aee7113c`) | The pin (`bd833a2`) | Where |
|---|---|---|
| the enclosing block `if (!edram_fragment_shader_interlock_ && output_fragment_depth_ != spv::NoResult)` and its float24 conversion branch | **the same block and branch** | `src/graphics/pipeline/shader/spirv_translator_rb.cpp:1368–1406` |
| `GetCurrentShader().IsDepthWritten()` | `current_shader().writes_depth()` | `include/rex/graphics/pipeline/shader/shader.h:934` |
| `output_fragment_depth_`, declared when the shader writes depth | the same; declared when `writes_depth() \|\| float24_depth_conversion` | `src/graphics/pipeline/shader/spirv_translator.cpp:2970–2977` |
| `main_system_constant_flags_` | the same, loaded at the start of `main` | `spirv_translator.cpp:473–479` |
| `kSysFlagDepthFloat24` | `kSysFlag_DepthFloat24` | `include/rex/graphics/pipeline/shader/spirv_translator.h:187` |
| the flag set by the Vulkan command processor for float24 | **set, for `kD24FS8` only** | `src/graphics/vulkan/command_processor.cpp:6004–6007` |
| `type_bool`, `type_uint`, `type_float`, `const_uint_0` | `type_bool_`, `type_uint_`, `type_float_`, `const_uint_0_` | members of the pin's translator |
| `CreateNoContractionBinOp`, `createTriOp` | `createNoContractionBinOp`, `createTriOp` | `spirv_builder.h:38`; glslang's builder |

So the hunk needs **nothing** the pin lacks: no new system constant, no new flag, no modification
bit, no header change. ESTABLISHED.

### 2.3 The Direct3D 12 side, for comparison

The pin's DXBC translator already does the same thing for `oDepth`
(`dxbc_translator_om.cpp:1575–1588`, `CompletePixelShader_DSV_DepthTo24Bit`: *"if not converting,
but the shader writes depth explicitly, for float24, need to scale it from guest 0...1 to host
0...0.5 … as viewport scaling doesn't apply to oDepth"*). 0107 brings the Vulkan path to that
behaviour and **does not touch the D3D12 path** (checked on the source by `check_depth_fix.py source`).

---

## 3. Patch 0107

| | |
|---|---|
| file | `patches/rexglue-sdk-candidate-a-depth/0107-halve-shader-written-float24-depth-on-vulkan.patch` |
| applies on | the A-candidate's tree (pin + 11 + 0101–0106); checked with `patch --dry-run` and in the derivation |
| `src/graphics/pipeline/shader/spirv_translator_rb.cpp` | **+16**: the `else if (current_shader().writes_depth())` branch — load `gl_FragDepth`, `(flags & kSysFlag_DepthFloat24) != 0`, store `select(cond, depth * 0.5, depth)`; the comment names `aee7113c` |
| `tests/unit/CMakeLists.txt` | **+54**: a test program `spirv_translator_tests`, Vulkan builds only, compiled from the translator's own sources (the GPU module `rexgpu-xenos` is a plugin with hidden symbols that nothing links); `unit_tests` is **not** changed. Its tests are discovered with the `unit.` prefix |
| `tests/unit/graphics/spirv_float24_odepth_test.cpp` | **new**, five cases (below) |
| why its own folder | so that nothing that lists `patches/rexglue-sdk-candidate-a/` — the A-candidate's derivation, `check_sdk_variant.py` — sees it; A stays exactly what it was |

### 3.1 The test, adapted

Upstream's test (`tests/unit/gpu/spirv_translator_test.cpp`, *"Host render targets halve an exported
float24 depth as the viewport does"*) builds the pixel shader `max oDepth.x, r0, r0` from six ucode
words and checks that the **last store to FragDepth is `OpSelect(c, OpFMul(d, 0.5), d)`**. Kept: the
ucode words, verbatim, and that check. Adapted: the pin's API (`rex::graphics::SpirvShaderTranslator`,
`AnalyzeUcode(buffer)`, `translated_binary()`, Catch2's `TEST_CASE`); upstream's fixture headers do not
exist at the pin. Added: the select's condition must be `(flags & kSysFlag_DepthFloat24) != 0`, and
the halving must occur exactly once.

| Test (`unit.float24 odepth: …`) | What it pins down |
|---|---|
| *host render targets halve an exported float24 depth as the viewport does* | upstream's case: the last FragDepth store is the half-select, and there is one |
| *the halving depends on the float24 depth flag alone* | in both non-converting modes (`kNoModifiers`, `kEarlyHint`), the condition is `kSysFlag_DepthFloat24` — so `kD24S8` keeps the written depth |
| *with conversion in the pixel shader the written depth is not halved twice* | in `kFloat24Truncating` and `kFloat24Rounding` (the setting's modes), no half-select anywhere |
| *a shader that does not write depth is not changed* | a colour-only shader declares no FragDepth without conversion, and has no half-select with it |
| *the fragment shader interlock path is not changed* | with FSI there is no half-select |

---

## 4. What 0107 does not touch — the code generator, the headers, the A-candidate

| Check | Result | Class |
|---|---|---|
| `tools/check_candidate_a.py patches --dir patches/rexglue-sdk-candidate-a-depth` | *"touch only src/ (less src/codegen/) and tests/"* | ESTABLISHED, in CI |
| `tools/check_depth_fix.py patch` (new): exactly the three files, and the upstream commit named | OK | ESTABLISHED, in CI |
| `tools/check_depth_fix.py source --expect present` on the patched tree, **in the derivation** before compiling | OK: the conversion branch **byte for byte** the pin's (sha256 of its text, R-63); the halving **immediately** its `else`, once; D3D12 untouched | ESTABLISHED |
| the same with `--expect absent` on the A-candidate's tree | OK | ESTABLISHED (run here) |
| `nix/rexglue-sdk-candidate-a.nix`, `tools/check_candidate_a.py`, `patches/rexglue-sdk-candidate-a/` | **not modified** (the A-candidate's derivation reads them) | ESTABLISHED (`git diff`) |
| `nix/rexglue-sdk.nix`, `tools/check_ctest.py`, `tools/check_test_verdicts.py`, `tools/check_vertex_fetch_sync.py` | **not modified** (the protected files) | ESTABLISHED |
| `tools/check_candidate_a.py evaluate`, `tools/check_sdk_variant.py --evaluate`, `tools/check_depth_fix.py evaluate` | the eleven-, ten- and nine-patch SDKs, the three A builds, B and C at their paths; **A at `8bsjj9ir…`**; A+0107 a path of its own | ESTABLISHED, in CI |

The generated **text** of the game depends on the code generator and its templates only; 0107 does
not touch them, and §6 shows the installed generator is the same code. Whether the port's objects
compiled against A+0107 are the same as against A is, as always, checked on the owner's machine
(R-45; M4 step 5) — §6 makes the expected answer *identical, except the staged GPU module*.

---

## 5. Builds and test runs — measured here

| Build | Store path | Tests | Passed | Failed | Skipped | Verdict |
|---|---|---|---|---|---|---|
| **A** (`rexglue-sdk-candidate-a`), rebuilt from nothing in this container | `8bsjj9ir…-candidate-a` | **1 698** | **1 689** | **5** (the five known upstream failures, by name) | **4** | accepted: *"OK: 1698 tests, 1689 passed, 5 failed as expected, 4 skipped"*; *"1698 verdicts; 21 required test(s) passed; … 1462 'ppc.*', 236 'unit.*'"* — LOT-05C-B's figures |
| **A+0107**, first build | `2y7yjcrd…-candidate-a-depth` | **1 703** | **1 694** | **5**, the same | **4** | accepted: *"OK: the 0107 back-port is present"*; *"1703 verdicts; 26 required test(s) passed; … 1462 'ppc.*', 241 'unit.*'"* |
| **A+0107**, the committed tree (after the review) | `r9jhp92k…-candidate-a-depth` | **1 703** | **1 694** | **5**, the same | **4** | accepted, the same lines; rebuilt because the derivation reads `check_depth_fix.py`, which the review changed (an intermediate tree gave `4c0n49h0…`, also accepted). A's path did not move at any point (§15) |

**Compared with A, verdict by verdict** (ESTABLISHED): the 1 698 verdicts of A+0107 other than the
five new ones are **identical** to A's (`diff` of the installed `test-verdicts.txt`, the five lines
set aside). The five new tests are *Passed*.

**The test against A's translator** (measured **once** here, on a scratch development build of the
same test program on the A-candidate's tree without the hunk — not committed, not re-run by CI): **3 of 5 pass, 2 fail** — the two that look for the halving
(*"host render targets halve …"*, *"… depends on the float24 depth flag alone"*). The three
invariants (no double conversion, colour-only, FSI) hold on A too. So the test detects the defect
0107 corrects, and nothing else.

---

## 6. The installed trees compared — the code generator unchanged

`tools/check_depth_fix.py installed --base <A> --variant <A+0107>` (new; in CI):

```
same code and data: bin/rexglue (only the loader's RUNPATH bookkeeping differs)
same code and data: lib/libTracyClient.so (only the loader's RUNPATH bookkeeping differs)
differs, as expected: lib/librexgpu-xenos.so
same code and data: lib/librexruntime.so (only the loader's RUNPATH bookkeeping differs)
differs, as expected: share/rexglue-sdk/patch-set.txt
differs, as expected: share/rexglue-sdk/test-verdicts.txt
1234 entries identical, 3 ELF file(s) with identical code and data, 3 different where allowed
OK
```

* **1 234** entries (every header, CMake file, template, static library, link) are **byte-identical**
  once each tree's own store path is replaced by a placeholder.
* **Three ELF files** differ in bytes but not in code or data. Read section by section: every
  section's content is identical and every code or writable-data section is at the same address;
  `.dynstr` and `.dynamic` differ only because nixpkgs' fixup (patchelf) blanks the build's original
  RUNPATH with `X`s of its length — and the two output paths differ in length (`…-candidate-a` and
  `…-candidate-a-depth`) — which moves the loader's string offsets and tables by a few bytes. The
  checker accepts exactly that and nothing more (tested on synthetic ELF files: changed code, moved
  code, another needed library, another RUNPATH are each refused).
* **`librexgpu-xenos.so`**, the GPU plugin the runtime loads at start from beside the executable
  (`src/system/gpu_plugin_loader.cpp`), is the only file whose code differs: `.ltext` **+352 bytes**, with its unwind data (`.eh_frame`
  +24 bytes) and the loader's strings (`.dynstr` +12, its own path being longer).

So the **code generator (`bin/rexglue`) and the runtime the game links (`librexruntime.so`) are the
same code in A and A+0107**. ESTABLISHED.

---

## 7. Double conversion, the float24 paths and the other formats

### 7.1 By construction

At the pin, `depth_float24_convert_in_pixel_shader` sets the pixel shader's `depth_stencil_mode` to
`kFloat24Truncating` or `kFloat24Rounding` on host render targets when depth is enabled and the
format is `kD24FS8` (`src/graphics/vulkan/pipeline_cache.cpp:990–998`); that branch converts guest
[0, 1] depth to float24 and back to host [0, 0.5] (`Depth20e4To32(…, remap_to_0_to_0_5 = true, …)`),
for `oDepth` and for rasterised depth alike. 0107's halving is the **`else`** of that branch: **for
any one draw, one or the other runs, never both**.

### 7.2 On the SPIR-V — measured once here, on seven synthetic shaders

**Scope of this evidence**: a scratch copy of the test (not committed, not re-run by CI), run once,
on the five tests' seven translations — not on the game's shaders. What it shows is general by
construction (§7.1), not by sampling. The translations were dumped and checked
with `spirv-val` (SPIRV-Tools 1.4.363, `--target-env vulkan1.2 --scalar-block-layout`, which the SDK
requests from the device): **all valid**, A's and A+0107's. Then compared byte for byte:

| Shader / mode | A vs A+0107 |
|---|---|
| `max oDepth.x` — `kNoModifiers` | **differs**: exactly six instructions and two constants added (below) |
| `max oDepth.x` — `kEarlyHint` | halving present in A+0107 (A's run stopped at its first failure, so no A file to compare) |
| `max oDepth.x` — `kFloat24Truncating` | **byte-identical** |
| `max oDepth.x` — `kFloat24Rounding` | **byte-identical** |
| `max oDepth.x` — fragment shader interlock | **byte-identical** |
| `max oC0` (colour only) — `kNoModifiers` | **byte-identical** |
| `max oC0` (colour only) — `kFloat24Truncating` | **byte-identical** |

The whole difference for the oDepth shader (`spirv-dis`):

```
>  %uint_32768 = OpConstant %uint 32768          ; kSysFlag_DepthFloat24
>   %float_0_5 = OpConstant %float 0.5
>        %102 = OpLoad %float %gl_FragDepth
>        %104 = OpBitwiseAnd %uint %64 %uint_32768 ; %64: the flags system constant
>        %105 = OpINotEqual %bool %104 %uint_0
>        %107 = OpFMul %float %102 %float_0_5      ; NoContraction
>        %108 = OpSelect %float %105 %107 %102
>               OpStore %gl_FragDepth %108
```

### 7.3 The formats

| Depth format / path | 0107 | Why |
|---|---|---|
| `kD24FS8` (float24), host render targets, setting off | **halves `oDepth`** | the flag is set (`command_processor.cpp:6005–6006`); the viewport already halves rasterised depth (`util/draw.cpp:499–518`) |
| `kD24FS8`, setting on | **nothing** | the conversion branch runs instead (§7.1) |
| `kD24S8` (unorm24) | **nothing** — the select returns the written depth | the flag is clear |
| fragment shader interlock (no host depth target) | **nothing** | outside the block |
| shaders that do not write depth | **nothing** | `writes_depth()` is false |
| Direct3D 12 | **not touched** | it already halves |

ESTABLISHED for the translation. **What a GPU does with it is NOT VERIFIABLE HERE** (no GPU, the game
not launched).

---

## 8. The shader caches

| What is stored | Where at the pin | Does 0107 make it stale? |
|---|---|---|
| guest **microcode** of every shader seen, `<title>.xsh` | `vulkan/pipeline_cache.cpp:503–565`; header `ShaderStoredHeader::kVersion = 0x20201219` | **no** — microcode is the game's, not the translator's |
| **pipeline descriptions**, `<title>.fbo.vk.xpso` (or `.fsi.`) — shader hashes, **modification bits**, render state | `pipeline_cache.cpp:414–500`; versioned by `max(PipelineDescription::kVersion, Modification::kVersion)` = `max(0x20260228, 12)` | **no** — 0107 adds no modification bit and changes no layout, so the version is the same and the file stays valid |
| translated **SPIR-V** | **not stored**: at start every needed translation is made again from the stored microcode by the running translator (`pipeline_cache.cpp:567–585`); pipelines are created with **no** `VkPipelineCache` (`VK_NULL_HANDLE`, `pipeline_cache.cpp:3483`) | **n/a** — a cache made by A is re-translated **with** 0107 on the next start |
| the driver's own disk cache (Mesa, NVIDIA…) | outside the SDK | keyed on the SPIR-V the driver receives (driver behaviour — HYPOTHESIS, not read here): the changed oDepth shaders are new entries; the unchanged ones are reused |

**Conclusion: no invalidation is needed** (ESTABLISHED for the SDK's own storage). Upstream itself
bumped **no** version for the oDepth hunk: in `aee7113c` `Modification::kVersion` stays 15, and the
version it does bump, `PipelineDescription::kVersion` (0x20261208 → 0x20261214), goes with a new
pipeline bit (`provoking_vertex_last`) that 0107 does not import. (Corrected after the review, R-59.)

**For the comparison, a precaution** (not a necessity): the setting changes the modification bits of
float24 draws, so a cache written with the setting on holds descriptions the setting-off session
would pre-create at start, and the reverse — harmless, but it adds start-up work that differs between
configurations. The protocol (§10) gives **each configuration its own, new, empty cache folder**
(`--cache_root`, `src/system/runtime.cpp:34`) and **never touches the existing cache** (the rule of
`docs/LOT-05C-B_LOCAL_MANDATES.md`).

---

## 9. The doubling — the read-back half, now in the source

LOT-05C-C established (from the source) that on Vulkan the pin stores shader-written float24 depth
**unhalved** where every other depth is halved, and left the read-back as a HYPOTHESIS (reserve
R-52). Read here, at the pin:

| Path back to guest float24 | Where | Convention |
|---|---|---|
| render-target ownership transfers (depth → colour / depth reinterpretation) | `src/graphics/vulkan/render_target_cache.cpp:3444`, `:3724`, `:4140`, in `GetTransferShader` | `PreClampedDepthTo20e4(…, remap_from_0_to_0_5 = true, …)` |
| the dump of a host render target into the EDRAM buffer (before a resolve reads it) | `render_target_cache.cpp:5773`, in `GetDumpPipeline` | the same |

`PreClampedDepthTo20e4` with that flag *"assumes that 0...1 is pre-remapped to 0...0.5 in the input"*
(`spirv_translator.h:455–461`): it reads a host value *h* as guest depth **2h**. An `oDepth` *d*
stored unhalved therefore comes back as **2d** (clamped to the representable [0, 2)). **ESTABLISHED
in the source**: both halves of the mechanism. **Not established here**: that the title's rewritten
depth goes through these paths in the captured frames (consistent with M3-B-R, REPORTED) and that
this is what causes the haze, the blur or the confetti (HYPOTHESIS, strongly supported by M3-C,
REPORTED).

---

## 10. Local protocol M3-D — the setting and the back-port, compared

**Authorised by the owner on 2026-12-21 (F-101, D-1)**: the four configurations R, S, P and PS,
**without regeneration**. The executable mandate — commands, the value of the setting imposed in
every session, fingerprints, separate experimental caches, warm-up, the depth produced, stored and
read back, haze, blur and confetti measured apart, the rejected confetti fragments, the cost of 0107
against the setting, the reception grid — is **`docs/LOT-05C-D_M3-D_LOCAL_MANDATE.md`**, which
supersedes the protocol first written here. **Not run**; it runs on the owner's machine.

| | R | S | P | PS |
|---|---|---|---|---|
| folder | the port built against A | the same | that folder, **`librexgpu-xenos.so` replaced by A+0107's** | the same as P |
| setting | **off**, stated | **on**, stated | **off**, stated | **on**, stated |

**Corrected (erratum to the first version of this section, 2026-12-21 evening).** The first version
proposed, as its preferred way, to *build* the port against A+0107 "with the same generated tree (no
regeneration)". That was wrong: building the port against another SDK **re-runs the code generator**
(the build's own rule, `docs/LOT-05C-B_LOCAL_MANDATES.md` M4), which is a regeneration — excluded for
M3-D by D-1 and D-4. The way kept is the one the first version listed second, and it needs no build:
the plugin is loaded from the executable's folder (`src/system/gpu_plugin_loader.cpp:57–63`), and §6
shows A and A+0107 differ **in code and data** in that file alone (ESTABLISHED); that A's folder
with that one file replaced runs as an A+0107 port is **inferred** from the source and the dynamic
loader (the plugin reuses the `librexruntime.so` already loaded from A, identical in code), and checked
at run time by the mandate's step 3.4. M3-D therefore requires a port **already built against A** (LOT-05C's M5, under F-096's own
condition; an M4 build links the diagnostic variant and does not serve); if none exists, it is built as
M5 under F-096 (D-5, F-104, mandate step 1.2b).

The launcher now passes the setting **by default** (owner, D-3): every session states it, twice and
in agreement (`DEPTH_CONVERT` and the explicit flag), and the capture shows which value was in force.

---

## 11. Platforms

| | |
|---|---|
| **Linux** (Vulkan) | the platform 0107 is for; built and tested here (no GPU) |
| **macOS** (Vulkan through MoltenVK, LOT-06) | the same SPIR-V path, so 0107 applies; its instructions (`OpSelect`, `OpFMul`, `OpBitwiseAnd`) need no device feature. **Not tested on MoltenVK** — NOT VERIFIABLE HERE. The pin's macOS gaps (LOT-05C-A §4) are unchanged |
| **Windows** (Direct3D 12 by default) | **unchanged**: D3D12 already halves (§2.3), and 0107 touches no D3D12 file. A Windows build on the Vulkan backend would get the same fix as Linux. The same frames **might** not double on D3D12 — not verified, Windows not built here. 0104's D3D12 validation stays deferred to the Windows validation after LOT-06 (F-097) |

---

## 12. The conclusions on 0104, `BUG-002` and `BUG-003`, updated

**No anomaly is closed. No status changes.** What moves is the weight of the leads. Updated on
2026-12-21 evening with the owner's answers (F-101): `BUG-003` keeps its entry and gains two
subdivisions followed and validated independently — **`BUG-003a`, excessive haze**, and **`BUG-003b`,
general blur and depth of field** (the owner's Q-3, LOT-05C-C); `BUG-002` stays distinct; M3-C's
confetti measurements are now reported.

**What is reported, what is verified.** The classes below keep the two apart: **REPORTED** is the
owner's local measurement (M3-B-R, M3-C, M3-C2), **not verified in the cloud**; **ESTABLISHED** is
read in the SDK's source or measured in the cloud on the translation. **M3-C and M3-C2 ran on the
local candidate `candidate-20261208-1715`**, "already used for the earlier graphics trials" (owner,
2026-12-21); its identity with the A-candidate is **not established** and is not presumed (step 1.3
of the M3-D mandate checks it).

| | Before (LOT-05C-B/-C) | Now | Class |
|---|---|---|---|
| **0104** (`87bf97d2`, gamma on an 8888 → gamma transfer) | the lead for `BUG-003` (arbitrage 3) | **kept in the A-candidate** (owner, 2026-12-21). **Not shown to bear on `BUG-003a`/`BUG-003b` in the captured scenes**: M3-B-R found **no gamma render target** there, M2-R/M2-G saw no visual difference, and M3-C makes haze and blur go **with a depth setting alone**. Its link is **lowered**, not refuted (other scenes may use a gamma target). Its D3D12 validation stays deferred to the Windows validation after LOT-06 | REPORTED results; reading = HYPOTHESIS |
| **`BUG-003a`** excessive haze | M3-B-R: the distance-fog pass reads a depth read back doubled (REPORTED) | **mechanism in the source** (§9: stored unhalved, read back as halved, hence ×2); M3-C/C2: the excessive veil **gone** with the setting (REPORTED). The depth lead is **the prime lead**; 0107 is its code-level form, untested in the game | mechanism ESTABLISHED in source; effect REPORTED; causation HYPOTHESIS until M3-D |
| **`BUG-003b`** general blur and depth of field | M3-B-R: the four-level combine reads the same doubled depth (REPORTED; 9 captures with blur) | the same mechanism (§9); M3-C/C2: the general blur **gone** with the setting (REPORTED). Followed and judged **apart from `BUG-003a`** (M3-D §4.3) | as `BUG-003a` |
| **`BUG-002`** confetti in front of everything | M3-B-R: eight confetti draws before the match; their depth test cannot reject, the buffer holding the rewritten depth undivided (REPORTED, explanation a hypothesis) | **M3-C (REPORTED, corrected by the owner on 2026-12-21)**: the eight draws identified; the confetti's maximum depth **0.5**; the depth buffer **0.987 to 0.995 in R**, **at most 0.4995 with the setting**; **the depth test can now reject fragments**; **how many are actually rejected was not measured**; the visual result judged **satisfactory**. *Reading (HYPOTHESIS, not verified)*: in R the buffer stands above every confetti depth, so a `LESS`-type test always passes; with the setting the buffer falls into the confetti's range, so some can fail. **Consistent with** the doubling mechanism, not a demonstration of it. M3-D measures the rejected fraction (§4.4 of the mandate) | measurements REPORTED; mechanism HYPOTHESIS; rejected count **MISSING** |
| `BUG-001` audio | — | **unaffected**: 0107 is GPU only; M3-C2 reports the crackle persists | REPORTED |

---

## 13. Arbitrages — all decided

**Decided by the owner on 2026-12-21 (F-101):**

| | Decision |
|---|---|
| **D-1** | **(a)** — M3-D authorised in full, the four configurations R, S, P and PS, **without regeneration of the guest code** |
| **D-2** | **(a)** — if the results concur, **A+0107 stays a separate variant**; the original A-candidate stays reproducible until the macOS and Windows validations |
| **D-3** | **(a), with a reserve** — the setting stays **off** in the permanent configuration of the candidates. The owner's local launcher now passes it **by default, provisionally**, with `DEPTH_CONVERT=0` for comparative trials: M3-D must therefore impose the expected value explicitly in each of the four sessions and not depend on the launcher's default (done: mandate §3.3 and §4.1) |
| **D-4** | **(a)** — **no extension of F-096**, no regeneration for M3-D |
| LOT-05C-C's **C-3** | **(c)** — the setting first (M3-C, M3-C2, done, favourable), then 0107; M3-D as D-1 to D-4 say (owner, 2026-12-21) |

Also decided the same evening: M3-B-G abandoned for the scenes studied; M2-F postponed without a
date; 0104 kept in the A-candidate. The rest of C-1 to C-5 and Q-1 to Q-5 is LOT-05C-C's.

**D-5, raised while writing the mandate (§10, erratum), decided by the owner on 2026-12-21 (F-104)**:
M3-D needs a port **already built against the A-candidate SDK**, because building one re-runs the code
generator. The owner chose **(a), with conditions**: F-096 is explicitly confirmed to still apply to
the M4/M5 builds despite F-102's general ban on new regeneration, **strictly limited to the
A-candidate and to F-096's initial conditions**. Before any build, the existence of a port already
built against A is checked locally (mandate step 1.2); a conforming one is **reused**; otherwise the
build is made, for M3-D as M5 only (mandate step 1.2b), in a **new isolated folder**, the current candidate kept whole, with the
generated trees and the object code compared as planned, and **any unexpected difference stops the
procedure** for a diagnosis (mandate step 1.2b). M3-D itself stays without regeneration; no extension
of F-096 to A+0107, B or C; no substitution in the current candidate.

---|---|---|---|
| **D-5** | If no port built against A exists on the owner's machine when M3-D starts: | (a) **run M5's (or M4's) build first, under F-096 as already authorised** — it is that mandate's regeneration, not M3-D's — then M3-D on it; (b) wait, M3-D not run until M4/M5 are; (c) a new variant *eleven + 0107* swapped into the current candidate's folder (a new SDK attribute, not authorised; R and S would then be measured on the eleven-patch build, not on A) | *Recommended at the time:* **(b)** for now: (a) needs the owner's **explicit confirmation** that F-096's M4/M5 authorisation still stands after F-102's *"Aucune nouvelle régénération"*; with that confirmation, (a). (c) is not recommended: it changes the authorised configurations |

**Decided (F-104): (a), with the owner's conditions above.**

---

## 14. Limits

* **Not verifiable here**: any effect on a GPU; the game; MoltenVK; Windows. The tests check the
  **translation**, not rendering.
* The A-candidate's **A run in the cloud is one run**; the known race of F-042 did not occur in it.
* The test program compiles the translator's sources into itself rather than linking the shipped
  plugin (which hides its symbols): it tests the same source, compiled in the same build with the same
  flags, not the plugin binary itself. §6 compares the plugin binary only by its size.
* M3-B-R, M3-C and M3-C2 are **reported**, not verified. M3-C and M3-C2 ran on
  `candidate-20261208-1715` (owner); whether that is an A build is **not known** — its name's date (2026-12-08) precedes the
  A-candidate's patches (2026-12-13), which suggests the eleven-patch build of F-048, but that is not
  presumed.
* The mandate's RenderDoc steps (the Depth Test overlay counts, the Python API names) and the driver
  cache variables are **not run or read in the cloud**; the launcher was not read (it is not in the
  repository).
* The driver's own shader cache is outside the SDK and was not read (§8).
* `development` has moved since `aee7113c`; whether later upstream commits changed this hunk was not
  re-read (the hunk at `173734e0` was read by LOT-05C-C: present, `spirv_translator_rb.cpp:1360–1374`).

---

## 15. Measured on the committed tree, and the review

### 15.1 The committed tree, measured here

| | |
|---|---|
| A | `/nix/store/8bsjj9irdrh4zlndr9497f5c55x7yaai-rexglue-sdk-0.10.1-candidate-a` — unchanged throughout; 1 698 / 1 689 / 5 / 4 |
| A+0107 | `/nix/store/r9jhp92kgr75pd1iyfjwj8ds796gc0x6-rexglue-sdk-0.10.1-candidate-a-depth` — *"OK: the 0107 back-port is present"*, *"OK: 1703 tests, 1694 passed, 5 failed as expected, 4 skipped"*, *"1703 verdicts; 26 required test(s) passed; … 1462 'ppc.*', 241 'unit.*'"* |
| `check_sdk_variant.py --expect candidate-a-depth` | OK |
| `check_depth_fix.py installed` | *"1234 entries identical, 3 ELF file(s) with identical code and data, 3 different where allowed"*, OK |
| verdicts other than the five new | identical to A's |
| CI | the second measurement; its run on the final commit is reported on the pull request |

### 15.2 The independent review

An independent reviewer — a separate agent with no part in the writing, read-only, given the commit,
the upstream source at `aee7113c`, the pin and the built trees — reviewed the first commit of this lot
(`662d433`). **Verdict: favourable with reserves.** It verified that 0107 is the upstream hunk alone,
semantically, with every identifier present at the pin; that it is the `else` of the conversion
branch; that no other part of `aee7113c` bears on oDepth; the flag, viewport, D3D12 and read-back
references; the cache claims; the test's fidelity and that its extra cases cannot pass vacuously; the
figures against the build logs; the store paths; the protected files; the absence of private paths.
Its reserves, all treated in the next commit:

| | Reserve | Treated |
|---|---|---|
| **R-57** | `check_depth_fix.py installed` accepted a symbolic link whose target differs as "same code and data" | a differing link target is now a problem; test added (a link to another library is refused) |
| **R-58** | "identical code and data" did not compare the ELF header, the program headers, `.bss` sizes or the addresses of read-only sections | now compared: `e_type`, `e_machine`, `e_version`, `e_entry`, `e_flags`; every program header (only the sizes of non-executable segments may change, as patchelf's string table grows); section flags and sizes; every section's address except the loader's own tables. Tests added (another entry point, an executable stack). The real trees still pass |
| **R-59** | §2.1 and §8 said upstream bumped `Modification::kVersion` for the premultiply bit; it stays 15, and the bump is `PipelineDescription::kVersion` | corrected; the no-invalidation conclusion stands, and upstream bumped nothing for the oDepth hunk either |
| **R-60** | the plugin's difference was given as `.ltext` +352 only | `.eh_frame` +24 and `.dynstr` +12 named too |
| **R-61** | §15 was a placeholder; F-100 and the roadmap gave the first build's figures for an unbuilt committed tree | the committed tree rebuilt and §15.1 filled; F-100 and the roadmap name the build they cite |
| **R-62** | the SPIR-V comparisons, `spirv-val` and the run against A's translator came from scratch builds, labelled ESTABLISHED | relabelled *measured once here, scratch, not committed*, on seven synthetic shaders; the general claim rests on construction (§7.1) |
| **R-63** | `source` checked that two substrings appear in order, not that the conversion branch is the pin's or that the halving is its `else` | the conversion branch's text is now hashed and compared with the pin's (sha256 `1c3c9ff5fe78…`), and only whitespace may separate its end from the halving branch; tests added |
| **R-64** | `replaceOnce` in the Nix override asserted presence, not uniqueness | it asserts exactly one occurrence |

The review of this lot's **final** state is the owner's to have redone, as for every lot.

### 15.3 The final counter-review (2026-12-21 evening)

After the owner's arbitrages (F-101), a second independent reviewer — a separate agent, read-only,
with no part in the writing — reviewed the state at `93bac51`: the mandate, the dossier's updated
sections, F-100/F-101, the register and the roadmap, every source citation against the pin, the
mandate's tools and flags (run), the two store paths (evaluated) and the `sha256sum -c` line (tested
on a scratch folder), and that LOT-05C-C's head `00cb090` was merged without loss. **Verdict:
favourable with reserves.** Numbered R-70 to R-80 (LOT-05C-C's own final reserves are R-81 to R-93).
All treated:

| | Reserve | Treated |
|---|---|---|
| **R-70** | `$EXP` was written in step 1.2 before being created in step 3.1 | `mkdir "$EXP"` opens step 1.1 |
| **R-71** | `nix build --no-link` left the two SDKs unrooted; `$PORTAD`'s plugin depends on `$SDKAD` | `--out-link "$EXP/sdk-a"`, `"$EXP/sdk-a-depth"` |
| **R-72** | "A's folder with one file replaced is A+0107" was labelled ESTABLISHED; the run-time part is an inference (the loader reuses A's `librexruntime.so` by soname); no check of a symlinked executable | the established and inferred parts separated (mandate §1, dossier §10, F-101); a run-time check of the loaded libraries (mandate step 3.4); `test ! -L` in step 2 |
| **R-73** | Pixel History's shader output is the value stored to `FragDepth`, after the halving — it cannot give the *produced* `d` | *produced* read in the shader debugger before the final store; a note on what Pixel History shows |
| **R-74** | the M run's log file was never written; the debug log is not stderr | `--log_file` on every run, the M line given, stderr kept apart |
| **R-75** | D-5's recommendation (a) is a regeneration, against F-102's *"Aucune nouvelle régénération"* and D-4 | (b) recommended for now; (a) only on the owner's explicit confirmation that F-096 survives F-102 (§13, F-101, roadmap) |
| **R-76** | the register's afternoon `BUG-002` row still said the confetti were not mentioned | marked as corrected by the owner (F-101) |
| **R-77** | the `fsi` claim cited the dossier instead of the source; two claims had no citation; a header path lacked its folder | `render_target_cache.cpp:833–835`, `spirv_translator.cpp:2972`, `spirv_translator_rb.cpp:1368–1404`, the full header path |
| **R-78** | the default path can switch to `fsi` by itself on some devices; the console shows the requested value, not the effective one | a log check after each run (the run does not count if it switched); the console note says so |
| **R-79** | saves and user data were not protected | the A port's user data hashed before and after; each run gets its own copy through `--user_data_root` |
| **R-80** | `ls -la` could not show writes inside an existing cache; the W run warms under RenderDoc | `find … -printf '%P %s %T@'` before and after, with its limit stated; an optional discarded warm-up run without RenderDoc |

Also added on the reviewer's suggestion: the plugin hashes measured in the cloud at the two store
paths, as reference values that do not stop the mandate.
