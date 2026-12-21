# LOT-05C-D: the A-candidate plus patch 0107, the halving of shader-written (oDepth) float24 depth
# on the Vulkan path, back-ported from upstream ReXGlue aee7113c (#794)
# (docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md).
#
# An override of the A-candidate, never an edit of it: nix/rexglue-sdk-candidate-a.nix, its patch
# list and tools/check_candidate_a.py are not touched, so the A-candidate keeps its store path and
# stays the build every measurement so far was taken on (tools/check_candidate_a.py evaluate).
# The patch sits in a folder of its own, patches/rexglue-sdk-candidate-a-depth/, so that nothing
# that lists the A-candidate's folder sees it.
#
# 0107 touches src/graphics/pipeline/shader/spirv_translator_rb.cpp and the unit tests only:
# never an installed header, a template or the code generator, so the game's generated text
# cannot change (tools/check_candidate_a.py patches --dir ..., tools/check_depth_fix.py patch),
# and the installed trees of A and A+0107 differ only in the Xenos GPU module and the build's own
# records (tools/check_depth_fix.py installed, run in CI).
{
  lib,
  rexglue-sdk-candidate-a,
}:

let
  patch = ../patches/rexglue-sdk-candidate-a-depth/0107-halve-shader-written-float24-depth-on-vulkan.patch;

  # The tests 0107 adds, in a test program of its own (spirv_translator_tests), required by name.
  depthTests = [
    "unit.float24 odepth: host render targets halve an exported float24 depth as the viewport does"
    "unit.float24 odepth: the halving depends on the float24 depth flag alone"
    "unit.float24 odepth: with conversion in the pixel shader the written depth is not halved twice"
    "unit.float24 odepth: a shader that does not write depth is not changed"
    "unit.float24 odepth: the fragment shader interlock path is not changed"
  ];
  added = builtins.length depthTests;

  # The A-candidate's figures, as nix/rexglue-sdk-candidate-a.nix writes them: the eleven-patch
  # figures plus its sixteen tests. The override fails to evaluate if they are not found.
  aFigures = "--total 1698 --passed 1689 --skipped 4";
  aCounts = "--count ppc.=1462 --count unit.=236";
  figures = "--total ${toString (1698 + added)} --passed ${toString (1689 + added)} --skipped 4";
  counts = "--count ppc.=1462 --count unit.=${toString (236 + added)}";

  # Exactly once: found neither zero times (the figures moved) nor twice (the wrong one replaced).
  replaceOnce =
    from: to: text:
    assert lib.assertMsg (builtins.length (lib.splitString from text) == 2)
      "rexglue-sdk-candidate-a-depth: '${from}' is not in the A-candidate's check phase exactly once";
    builtins.replaceStrings [ from ] [ to ] text;
in
rexglue-sdk-candidate-a.overrideAttrs (old: {
  version = "0.10.1-candidate-a-depth";

  patches = old.patches ++ [ patch ];

  # The A-candidate's own source check runs first (the full variant, 0201 absent), then this one:
  # the halving is there, after the conversion branch and never with it, and D3D12 is untouched.
  postPatch = old.postPatch + ''
    python3 ${../tools/check_depth_fix.py} source --source . --expect present
  '';

  checkPhase =
    replaceOnce aCounts
      "${counts} ${
        lib.concatMapStringsSep " " (name: "--require-passed ${lib.escapeShellArg name}") depthTests
      }"
      (replaceOnce aFigures figures old.checkPhase);

  postInstall = old.postInstall + ''
    printf '%s\n' ${lib.escapeShellArg (baseNameOf patch)} >> "$out/share/rexglue-sdk/patch-set.txt"
  '';
})
