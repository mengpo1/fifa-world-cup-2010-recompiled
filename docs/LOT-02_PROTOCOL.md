# LOT-02 — Validating an edition, the first recompilation, and macOS

Prepared 2026-12-06, when nothing in it had been executed: no disc bought, no guest code generated,
no game run.

**State on 2026-12-07** — this document is kept as the protocol it was, with its outcome recorded
here rather than rewritten into it:

| Section | What became of it |
|---|---|
| §1, validating a candidate disc | **not used.** The purchase was abandoned (F-020): our own 0.0.0.3 copy is kept and its configuration rebuilt. §1.1bis and the extraction chain were used, on our own image |
| §2, the first recompilation | **carried out** on our edition, with a configuration re-derived from it rather than upstream's (F-017, F-022 to F-027) |
| §2bis, the first launch | **carried out twice** on 2026-12-07; the second reached a match the owner validated (F-028, F-029) |
| §2ter, the remaining obstacles | items 4, 5, 7 and 8 have been answered — 5 and 8 by the generation and the build, 4 and 7 by the launches; 1 and 2 are still unexercised on Linux and are what LOT-06 will meet |
| §3, macOS | **superseded** by `docs/LOT-06_MACOS_PREPARATION.md` |

"LOT-02" in this file's name is the label of the mandates that ordered it. In the numbering of
`docs/ROADMAP.md`, which is the official one, its content belongs to LOT-01, LOT-04 and LOT-05.
The validation that follows the first match is `docs/LOT-05B_VALIDATION.md`.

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

*Overtaken, and kept as it was written: the purchase was abandoned (F-020), the request was never
sent, and neither upstream is contacted (F-043, F-044). That document is now an internal note.*

### 1.1bis Getting the disc into the environment

**This needs the owner.** There is no optical device in this environment — `/dev/sr*` and
`/dev/cdrom` are absent, nothing of that kind is mounted, and the only image present is the one
already studied. So the DVD has to be turned into a file first, and that file must land in the
private environment, never in a repository.

| | |
|---|---|
| Where it goes | `$WC2010_PRIVATE_DIR/iso/` — the same place as the existing image |
| Read it with | an optical drive attached to this machine (`/dev/sr0` appears), or ripped on another machine and copied in |
| Rip command | `dd if=/dev/sr0 of=$WC2010_PRIVATE_DIR/iso/<a new name>.iso bs=2048 status=progress` |
| Do not overwrite | the existing `fifa2010wc.iso`; a second name keeps both copies comparable |
| Expected size | about 6 to 7.9 GiB for an XGD2 image |

An XGD2 disc read on a PC drive usually yields only the video partition unless the drive is one of
the few that can read the full layout, so a short or unreadable image is a known outcome rather than
a mistake. `tools/stage_edition.py` says which it is immediately: it looks for the game partition at
each of the four known offsets and refuses the image if it finds none.

### 1.2 After it arrives — the acceptance test, in order

Each step either passes or stops the protocol. Nothing is generated until step 5 passes.

| | Step | Pass condition | If it fails |
|---|---|---|---|
| 1 | Extract and judge in one step: `python3 tools/stage_edition.py --image <the new .iso> --into $WC2010_PRIVATE_DIR/game-<edition>` | it names the game partition, extracts both modules at the sizes the image declares, and prints a verdict | it refuses: the image holds no game partition, or a module is missing or truncated. Stop |
| 2 | Read its report: title id, media id, both versions, region flags | title id `454108E4`; the rest recorded whatever they are | nothing fatal; these are the fields upstream never published, so they are new information either way |
| 3 | **SHA-256 of both modules**, in the same report | `default.xex` = `D0DF5465…337D` **and** `fifadllzf.xex` = `462676F9…905D` | **this is the decisive test.** If either differs the disc is not the one; the report says so and exits 1 |
| 4 | Load geometry, in the same report | `default.xex` at `0x82000000`, image `0x1F0000`, ending `0x821F0000`; `fifadllzf.xex` at `0x82300000` | should follow from step 3; a mismatch would mean the hashes were computed over something else |
| 5 | Three address spot-checks against the configuration, before any codegen | the thirteen instructions of `LOT-01_EXECUTABLE_COMPARISON.md` §3.5 sit at **their** published addresses, with **no** `+0x600`; the `0x6C6D0` allocation is in a function starting at `0x82C9A4B0`; `0x8211A170` is a function start | step 3 passed but the code moved: the hashes would then not identify the build, which should be impossible — investigate before generating anything |

Step 5 is the one that earns the purchase: it checks the **configuration**, not just the file, and it
is exactly the test our copy fails.

**The chain is validated, on both kinds of data.** On synthetic data: `tools/test_stage_edition.py`
builds an XDVDFS image with a volume descriptor, a root directory and two synthetic XEX modules, and
requires the chain to walk it, extract both byte for byte, report their header fields and refuse a
malformed image, a missing module and a non-existent output directory. On real data: run against the
image already in the environment, the chain extracts two files **byte-identical** to the modules
staged there months ago, and returns the expected *not the published edition*.

That last point settles a doubt of §3.1: since upstream's own walker yields exactly the bytes we
already had, the hash difference is a difference of **disc content**, not of extraction method.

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

## 2bis The first-launch validation, from boot to a match

Prepared. **Not run**: the owner's availability is a precondition, like every run.

