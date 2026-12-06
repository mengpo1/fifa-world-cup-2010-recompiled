# LOT-00 — Feasibility of a Linux and macOS port

Read at upstream `498d18a` (2026-10-26, version `0.3.1`) on 2026-12-06. Nothing was built, nothing
was run, and no file of the original project was changed. Each claim below says whether it was
**read**, **measured** or **inferred**.

## 0. The short answer

**Feasible, and far cheaper than the independent recompilation it replaces.** The host code that is
specific to this game is **16 files**, of which **three** touch a Windows API. Everything else is
the ReXGlue SDK, which already builds for `linux-x64`, `linux-arm64` and `mac-arm64` and whose
Vulkan backend is on by default on Linux (**read**: both SDK trees' `CMakeLists.txt`).

Two findings decide the shape of the work, and neither is a detail.

### 0.1 The pinned SDK carries a Vulkan-only bug that renders characters black

The project pins the SDK at `bd833a2` and ships Direct3D 12. Linux and macOS have to use Vulkan.
At that commit, the SPIR-V translator reads a texture fetch's exponent adjust from **fetch constant
word 4** — where bits 12:21 are the LOD bias — instead of **word 3** (**read**:
`src/graphics/pipeline/shader/spirv_translator_fetch.cpp`, `fetch_constant_word_4_signed`).

Every fetch is therefore scaled by `2^(LOD-bias bits)`. Another project that ships a Vulkan renderer
hit it and reported the symptom precisely:

> The SPIR-V translator read a texture fetch's exponent adjust from fetch-constant dword 4 … so
> every fetch was scaled by 2^(LOD-bias bits): **the practice-ground player rendered black and the
> court lines vanished.** The DXBC translator already read dword 3.
> — *Top Spin 4 Recomp*, `patches/README.md`, patch `0032-spirv-fetch-exp-adjust-word`

Upstream fixed it in `71275d3` (2026-10-15, *fix(gpu): use fetch_constant_word_3 for the exponent
bias*, closes #542), **two weeks after the commit this project pins** (**read**: the upstream
commit). The Direct3D 12 translator never had the bug, which is why the Windows build shows nothing.

**Consequence**: a straight Vulkan build of this project at its own pin would very plausibly show
black or invisible characters, and that would not be our port's fault. The fix is a 15-line upstream
commit and is the first thing to carry across — see §4.

### 0.2 Our disc is not the disc this project was built from

| | `default.xex` | `fifadllzf.xex` |
|---|---|---|
| Expected by the project (`launcher/GameSource.cs`) | `D0DF5465…337D` | `462676F9…905D` |
| Ours (**measured** 2026-12-06) | `DCE08CE3…E287` | `788474D3…6485` |

Both differ. Trailing-sector padding does not explain it: stripping it changes the hash without
matching (**measured**). Same title id, same region family, same imported library versions; a
different European SKU or media version.

`docs/LOT-01_EXECUTABLE_COMPARISON.md` then measured what that costs. The code is the same build of
the same source — of thirteen instructions another project published from its own copy, eleven are
byte-identical in ours and two are the same branch with a shifted target, by `+0x600` and `+0x20` —
but the addresses are displaced by amounts that **vary by region**, and seven entry points named in
prose all land inside our function bodies rather than at their starts.

**Matching instructions are not a demonstration of compatibility.** Thirteen out of roughly 4.8
million are a sample, however distinctive their constants; they say the two builds share a source,
not that any function, structure layout or configuration entry transfers. Only the acceptance test
of `docs/LOT-02_PROTOCOL.md` §1.2, on a disc in hand, settles that.

The project's launcher refuses a copy whose hashes differ, by design — *"This copy is a different
version or region than the one this port was built from."* And its analysis configuration — 17 027
lines of code-pointer seeds in `pc/config/fifadllzf_pointers.toml` — is tied to **its** image.

This is the **primary arbitrage of LOT-00** and §6 states it as such.

## 1. What the project is made of

**Read** at `498d18a`.

| Area | Files | What it is |
|---|---|---|
| `pc/src/` | 14 | the host app: data folder, GPU settings, FPS overlay, crash handler, launcher hand-off, perf log, debug watch |
| `pc/fixes/` | 2 | two hooks compiled into the game module's library (a boot fix, a Lua error log) |
| `pc/config/` | 5 | analysis overrides: missed function starts, code pointers, setjmp/longjmp |
| `pc/CMakeLists.txt` | 1 | 60 lines; already guards `WIN32` for the executable type and `dbghelp` |
| `patches/rexglue-sdk/` | 8 | 640 lines in total against the SDK |
| `tools/` | 13 | SDK setup, disc images, XEX headers, PPC disassembly, the autofix and cross-reference helpers |
| `launcher/` | 11 | WPF, `net10.0-windows`, `win-x64`, single file |
| `installer/` | 2 | PowerShell packaging |

The whole host side is about 20 KB of source. **This is a small project that stands on a large SDK**,
and that is exactly what makes the port cheap.

## 2. The Windows coupling, file by file

**Read**, by counting Windows API uses per file.

| File | Coupling | Work |
|---|---|---|
| `src/main.cpp` | `NvOptimusEnablement` / `AmdPowerXpressRequestHighPerformance`, already inside `#ifdef _WIN32` | **none** |
| `src/data_folder.cpp` | `_wgetenv(L"LOCALAPPDATA")` | small: `$XDG_DATA_HOME` or `~/.local/share` on Linux, `~/Library/Application Support` on macOS |
| `src/crash_handler.cpp` | 11 uses: `dbghelp`, `SetUnhandledExceptionFilter`, minidumps | medium: a `sigaction` handler with `backtrace`, or lean on the SDK's own crash reporting |
| `src/open_launcher.cpp` | 4 uses: `ShellExecute`-style hand-off | small: `xdg-open` / `open`, or drop it until the launcher exists |
| `src/debug_watch.cpp` | 2 uses: `VirtualProtect` + a vectored exception handler | small: `mprotect` + `SIGSEGV`; **or leave it out**, it is a developer switch (`FIFAWC10_WATCH`) |
| `src/fps_overlay.cpp`, `perf_log.cpp`, `fifawc10_app.h`, all headers | none | **none** |
| `pc/fixes/*.cpp` | none | **none** |
| `pc/CMakeLists.txt` | `LANGUAGES CXX RC` and the `.rc` icon/version resource are unconditional | small: make `RC` and the resource `if(WIN32)` |
| `build.ps1`, `tools/setup_sdk.ps1`, `installer/package.ps1` | PowerShell throughout | replaced, not ported: see §5 |
| `launcher/` | WPF, `net10.0-windows` | out of scope for a first match; see §7 |

**Three source files and one CMake line.** That is the whole host-side Windows coupling.

## 3. The toolchain on each platform

**Read** from both SDK trees and the project's `BUILDING.md`.

| Need | Windows (theirs) | Linux x86-64 (NixOS) | macOS ARM64 |
|---|---|---|---|
| Compiler | LLVM clang 18+ | clang; the SDK **refuses** anything but Clang (`FATAL_ERROR`) | AppleClang 16+ / Xcode 16+ at v0.10.1, **17+ / Xcode 26+** at v0.11.0 |
| Generator | Ninja | Ninja | Ninja |
| Renderer | Direct3D 12 | **Vulkan** (on by default on `UNIX AND NOT APPLE`) | Vulkan through **MoltenVK** |
| SIMD | SIMDe | SIMDe | SIMDe — the same source builds on ARM64 |
| Platform string | `win-amd64` | `linux-x64` / `linux-arm64` | `mac-arm64` |
| Resource compiler | `llvm-rc` | not needed | not needed |
| Crash reporting | `dbghelp` | `backtrace` / the SDK's | the SDK's |
| Python | 3.9+ with `cryptography` | same, in the Nix shell | same |
| LZX decompression | `lzxdec.exe` built from `tools/lzxdec/lzxdec.c` | the same C file, built natively | the same |

`REX_PLATFORM` already names `linux-x64`, `linux-arm64` and `mac-arm64` in both SDK trees
(**read**). Nothing in the platform layer has to be invented.

**Open question [I]**: whether the SDK's Vulkan backend has ever been run under MoltenVK. MoltenVK
is a Vulkan 1.2-class implementation; features the Xenos backend may ask for (geometry shaders,
`standardSampleLocations`, sparse binding, 64-bit atomics) are not all present on Metal. This is the
largest unknown of the macOS leg and §7 schedules it as a measurement, not an assumption.

## 4. Keep the pinned SDK, or move to a newer one?

**The recommendation is: keep `bd833a2` as the baseline, and carry the Vulkan fixes onto it.**

| | Keep `bd833a2` + fixes | Move to `v0.11.0`+ |
|---|---|---|
| The eight patches | apply as they are (**read**: they are small and local) | each has to be re-based; `0001-build-usbcam-exports` is **already upstream** at v0.11.0 (**read**: `src/kernel/xboxkrnl/xboxkrnl_usbcam.cpp` exists) |
| The configuration | validated by a port that plays matches | unchanged, but any analyser change moves the function boundaries |
| §0.1's Vulkan bug | **must** be cherry-picked (`71275d3`, 15 lines) | already fixed |
| Codegen behaviour | one vector-math implementation | `vector_math` arrives in v0.11.0 with a per-instruction fast/exact choice, and `fast` **reproduces v0.10.1 exactly** for all nine instructions (**measured**, see `fifa2010wc` §75) — so this is not a behavioural change |
| Settings | flat names: `gpu_allow_invalid_fetch_constants` | renamed to `xenos.allow_invalid_fetch_constants`; `pc/src/fifawc10_app.h` would need both spellings |
| Risk | low; one known bug, one known fix | 334 commits of unknown interaction with a configuration that was tuned against the old analyser |
| Cost | days | weeks, with nothing to show for it on the first match |

The deciding argument is that **the goal is a first playable match on Linux**, and a 334-commit SDK
move buys nothing towards it while putting the only validated configuration at risk. Moving later,
once a match runs, is a separate and much safer decision.

**To carry onto the pin, in order:**

1. `71275d3` — the SPIR-V exponent-bias word. **Required** (§0.1).
2. A review of the other Vulkan fixes between `bd833a2` and `v0.11.0`, each judged on its own.
   **Done 2026-12-06, and it corrected this list**: `0d5178c` touches the **DXBC** translator only,
   so it is Direct3D and never belonged here; `8f83821` is a 197-line refactor reachable only if the
   title uses tessellation; `11539bc` is a real Vulkan fix for a symptom we have not seen; and
   `cf75b89` is a genuine defect at our pin — a per-fetch cache that skips requesting the shared
   memory range when a vertex fetch's address and size are unchanged, while it is the **contents**
   that go stale. Prepared as a backport and **not** registered (F-015).
3. Nothing else, until a match runs.

## 5. The two GPU settings this game needs

**Read** from `BUILDING.md` and `pc/src/fifawc10_app.h`. The app sets both itself, unless the
config file or the command line already did.

| Setting | Why, in the project's own words | At `bd833a2` | At `v0.11.0` |
|---|---|---|---|
| `execute_unclipped_draw_vs_on_cpu = true` | full-screen rectangles are drawn with clipping off; the renderer guesses their size from the scissor, which *"can claim the whole render target memory and wipe what the game drew earlier: the screen went black for seconds at a time in Training Ground"* | present; default **false** | present, renamed `xenos.execute_unclipped_draw_vs_on_cpu`; default **false** |
| `gpu_allow_invalid_fetch_constants = true` | *"Many of its textures are bound with fetch constants typed "invalid" (type 0), which the console samples like any texture. Without this they come out black, and each one logs a warning (over a thousand a second in places)."* | present, honoured by **both** the D3D12 and the Vulkan command processors (**read**: `src/graphics/vulkan/command_processor.cpp`) | present, renamed `xenos.allow_invalid_fetch_constants`; default **false** |

**Both are honoured on the Vulkan path, at both versions** (**read**). Neither is Direct3D-specific.
So the port inherits them for free — provided the app keeps applying them, which means
`ApplyGameGpuDefaults()` must be kept and, if the SDK ever moves, taught the new names.

This also answers a question the technical referential had left open: our own build never set either
of them (**measured**: our host configuration has four keys, and neither is among them), and both
default to false. See §6.

## 6. Reusing the technical referential (`fifa2010wc`)

Worth taking, in rough order of value:

| From | What | Why |
|---|---|---|
| Nix | `flake.nix`, the SDK derivation with its ordered patch list, the dev shell | reproducible builds are the one thing this project has that upstream does not; it replaces `setup_sdk.ps1` and `build.ps1` steps 1 and 3 |
| Data protection | the pre-commit proprietary-data check, the private-folder split, `tools/private_project.py` | no game data, no generated code, no XEX in the repository — the same rule upstream states but does not enforce |
| Git controls | the branch and commit checks, the decisions audit (`tools/decisions_audit.py`) | cheap, already written, already green |
| Disc handling | `tools/iso_identify.py` and the J0 identification report | the hash question of §0.2 is exactly what it is for |
| CI | the GitHub Actions workflow running `nix flake check` | with the load-case deadline fix (`0055`) already understood |
| SDK patch | `0001-function-table-base`, our v0.11.0 rebase of their `0003` | only if the SDK ever moves; at `bd833a2` theirs applies |

**Not** to be taken: the thirty-odd J4 diagnostic patches (`0022`–`0055`), the private drive (O-3),
the reduced harness, and the autofix overlay. They exist to investigate a problem this fork is meant
to avoid having.

### 6.1 Two measurements from the referential that bear on this fork

Both belong here because they are the reason the pivot is sound.

1. **`vector_math = fast` is not a regression.** All nine instructions' fast paths emit, character
   for character, what v0.10.1 emitted as its single implementation (**measured**: `vmaddfp`,
   `vnmsubfp`, `vmsum3fp128`, `vmsum4fp128`, `vrefp`, `vrsqrtefp`, `vexptefp`, `fres`, `frsqrte`).
   The working Windows port runs that code and renders players. A synthetic divergence from the
   `exact` path remains real, but it cannot be *the* cause of absent players on its own.
2. **The autofix seeds shred the game's functions.** The referential's configuration carries
   **5 373** extra function starts beyond this project's thirteen; **1 045** of them sit four bytes
   from their neighbour, and in the generated code **1 146** functions are a single instruction that
   tail-calls the address four bytes later — a function body cut at an arbitrary point (**measured**).
   Of 103 442 generated functions, **13 074** are two instructions or fewer. This is the
   consequence of §0.2: an analysis configuration taken from another image, patched into compiling
   by seeding every refused branch target.

## 7. Risks, in the order they can stop us

| | Risk | Why it is credible | What settles it |
|---|---|---|---|
| R1 | **The disc version** (§0.2) | hashes differ; the configuration is tied to the other image; our own audit already ruled that it *"cannot be assumed valid"* | §0.2's arbitrage: obtain the exact disc, or revalidate the configuration against ours |
| R2 | **MoltenVK feature gaps** (§3) | the Xenos Vulkan backend was written against desktop Vulkan; Metal lacks geometry shaders and more | build the SDK's Vulkan backend on macOS and read what it asks for — a measurement, not a guess |
| R3 | Vulkan path less exercised than D3D12 | §0.1 is one proven instance; there may be others | run on Linux early and often; the SDK's `dump_shaders` and the GPU log are already there |
| R4 | Large-code-model linking | the SDK sets `-mcmodel=large` on Linux x86-64 for 35 MB+ recompiled executables, and **not** on Apple (**read**) | watch the macOS link step; ARM64 has its own addressing limits |
| R5 | The launcher | WPF is Windows-only; the game hands off to it when no copy is set up | §8: not needed for a first match |
| R6 | Audio and input backends | SDL3 in the SDK, so portable in principle [I] | first run will say |

## 8. What is explicitly out of scope for now

The launcher, packaging and distribution. The first goal is a match running on Linux from a copy the
user already has, started from a command line. Avalonia UI is the obvious candidate to replace WPF
later — it is cross-platform, XAML-based, so `MainWindow.xaml` and `Theme.xaml` are a starting point
rather than a rewrite — but nothing about it is to be built until a match runs
(`docs/ARCHITECTURE.md` §5).
