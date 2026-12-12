# Builds a stand-in for the game against the installed SDK and makes it load a module.
#
# The SDK's own test suite tests DynamicLibrary::LoadNamed inside the SDK's build tree, where
# the runtime library sits beside the test program. An installed SDK is not like that: the
# runtime is in the SDK, the host executable and its recompiled module are somewhere else,
# and that is the geometry in which the first Linux build failed to load its own module
# (docs/DECISIONS.md F-029, F-030). This derivation reproduces that geometry with no game in
# it -- nix/sdk-consumer-check/ is three small files -- and runs it in the sandbox, where
# LD_LIBRARY_PATH is unset by this script and checked by the program.
#
# It is a check, so its output is only the transcript of the two runs.
{
  lib,
  llvmPackages_20,
  cmake,
  ninja,
  pkg-config,
  vulkan-headers,
  vulkan-memory-allocator,
  rexglue-sdk,
}:

llvmPackages_20.stdenv.mkDerivation {
  pname = "rexglue-sdk-consumer-check";
  inherit (rexglue-sdk) version;

  src = ./sdk-consumer-check;

  nativeBuildInputs = [
    cmake
    ninja
    pkg-config
  ];

  # What the SDK's CMake package asks a consumer for (rexglueConfig.cmake).
  buildInputs = [
    vulkan-headers
    vulkan-memory-allocator
  ];

  cmakeFlags = [
    "-Drexglue_DIR=${rexglue-sdk}/lib/cmake/rexglue"
    "-DCMAKE_BUILD_TYPE=Release"
  ];

  # The same reason as in rexglue-sdk.nix: the SDK's headers and helper flags assume it.
  hardeningDisable = [
    "fortify"
    "fortify3"
  ];

  doCheck = true;

  checkPhase = ''
    runHook preCheck
    unset LD_LIBRARY_PATH
    built="$PWD"
    test -f "$built/sdkcheck_host"
    test -f "$built/libsdkcheck_demo.so"

    {
      echo "== with-module: run from $built, current directory elsewhere"
      (cd "$TMPDIR" && "$built/sdkcheck_host" with-module)

      # A copy of the executable alone, in a folder with no module, run from the folder that
      # has one: the folder of the executable is the only place looked at.
      alone="$TMPDIR/alone"
      mkdir -p "$alone"
      cp "$built/sdkcheck_host" "$alone/"
      echo "== without-module: a copy in $alone, current directory $built"
      (cd "$built" && "$alone/sdkcheck_host" without-module)
    } 2>&1 | tee "$TMPDIR/transcript.txt"

    grep -q "every check of 'with-module' held" "$TMPDIR/transcript.txt"
    grep -q "every check of 'without-module' held" "$TMPDIR/transcript.txt"
    if grep -q "^FAIL" "$TMPDIR/transcript.txt"; then
      echo "a check failed" >&2
      exit 1
    fi
    runHook postCheck
  '';

  installPhase = ''
    runHook preInstall
    mkdir -p "$out"
    # The transcript names build folders, which differ from one build to the next, so only
    # the verdict lines are kept: they are what the check established, and they reproduce.
    grep -E "^(ok  |FAIL|every check|==)" "$TMPDIR/transcript.txt" \
      | sed -E 's/^== ([a-z-]+):.*/== \1/' > "$out/checks.txt"
    runHook postInstall
  '';

  dontFixup = true;

  meta = {
    description = "A consumer of the installed ReXGlue SDK loads a module from the folder of its executable";
    platforms = [ "x86_64-linux" ];
  };
}