### 2bis.1 Before anything starts

| | Check | Why it comes first |
|---|---|---|
| 1 | the acceptance test of §1.2 passed through step 5 | otherwise the addresses do not fit and a failure says nothing |
| 2 | `nix build .#rexglue-sdk` green, 1 677 tests, 1 668 passed, the five known failures by name — the figures of the ten-patch build, which is `.#rexglue-sdk-ten` since 0011 (F-031); the current build's are 1 682 and 1 673 (F-032) | F-009, F-012 |
| 3 | the generated code was produced with **no seed added** (§2.2) | a seed hides the question it was added to answer |
| 4 | the two graphics settings are **on**, read from the app's own log line, not assumed | `docs/GRAPHICS_SETTINGS.md` §1 |
| 5 | every game file is under `$WC2010_PRIVATE_DIR` | governance; `tools/check_no_game_data.py` proves the repository is clean, not the disk |

### 2bis.2 The sequence, and what each step decides

The owner drives. The assistant watches the log and never looks at the image (that rule is carried
over from the technical referential and still holds).

| Phase | What the owner does | What is checked | If it fails |
|---|---|---|---|
| A | start the executable | a window appears; the log carries *unclipped draws on CPU=true, invalid fetch constants=true* | read the log before anything else: a setting that did not take makes the rest uninterpretable |
| B | wait through the boot | no access violation, no fault loop; the module `fifadllzf.xex` resolves | upstream's `pc/fixes/boot_fixes.cpp` hook exists for one known boot fault; check it is compiled in |
| C | the language and title screens | drawn, and the controls move the selection | input is SDL3; a dead pad is a backend question, not a rendering one |
| D | the main menu, then **Kick Off** | team selection reachable | upstream's patch `0008` and the save enumeration are on this path |
| E | the kick-off | **the pitch is drawn, the players are visible, they animate, and the controls move a player** | this is the objective |
| F | a minute of play | no stall, no black screen lasting seconds | a long black screen is what `execute_unclipped_draw_vs_on_cpu` exists to prevent (`GRAPHICS_SETTINGS.md` §3.1) |

### 2bis.3 What is recorded, and by whom

| | Record | Source |
|---|---|---|
| the settings in force | the app's log line | the log |
| warnings about invalid fetch constants, split vertex and texture | counted from the log | the log |
| draws submitted and dropped | the GPU log at debug | the log |
| frames per second | `FIFAWC10_PERF_LOG=1` — **which writes nothing on a Release build against the pinned SDK** (F-051); `tools/summarise_present_log.py` reads the rate from the log's presentation lines instead | the log |
| **the players, their animation and the controls** | **the owner's own words** | the owner |

The last line is the only one that can answer phase E, and it is not the assistant's to answer.

### 2bis.4 What a success would and would not prove

It would prove that this edition, this configuration, this SDK with its patches — nine when this
was written, ten at the launch — and this renderer reach a playable match on Linux. It would **not**
prove anything about the old port's absent players.

**Corrected 2026-12-07 (F-035).** This paragraph first said the old port's build *"has a different
disc"*. **That was false**: both ports are built from the same disc, our 0.0.0.3 copy. What differs
is the configuration — the old port's was not derived from that image — the SDK version, the patch
set and 5 373 extra seeds. The conclusion stands for that reason and not for the one first given:
the two builds differ by several variables, so they are not an experiment with one.

## 2ter Obstacles that remain, disc or no disc

Ordered by what could stop a first match. Each says whether the disc changes it.

| | Obstacle | Depends on the disc? | State |
|---|---|---|---|
| 1 | the Vulkan backend is far less exercised than Direct3D 12 in this SDK, and `0009` is one proven instance of what that costs | **no** | one defect found and backported; `docs/FEASIBILITY.md` §4 lists four more upstream Vulkan fixes whose contents have **not** been read |
| 2 | `vulkan_require_geometry_shader` and the sparse shared-memory path are untested here | **no** | both have a declared fallback in the SDK; neither has been exercised |
| 3 | the five known test failures | **no** | bounded and understood (F-010); dates only |
| 4 | SDL3 audio, input and window backends under Wayland or X11 | **no** | untried; the first launch is the measurement |
| 5 | `-mcmodel=large` and a 35 MB+ recompiled binary at link time on Linux | **no** | the SDK sets it for Linux x86-64; unexercised until a real generation |
| 6 | the launcher does not exist on Linux, so `game_data_root` must come from the config or the command line | **no** | handled: the POSIX branch prints what to do |
| 7 | whether this game's fetch constants are typed invalid **in the new image** | **yes** | unknown; phase A's log answers it |
| 8 | whether codegen accepts the upstream configuration with **zero** added seeds | **yes** | the whole point of step 5 and §2.2 |
| 9 | the time-conversion defect reaching a date the game shows | **no** | deferred by the owner unless it blocks |

Items 1, 2, 4 and 5 are the ones worth attacking while the disc question is open, and 1 is the only
one with a known lead.

## 3. macOS on Apple Silicon — feasibility, not a commitment

**Superseded by `docs/LOT-06_MACOS_PREPARATION.md`** (2026-12-07), which carries this reading
forward, corrects two points of it — the code model in §3.1 is a decision upstream explained, not
an open question, and §3.3 missed that the PPC tests are compiled with x86 flags — and orders the
measurements. What follows is kept as written.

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
