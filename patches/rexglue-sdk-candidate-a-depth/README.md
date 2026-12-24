# Patch 0107: the float24 oDepth halving on Vulkan (LOT-05C-D)

One patch, applied **after** the A-candidate's six (`patches/rexglue-sdk-candidate-a/0101–0106`) by
`nix/rexglue-sdk-candidate-a-depth.nix`, flake attribute **`rexglue-sdk-candidate-a-depth`** (A+0107).
It is kept in this folder, **outside the A-candidate's own list**, so that the A-candidate's
derivation, patch set and store path do not change (`tools/check_depth_fix.py evaluate`). The owner's
mandate of 2026-12-21 (`docs/DECISIONS.md` F-100); the dossier is
`docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md`.

| | Patch | What it does |
|---|---|---|
| 0107 | `halve-shader-written-float24-depth-on-vulkan` | back-port of **one hunk** of upstream **`aee7113c`** (#794, 2026-12-18, `development` only): on host render targets, a pixel shader that writes depth (`oDepth`) to a float24 (`kD24FS8`) target has it scaled from guest 0…1 to host 0…0.5, as the viewport does for every other depth and as the Direct3D 12 path already did. An `else` of the float24 conversion branch, so never together with `depth_float24_convert_in_pixel_shader`'s conversion. Upstream's test, adapted, and four more, in a test program of its own (`spirv_translator_tests`) |

## The rules it keeps

* **Three files**: `src/graphics/pipeline/shader/spirv_translator_rb.cpp`, `tests/unit/CMakeLists.txt`,
  `tests/unit/graphics/spirv_float24_odepth_test.cpp` (`tools/check_depth_fix.py patch`), so only
  `src/` outside `src/codegen/` and `tests/` (`tools/check_candidate_a.py patches --dir
  patches/rexglue-sdk-candidate-a-depth`). No Direct3D 12 file, no installed header, no template, no
  code generator: the game's generated text cannot change.
* **Checked in the source before compiling** (`tools/check_depth_fix.py source --expect present`), and
  its five tests **required by name** in the derivation's check phase.
* **The installed trees of A and A+0107 differ only in the GPU module** and the build's own records
  (`tools/check_depth_fix.py installed`, in CI).
* Nothing of the port is built against it, and no session is run with it, without the owner's
  authorisation.

## Licence and attribution

Adapted from ReXGlue `aee7113c` (BSD 3-Clause, the SDK's licence), Rien G, co-authored by Tom; the
patch's header and the code comment name the commit. The test is adapted from that commit's
`tests/unit/gpu/spirv_translator_test.cpp`.
