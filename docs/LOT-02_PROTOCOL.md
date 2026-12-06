# LOT-02 — Validating an edition, the first recompilation, and macOS

Prepared 2026-12-06. Nothing here has been executed: no disc was bought, no guest code generated, no
game run.

## 1. Validating a candidate disc

### 1.1 Before buying — what a listing can be judged on

Only four things can be checked from a photograph or a description, and **none of them is
sufficient**:

| Checkable | Our copy | What a match would mean |
|---|---|---|
| Sleeve languages | unknown [I] — the owner has the disc | the published port is **En, Es, Nl**; a different trio is almost certainly a different SKU |
| Publisher catalogue number / barcode | unknown [I] | the only field that identifies an SKU before purchase — **and upstream has not published his** |
| Region marking | PAL | both are European; does not discriminate |
| Disc format | XGD2 | likely shared; does not discriminate |

**So the request of `docs/UPSTREAM_EDITION_REQUEST.md` is on the critical path**: without his media
id, version and barcode, a purchase is a gamble on the sleeve languages alone.

### 1.2 After it arrives — the acceptance test, in order

Each step either passes or stops the protocol. Nothing is generated until step 5 passes.

| | Step | Pass condition | If it fails |
|---|---|---|---|
| 1 | Identify the image without decrypting it — `tools/iso_identify.py` of the technical referential, or upstream's `tools/disc.py` plus `xexinfo.py` | reads the tree, no anomaly, nothing past the end of the image | the image is bad; stop |
| 2 | Read the plaintext header fields | title id `454108E4`; region flags recorded; version recorded; media id recorded | record and compare to the answer from §1.1; a mismatch is informative, not fatal |
| 3 | **SHA-256 of both modules** | `default.xex` = `D0DF5465…337D` **and** `fifadllzf.xex` = `462676F9…905D` | **this is the decisive test.** If either differs, the disc is not the one; stop and record both hashes next to ours |
| 4 | Load geometry | `default.xex` at `0x82000000`, image `0x1F0000`; `fifadllzf.xex` at `0x82300000` | should follow from step 3; a mismatch would mean the hashes were computed differently |
| 5 | Three address spot-checks against the configuration, before any codegen | the thirteen instructions of `LOT-01_EXECUTABLE_COMPARISON.md` §3.5 sit at **their** published addresses, with **no** `+0x600`; the `0x6C6D0` allocation is in a function starting at `0x82C9A4B0`; `0x8211A170` is a function start | step 3 passed but the code moved: the hashes would then not identify the build, which should be impossible — investigate before generating anything |

Step 5 is the one that earns the purchase: it checks the **configuration**, not just the file, and it
is exactly the test our copy fails.

### 1.3 If the hashes match, what becomes valid at once

`pc/config/default.toml`, `default_pointers.toml` (659), `fifadllzf.toml` (13 + `setjmp`/`longjmp`),
`fifadllzf_pointers.toml` (17 024), `function_table_base = 0x86100000`, the hook address in
`pc/fixes/boot_fixes.cpp`, and the launcher's own check. **And no autofix overlay is created** — the
5 373 seeds of the technical referential exist only because none of the above was valid.

## 2. The first recompilation

### 2.1 Preconditions

1. §1.2 passed through step 5.
2. `nix build .#rexglue-sdk` green, with the five known failures and nothing else (F-009).
3. The owner's explicit authorisation: no guest code is generated before it.

### 2.2 The run

| | |
|---|---|
| Inputs | the two XEX files extracted from the disc, outside the repository, in a folder the `.gitignore` and `tools/check_no_game_data.py` both refuse |
| Command | `rexglue` on `pc/fifawc10_manifest.toml`, inside `nix develop` |
| Expected | zero analysis error and zero builder diagnostic — **the measure of success is that no seed has to be added** |
| Refused | adding a function start to make it pass. **If codegen refuses a branch target, the protocol stops and reports it.** That is the discipline the referential lacked, and it is what the 5 373 seeds cost |

### 2.3 Then the host build

Configure with the `linux-x64-release` preset, build, and check in this order: the executable links;
it starts and writes a log; the log carries the line upstream already prints —
*unclipped draws on CPU=…, invalid fetch constants=…, frame limit=…* — with **both settings on**.

### 2.4 What is measured on the first run, and what is not

Measured: that a window opens, that a menu is drawn, and the two GPU settings. **Not** measured, and
not to be claimed from a first run: frame rate, correctness of any image, or anything about players.

## 3. macOS on Apple Silicon — feasibility, not a commitment

**Read** from the pinned SDK on 2026-12-06. No macOS build was attempted; there is no Apple machine
in this environment, so everything here is a reading of the source and must be confirmed by a build.

### 3.1 What already exists

| | |
|---|---|
| Platform string | `mac-arm64`, present in the pinned tree's `CMakeLists.txt` |
| Compiler floor | AppleClang 16 / Xcode 16 at this version (17 / Xcode 26 at v0.11.0) |
| SIMD | SIMDe throughout, so the generated guest code compiles on ARM64 without an x86 intrinsic |
| Renderer | the same Vulkan backend, through **MoltenVK** |
| Large code model | the SDK sets `-mcmodel=large` on Linux x86-64 and **not** on Apple; a 35 MB+ recompiled binary on ARM64 is an open question |

### 3.2 The Vulkan features the backend asks for, against MoltenVK

Counted from the backend's device setup:

| Feature | Asked for | On MoltenVK | The SDK's own fallback |
|---|---|---|---|
| `geometryShader` | 6 sites | **absent** | a cvar `vulkan_require_geometry_shader` plus a pipeline that declines itself (`pipeline_cache.cpp`) — so it degrades rather than refusing |
| `tessellationShader` | 3 sites | partial, emulated | unknown [I] |
| `sparseBinding`, `sparseResidencyBuffer`, `sparseResidencyAliased` | 5 sites | **absent** | **yes**: `shared_memory.cpp` has an explicit *"create a non-sparse buffer if there were issues with the sparse buffer"* path, at the cost of committing the whole arena |
| `fragmentStoresAndAtomics`, `vertexPipelineStoresAndAtomics` | 10 sites | present | — |
| `independentBlend`, `shaderClipDistance`, `shaderCullDistance`, `depthClamp`, `samplerAnisotropy` | 15 sites | present | — |

**This is better than the LOT-00 risk register assumed.** The two gaps that matter both have a
declared fallback in the SDK itself. The register said this had to be measured rather than guessed;
it has now been read, and the reading says the macOS leg is plausible. It still has to be built.

### 3.3 What would have to be done, in order

1. Build the SDK on an Apple Silicon machine with the nine patches. Expect the `tools/binutils`
   problem of F-008 again, in a worse form: those binaries are **x86-64 Linux**, so there is no
   `autoPatchelf` equivalent — the PPC test fixtures would need a real `powerpc-none-elf` binutils
   **with VMX128**, built from source, or the PPC test target disabled on macOS.
2. Read what the Vulkan device setup refuses under MoltenVK, from the log, with no guessing.
3. The platform seam already has its macOS branch for the data folder; the crash handler and the
   debug watch keep upstream's no-op `#else`.
4. A `mac-arm64` CMake preset, and the `RC` guard already in place.

### 3.4 Not started, on purpose

No macOS work beyond this reading. The goal is a first match on Linux, and `docs/ROADMAP.md` keeps
macOS at LOT-06 so that it cannot delay it.
