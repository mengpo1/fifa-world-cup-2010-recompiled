# Architecture of the multiplatform port

A proposal, not a built thing. It follows from `docs/FEASIBILITY.md`: the host side is small, the
SDK already knows all three platforms, so the architecture's job is to **keep the Windows build
working while adding two platforms**, not to restructure anything.

## 1. The principle

> One source tree, one CMake project, three platforms. Platform code lives behind a named interface,
> never behind an `#ifdef` in the middle of a function.

The original project is already close to this: `pc/CMakeLists.txt` guards `WIN32` for the executable
subsystem and for `dbghelp`, and `main.cpp` guards its GPU-vendor exports. The port extends that
discipline rather than introducing a new one.

## 2. Layers

```
   launcher (later)            WPF today, Avalonia candidate — §5
 ──────────────────────────────────────────────────────────────────
   pc/src                      the host app: 14 files, 3 with platform code
     platform/                 NEW: one header, three implementations
 ──────────────────────────────────────────────────────────────────
   pc/fixes                    two guest hooks, no platform code
   pc/config + manifest        analysis overrides, no platform code
 ──────────────────────────────────────────────────────────────────
   ReXGlue SDK                 pinned, patched; knows win/linux/mac already
     xenos GPU plugin            D3D12 on Windows, Vulkan elsewhere
     SDL3                        window, input, audio
 ──────────────────────────────────────────────────────────────────
   Nix (Linux)                 reproducible SDK + codegen + build
```

## 3. The platform seam

Three files need it (`FEASIBILITY.md` §2). The proposal is one small header per concern, with the
implementation chosen by CMake, so no file holds two platforms' code:

| Concern | Interface | Windows | Linux | macOS |
|---|---|---|---|---|
| Where user data goes | `DataFolder()` — already a function, already the only caller of the Windows API | `%LOCALAPPDATA%` | `$XDG_DATA_HOME`, else `~/.local/share` | `~/Library/Application Support` |
| Crash reporting | `InstallCrashHandler()` — already a function | `dbghelp` minidump | `sigaction` + `backtrace`, or the SDK's | the SDK's |
| Opening the launcher | `OpenLauncherIfNoGame()` — already a function | `ShellExecute` | `xdg-open`, or a message | `open`, or a message |
| Guest write watch | `StartDebugWatch()` — a developer switch | `VirtualProtect` + VEH | `mprotect` + `SIGSEGV` | same as Linux, or absent |

Every one of these is **already a named function with a header**. That is why the seam is cheap: the
work is writing three small `.cpp` files and letting CMake pick, not refactoring the app.

```
pc/src/platform/data_folder_win.cpp     data_folder_linux.cpp    data_folder_mac.cpp
pc/src/platform/crash_handler_win.cpp   crash_handler_posix.cpp
pc/src/platform/open_launcher_win.cpp   open_launcher_posix.cpp
pc/src/platform/debug_watch_win.cpp     debug_watch_posix.cpp
```

The existing `src/*.h` headers stay exactly as they are, so no call site changes.

## 4. Build and packaging

| | Windows | Linux | macOS |
|---|---|---|---|
| Entry point | `build.ps1` (kept) | **Nix** (`nix build`, `nix develop`) | CMake presets + a shell script |
| SDK | `tools/setup_sdk.ps1` clones, pins, patches, builds | a Nix derivation with the ordered patch list — taken from the technical referential | the same CMake path as Linux, outside Nix |
| Codegen | `rexglue` on the user's copy | the same, inside the dev shell | the same |
| Presets | `win-amd64-*` (kept) | `linux-x64-*` added | `mac-arm64-*` added |

`CMakePresets.json` gains presets rather than replacing the Windows ones, so a Windows contributor
sees no change. The `RC` language and the icon resource move inside `if(WIN32)`.

**Nix is the Linux path on purpose.** It is the one asset the technical referential has that upstream
does not, and it makes the SDK's pin, upstream's eight patches and this fork's backports a single
expression — one whose SDK output was measured bit-identical when built twice
(`docs/REPRODUCIBILITY.md` §2) — instead of a script that mutates a checkout.

## 5. The launcher, later

Today: WPF, `net10.0-windows`, `win-x64`, single file, 11 files including `MainWindow.xaml` and
`Theme.xaml`. It checks the copy of the game by SHA-256, holds every setting, writes
`fifawc10.toml` into the data folder, and offers updates from GitHub Releases.

The game only needs it when no copy is set up. So for a first match on Linux, the game reads a
`fifawc10.toml` the user wrote, and `OpenLauncherIfNoGame` prints what to do instead of launching
anything. **No launcher work is needed for a playable match.**

When the time comes, **Avalonia UI** is the candidate: cross-platform, XAML, so `MainWindow.xaml`
and `Theme.xaml` are a starting point and `Settings.cs`, `GameSource.cs` and `Updater.cs` are
plain C# that should move with little change. That is a judgement from reading the files, not a
commitment, and `docs/ROADMAP.md` puts it after the first match on both platforms.

## 6. What stays identical on all three platforms

Worth stating, because it is most of the project: the manifest, every file in `pc/config/`, both
files in `pc/fixes/`, the eight SDK patches, `fifawc10_app.h` including `ApplyGameGpuDefaults()`,
the FPS overlay, the perf log, and all of `tools/` except the two PowerShell scripts.
