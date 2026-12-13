# LOT-06 — macOS on Apple Silicon: the preparation

Prepared 2026-12-07 (`docs/DECISIONS.md` F-038), on the owner's order: *"Prépare LOT-06 pour macOS
Apple Silicon, sans commencer son implémentation."*

**Its place in the order** (the owner, 2026-12-07, F-041): *"LOT-06 macOS devient la priorité après
la stabilisation Linux."* And, the same day (F-044): *"Après la clôture de LOT-05B, la priorité
absolue devient LOT-06 : le portage natif sous macOS Apple Silicon."* It is what comes next, it is
still not started, and nothing peripheral is to be opened before it. The Windows CI validation of
arbitrage 9 comes **after** this lot and before LOT-07, not here. The validation of the
A-candidate's back-port 0104 on **Direct3D 12** goes with that Windows validation (the owner,
2026-12-13, F-097); on macOS only its Vulkan half can apply, as on Linux.

**Nothing in this document has been built, run or changed.** There is no Apple machine in the
environment it was written from. Every statement about macOS below is a **reading of the pinned
SDK's source** (`bd833a2`, a tree identical to `v0.10.1`) or of this repository, and is marked as
such. No preset was added, no file outside `docs/` was touched for this lot.

It supersedes `docs/LOT-02_PROTOCOL.md` §3, which was a first reading made before a match had run
on Linux; what that section got right is carried over, and two things it got wrong are corrected
in §2.

## 0. The frame

| | |
|---|---|
| Goal | the same game, from the same copy and the same configuration, playing a match on an Apple Silicon Mac |
| Reference | the Linux milestone `first-playable-match-linux-20261207` (F-031). macOS is judged against it, and nothing done for macOS may change it |
| **The SDK does not move** | the mandate rules out a major version change. macOS is attempted on the pin, with the same eleven patches. If the pin cannot do it, that is the lot's finding — §5 |
| Backports | allowed one by one, as 0009 and 0010 were: a named upstream commit, a stated defect, its own check (F-003). A programme of them is a version change by another name and is not allowed |
| Depends on | LOT-05B: patch 0011 confirmed with the game (Trial 0), and the Linux campaign's figures, which are what macOS will be compared with |

