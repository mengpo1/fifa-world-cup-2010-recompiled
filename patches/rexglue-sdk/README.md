# ReXGlue SDK patches

Base: [rexglue-sdk](https://github.com/rexglue/rexglue-sdk) at commit `bd833a2`.

`tools\setup_sdk.ps1` (run by `build.ps1` the first time) clones the SDK without CRLF conversion,
checks out that commit, applies these patches in order and builds it. By hand:

```
git clone -c core.autocrlf=false https://github.com/rexglue/rexglue-sdk
cd rexglue-sdk
git checkout bd833a2
git submodule update --init --recursive
git apply <this repo>/patches/rexglue-sdk/*.patch
cmake --preset win-amd64
cmake --build out/build/win-amd64 --config Release --target install
```

| Patch | What it does |
|---|---|
| 0001 build-usbcam-exports | Builds the USB camera kernel exports the game imports |
| 0002 find-module-by-file-name | Finds a module loaded by bare file name (`fifadllzf.xex`) |
| 0003 function-table-base | `function_table_base`: moves a module's dispatch table so `default.xex` and `fifadllzf.xex` don't collide |
| 0004 precise-vblank | Precise guest vblank timing (high-resolution timer instead of `Sleep(1)`) |
| 0005 disc-image-game-root | Lets `game_data_root` be an Xbox 360 disc image (`.iso`) |
| 0006 frame-rate-limit-and-swap-count | `frame_rate_limit` (the launcher's 30 fps option) and a count of presented frames for the FPS counter |
| 0007 dialogs-without-continuous-repaint | Overlays that only change with the game's frames don't keep the window repainting at the display's refresh rate |
| 0008 aggregate-enumerator-user-saves | `XamContentAggregateCreateEnumerator` also lists the signed-in user's saves when the game asks for any user, any content type, or the xuid cut to its low 32 bits (this game does that). The game found none, asked for the profile setup on every start and wrote a new save file each time |
| 0009 spirv-fetch-exp-adjust-word | Backport of upstream `71275d3`: the SPIR-V translator reads a texture fetch's exponent adjust from fetch-constant word 3, not word 4. Vulkan only (`docs/DECISIONS.md` F-003) |
| 0010 request-the-range-when-a-vertex-fetch-goes-out-of-sync | Backport of upstream `cf75b89`, both renderers: a vertex fetch slot is no longer marked in sync on an unchanged address and size without its shared-memory range being requested (F-021, F-034) |
| 0011 load-a-recompiled-module-from-the-folder-of-the-executable | `DynamicLibrary::LoadNamed`: on Linux and macOS a recompiled module is loaded from `<folder of the executable>/lib<name>.so` (`.dylib`) and from nowhere else; Windows behaviour unchanged. Adds five tests to the SDK's suite (F-032) |

0001 to 0008 are upstream's and were written for the Windows build. 0009 to 0011 were added by this
fork for the Linux port and **have only been compiled on Linux**: the Windows procedure above
applies every `*.patch` by glob, so it picks them up too, and nobody has built the SDK on Windows
with them yet. 0010 changes the Direct3D 12 command processor and 0011 adds two small functions to
`src/core/dynlib_win.cpp`; both were read, not compiled, on that side.

On Linux the patches are applied by `nix/rexglue-sdk.nix`, which builds three sets of them from the
same pin — `rexglue-sdk-nine` (0001–0009), `rexglue-sdk-ten` (0001–0010) and `rexglue-sdk`
(0001–0011) — and `tools/check_sdk_variant.py` tells a built SDK from another (F-031).