**Note of 2026-12-13 (F-093, arbitrage 9)**: the owner decided that **the SDK for macOS is chosen
after the A- and B-candidates of LOT-05C have been compared**. The row *"The SDK does not move"*
above is therefore **no longer settled**: it stands as this file's original frame, and the choice
between the pin (with the A-candidate's patches) and v0.14.0 is reopened, on the comparison's
evidence. For macOS, the study noted that v0.14.0 carries upstream's own macOS work, which weighs for
it (`docs/LOT-05C-A_SDK_STUDY.md` §13, row 9). Nothing of LOT-06 is started.

## 1. What the pin already has for macOS  *(read)*

More than the first reading credited.

| Area | What is there | Where |
|---|---|---|
| Presets | `mac-arm64` and `mac-amd64`, Ninja Multi-Config, `-march=armv8-a`, `CMAKE_OSX_ARCHITECTURES=arm64` | the SDK's `CMakePresets.json` |
| Compiler floor | AppleClang 16 — Xcode 16 — enforced at configure time; Objective-C and Objective-C++ enabled on Apple | the SDK's `CMakeLists.txt` |
| Code model | `-mcmodel=small` everywhere but Linux x86-64, with the reason written down: *ld64 on macOS 15+ rejects the text relocations `-mcmodel=large` produces* | same |
| Guest code on ARM64 | SIMDe throughout, so the generated C++ needs no x86 intrinsic | `include/rex/ppc/intrinsics.h` |
| Faults | an ARM64 branch of the POSIX exception handler, with Darwin's thread state, and an ARM64 load/store decoder for the MMIO handler | `src/core/exception_handler_posix.cpp`, `src/system/mmio_handler.cpp` |
| **16 KB pages** | an explicit compensation for hosts whose granularity is coarser than 4 KB, naming macOS arm64 | `include/rex/system/xmemory.h`, `PhysicalHostOffset` |
| Memory mapping | Mach calls beside `mmap`, and a path for the absence of `MAP_FIXED_NOREPLACE` on macOS | `src/core/memory_posix.cpp` |
| Vulkan | **MoltenVK and the Vulkan loader are vendored and pinned**, and staged beside the host — loader, MoltenVK, the ICD file — with an `@executable_path` run path | `thirdparty/moltenvk`, `cmake/rexglue_vulkan_stack.cmake`, `cmake/rexglue_helpers.cmake` |
| Window and input | a macOS surface beside the Linux and Windows ones; the rest is SDL3 | `src/ui/surface_mac.cpp` |
| Module loading | patch 0011 resolves `lib<name>.dylib` beside the executable through `_NSGetExecutablePath` | F-032 |

And in this repository: the data folder already has its `~/Library/Application Support` branch;
`crash_handler.cpp` and `debug_watch.cpp` keep upstream's no-op outside Windows; the `RC` language
and the icon are inside `if(WIN32)`.

**None of it has been compiled by us.** A branch that exists in the source is a branch someone
wrote, not a branch that works at this commit.

## 2. What is known to be missing or wrong, from reading alone

| | Finding | Consequence |
|---|---|---|
| 1 | `tools/binutils` holds the PowerPC assembler as **Linux x86-64 ELF** and Windows `.exe` files. Nothing for macOS | the PPC instruction tests cannot assemble their fixtures on a Mac. On Linux this was F-008 and `autoPatchelf` solved it; here there is no binary to patch |
| 2 | `tests/ppc/CMakeLists.txt` compiles the test runner with `-msse4.1 -mssse3`, unconditionally | **new**: on ARM64 those flags are refused, so the PPC tests would not build there even with an assembler. `LOT-02_PROTOCOL.md` §3.3 saw the first obstacle and missed this one |
| 3 | `tests/CMakeLists.txt` adds the unit tests and the PPC tests together, under one option | to get the unit tests without the PPC ones, the build has to be told — a change to the SDK's CMake, i.e. a patch, or a build of the unit target alone |
| 4 | The game's `pc/CMakePresets.json` has Windows and `linux-x64` presets and **no `mac-arm64`** | to be added in the lot, not before |
| 5 | `flake.nix` builds for `x86_64-linux` only, and the derivation is Linux through and through: `autoPatchelf`, GTK, Wayland | `docs/ARCHITECTURE.md` §4 already planned macOS **outside Nix**, on CMake presets. Whether to keep that is arbitrage B of §6 |
| 6 | **The expected test figures on macOS are unknown**, and F-010's sentence that the four time failures are *"specific to Linux and macOS"* was an inference for macOS | the overflow F-010 measured comes from a system clock that ticks in nanoseconds. Apple's standard library ticks in **microseconds**, which reach 1601 without overflowing — so those four tests may well **pass** on macOS. Not known until run; the figures for macOS are to be set from a measurement, never copied from Linux |
| 7 | `LOT-02_PROTOCOL.md` §3.1 said the SDK sets `-mcmodel=large` *"on Linux x86-64 and not on Apple"* and left it as an open question | it is a decision upstream made and explained (§1). What stays open is whether a module this size links under it — §3, U4 |

## 3. What only a machine can answer

Ordered by what each one blocks.

| | Unknown | Why it is open | It blocks |
|---|---|---|---|
| U1 | Do the eleven patches **compile** on macOS? | they apply anywhere — a patch is text — but 0004 (vblank timing), 0005, 0006, 0007, 0008, 0010 and 0011 were only ever compiled on Linux, and upstream's eight on Windows | everything |
| U2 | Do the SDK's unit tests pass, and which do not? | finding 6 | the baseline every later claim is counted against |
| U3 | Does the code generator give **the same generated code** on macOS as on Linux? | nothing says the output depends on the host, and nothing has shown that it does not | whether macOS runs the same guest code as the reference, or merely similar code |
| U4 | Does a module of this size **link** on ARM64? | on Linux the game module is a 170 MB shared object. An ARM64 direct branch reaches ±128 MB; beyond that the linker must insert islands. Under `-mcmodel=small`, unmeasured | the executable |
| U5 | What does the Vulkan backend ask for that MoltenVK refuses? | read once (below); the device-creation log is the only authority | the first frame |
| U6 | Does the guest's memory behave on **16 KB pages**? | the SDK compensates for one known case (§1). Whether write watches and protections that the guest expects at 4 KB survive a 16 KB host is not something a reading settles | boot, and the two GPU settings' own paths |
| U7 | Are the two graphics settings honoured on this path? | `ApplyGameGpuDefaults()` is portable C++; the log line is read, never assumed (`docs/GRAPHICS_SETTINGS.md`) | whether a black screen means anything |
| U8 | Do the five 0011 tests run as written on macOS? | two of them set `DYLD_LIBRARY_PATH`; macOS strips that variable for protected system binaries. The tests start their probe through CMake, which is not one — but that is a reading | whether 0011 is tested there or only compiled |
| U9 | Sound, input and window under SDL3 on macOS | untried | the campaign, not the first frame |

### The Vulkan features, as read on 2026-12-06

Carried over from `LOT-02_PROTOCOL.md` §3.2, unchanged and still unbuilt:

| Feature | On MoltenVK | The SDK's own fallback |
|---|---|---|
| `geometryShader` | **absent** | `vulkan_require_geometry_shader`, and a pipeline that declines itself — it degrades rather than refusing |
| `sparseBinding` and the sparse residency features | **absent** | an explicit non-sparse buffer path in `shared_memory.cpp`, at the cost of committing the whole arena |
| `tessellationShader` | partial, emulated | unknown |
| stores and atomics, independent blend, clip and cull distance, depth clamp, anisotropy | present | — |

A fallback that exists is not a fallback that has run. On Linux none of these paths was exercised,
because the Linux driver offered the features.

## 4. The order of measurements

Each step has one question and a stop criterion. **A step is not started until the one before it
has an answer on record.** None of them is authorised by this document.

| | Step | Question | Done when | Stop if |
|---|---|---|---|---|
| M0 | The machine | which Mac, which macOS, which Xcode; where the private environment lives on it | recorded | the compiler is under AppleClang 16 |
| M1 | The SDK, tests off | do the pin and the eleven patches configure and build with `mac-arm64`? | it builds, or the first error is recorded verbatim | an error whose fix is not local to a patch of ours — §5 |
| M2 | The unit tests | which run, which pass, which fail, which are skipped — **by name** | a verdict list like the Linux one (F-014), and expected figures written from it | — a result either way |
| M3 | The PPC tests | can they be had on macOS at all? | arbitrage C of §6 is decided with the facts of findings 1 and 2 | never: this step does not block the lot, it bounds what the lot can claim |
| M4 | The generated code | is it byte for byte the Linux one? | the two module fingerprints, computed as the milestone's were, are compared with the milestone's | they differ: then find out why before building on it |
| M5 | The game | does it compile and link, with a `mac-arm64` preset added? | an executable and a module with no undefined symbol | the link fails for size (U4) |
| M6 | The device | what does MoltenVK refuse, and which fallback does the SDK take? | read from the log of a start that goes no further than device creation | a required feature with no fallback |
| M7 | First launch | the sequence of `LOT-02_PROTOCOL.md` §2bis, phases A to D | the owner reaches the main menu | a fault loop; a setting that did not take |
| M8 | First match | phases E and F | **the owner says so** | — |
| M9 | The campaign | `docs/LOT-05B_VALIDATION.md`, on macOS | each trial has a verdict | — |

M1 to M6 need the machine and not the owner at the screen. M7 onwards need the owner, under the
same rules as on Linux: they play, the assistant reads logs and never looks at the image.

**The same discipline as LOT-01.** No function seed, no setting, no patch is added *to make a step
pass*. A step that does not pass is reported with what it showed (F-024).

## 5. What would stop the lot

| | Condition | Why it stops rather than gets worked around |
|---|---|---|
| S1 | A defect of the pinned SDK on macOS whose upstream fix is not a commit that can be backported alone | the only other route is moving the SDK, which the mandate forbids. The lot then reports the defect and the version that fixes it, and waits for a decision |
| S2 | A Vulkan feature the backend requires, MoltenVK lacks, and no fallback covers | same: the fix lives in the renderer |
| S3 | The generated code differs between Linux and macOS for a reason that is not understood | the port would be running different guest code than the validated one, with no way to say what a difference on screen means |
| S4 | The guest's memory model cannot be made to hold on 16 KB pages at the pin | same as S1 |
| S5 | Anything that would require changing the Linux milestone, the old port, or the reference configuration | never done |

Stopping is a result. *"The pin cannot run this game on Apple Silicon, for this reason, fixed
upstream in that version"* is a complete answer to LOT-06 and the input to the next decision.

## 6. Arbitrages for the owner, before anything starts

| | Question | What depends on it | Our recommendation |
|---|---|---|---|
| A | Which machine, and is it available for builds without the owner present? | M1 to M6 can run unattended only if it is | the owner's call |
| B | Nix on macOS, or the SDK's own CMake presets outside Nix? | reproducibility of the macOS SDK build. Outside Nix there is no store path and no `--rebuild`, so notion 1 of `docs/REPRODUCIBILITY.md` would have no instrument on macOS | **presets first**, to get an answer to M1 cheaply; decide on Nix once it is known that the pin builds at all |
| C | The PPC instruction tests on macOS: build a VMX128-capable assembler from source, patch the test build, or go without? | whether 1 462 instruction tests back the macOS build | **go without, and say so**, for the first pass: the generated code being identical to Linux's (M4) carries most of what those tests would. Revisit if M4 fails |
| D | Is `mac-amd64` — Intel, or Rosetta — in scope? | nothing, unless asked | **no**: the mandate says Apple Silicon |
| E | Does macOS wait for the whole Linux campaign, or only for Trial 0? | the calendar | **Trial 0 and the rebuild verdict at least**: they are what make the Linux side a fixed thing to compare with |

## 7. What must not be done under this lot

- no major version change of the SDK, and no series of backports standing in for one;
- no change to the Linux milestone, to the old port, or to upstream's `pc/config`;
- no seed, setting or patch added to get past a step;
- no claim about macOS from a reading — every row of §1 stays "read" until a build says otherwise;
- nothing of the game, of the generated code or of a private path in this repository, on any
  platform;
- no merge before the review's reserves are closed and the Linux validation is done (F-041).
