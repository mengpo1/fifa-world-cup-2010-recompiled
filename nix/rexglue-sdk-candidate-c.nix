# The C-candidate of LOT-05C-C: upstream ReXGlue v0.15.0, built from source, independent of the
# pinned SDK and of the A- and B-candidates (docs/LOT-05C-C_SDK_V0150_STUDY.md §9, docs/DECISIONS.md
# F-099). It is the B-candidate's derivation (nix/rexglue-sdk-candidate-b.nix, F-095) re-pointed at
# the next release, with nothing else changed; that file is left as it is, so the B-candidate's
# store path does not move.
#
# A separate file, not a parameter of nix/rexglue-sdk.nix: the store paths of the nine-, ten-
# and eleven-patch builds are derived from that file's strings, and nothing of the C-candidate
# may move them. It shares no patch with them either: none of the seventeen patches applies to
# v0.15.0 (docs/LOT-05C-C_SDK_V0150_STUDY.md §5, §6), so this derivation builds the release as it
# is published. What the port would need on top of it -- 0006's guest-side limiter, 0008, 0007's
# overlay, 0011's tests, the port's own sources re-targeted -- is not done: it ends in a
# regeneration of the game's code, which needs the owner's explicit authorisation, and LOT-05C-C
# forbids both the regeneration and any migration of the reference SDK.
#
# The source is the flake input `rexglue-src-v0150`, the commit the tag v0.15.0 names
# (0a5135fadf3befbf7782a7417cef68c730c5b443), with every git submodule. Nothing is downloaded at
# build time.
#
# The SDK's own tests are built and run in checkPhase and checked against figures measured on
# this release (nix/rexglue-sdk-candidate-c-figures.nix): tools/check_ctest_runs.py for
# completeness, and tools/check_test_verdicts.py for the families and the named skips.
{
  lib,
  llvmPackages_20,
  src,
  cmake,
  ninja,
  pkg-config,
  python3,
  wayland-scanner,
  autoPatchelfHook,
  vulkan-headers,
  vulkan-loader,
  vulkan-memory-allocator,
  libx11,
  libxcb,
  libxau,
  libxdmcp,
  libxext,
  libxscrnsaver,
  libxtst,
  libxi,
  libxrandr,
  libxcursor,
  libxfixes,
  libxinerama,
  libxrender,
  wayland,
  wayland-protocols,
  libxkbcommon,
  libdecor,
  alsa-lib,
  libpulseaudio,
  pipewire,
  gtk3,
  dbus,
  systemdLibs,
  zlib,
}:

let
  # The same run-time libraries as the pinned SDK's derivation, for the same reason: SDL3 and
  # the Vulkan driver open them with dlopen().
  runtimeLibraries = [
    vulkan-loader
    libx11
    libxcb
    libxau
    libxdmcp
    libxext
    libxscrnsaver
    libxtst
    libxi
    libxrandr
    libxcursor
    libxfixes
    libxinerama
    libxrender
    wayland
    libxkbcommon
    libdecor
    alsa-lib
    libpulseaudio
    pipewire
    gtk3
    dbus
    systemdLibs
  ];

  # Measured on this release, not derived from the pin's or the B-candidate's figures.
  expected = import ./rexglue-sdk-candidate-c-figures.nix;
in
llvmPackages_20.stdenv.mkDerivation {
  pname = "rexglue-sdk";
  # A name no other build of this repository has, so a store path of the C-candidate can never
  # be taken for the pin's, and tools/check_sdk_variant.py tells it from them.
  version = "0.15.0-candidate-c";

  inherit src;

  nativeBuildInputs = [
    cmake
    ninja
    pkg-config
    python3
    wayland-scanner
    autoPatchelfHook
  ];

  buildInputs = [
    zlib
    vulkan-headers
    vulkan-memory-allocator
    wayland-protocols
  ] ++ runtimeLibraries;

  appendRunpaths = map (pkg: "${lib.getLib pkg}/lib") runtimeLibraries;
  autoPatchelfIgnoreMissingDeps = [ "libsteam_api.so" ];

  postPatch = ''
    # It is the release, not the pin: the tag's version is in its top-level CMakeLists.txt.
    grep -Eq '^[[:space:]]*VERSION[[:space:]]+0\.15\.0[[:space:]]*$' CMakeLists.txt \
      || { echo "the source is not ReXGlue 0.15.0" >&2; exit 1; }

    # F-008 redone on this release: it still ships the powerpc-none-elf binutils with VMX128
    # support in tools/binutils, still generic Linux binaries, and the PPC tests still
    # assemble with them. The path is overridable here (REXGLUE_PPC_BINUTILS_DIR), but no other
    # binutils has VMX128, so they are made runnable as they are, as for the pin.
    autoPatchelf tools/binutils
    tools/binutils/powerpc-none-elf-as --version > /dev/null \
      || { echo "the shipped PowerPC assembler still does not run" >&2; exit 1; }

    grep -E '^[[:space:]]*path[[:space:]]*=' .gitmodules | sed -E 's/^[^=]*=[[:space:]]*//' |
      while read -r submodule; do
        if [ ! -d "$submodule" ] || [ -z "$(ls -A "$submodule")" ]; then
          echo "submodule $submodule is missing from the source" >&2
          exit 1
        fi
        mkdir -p "$submodule/.git"
      done
  '';

  # The same fortify workaround as the pin: ReXGlue builds with -Werror and still ignores
  # ftruncate()'s result in src/base/mapped_memory_posix.cpp at this release.
  hardeningDisable = [
    "fortify"
    "fortify3"
  ];

  cmakeFlags = [
    "-DCMAKE_C_FLAGS=-march=x86-64-v2"
    "-DCMAKE_CXX_FLAGS=-march=x86-64-v2"
    "-DREXGLUE_BUILD_TESTS=ON"
    # Off by default at this release, and upstream's pull-request checks leave it off. The PPC
    # instruction tests are the suite's check of the instruction semantics the generated code
    # relies on -- 1 462 of them at the pin -- so the C-candidate runs them too.
    "-DREXGLUE_BUILD_PPC_TESTS=ON"
    "-DREXGLUE_LLD=${llvmPackages_20.bintools}/bin/ld.lld"
    # The nixpkgs CMake hook passes every install folder as an absolute path into $out. At this
    # release the suite's install test (tests/install_times/install_sdk.cmake) installs the build
    # tree into folders of its own with `cmake --install --prefix`, which cannot move an absolute
    # folder: measured in the sandbox, the test found 68 files where it wants at least 100, and the
    # rest went to $out during the check phase. Relative folders install to the same places under
    # $out, and let the test's prefix apply. They come after the hook's flags and win.
    "-DCMAKE_INSTALL_LIBDIR=lib"
    "-DCMAKE_INSTALL_BINDIR=bin"
    "-DCMAKE_INSTALL_SBINDIR=sbin"
    "-DCMAKE_INSTALL_LIBEXECDIR=libexec"
    "-DCMAKE_INSTALL_INCLUDEDIR=include"
    "-DCMAKE_INSTALL_DOCDIR=share/doc/ReXGlue"
    "-DCMAKE_INSTALL_INFODIR=share/info"
    "-DCMAKE_INSTALL_MANDIR=share/man"
    "-DCMAKE_INSTALL_LOCALEDIR=share/locale"
  ];

  # At this release the test programs are no longer part of the default target: they are built
  # by `rexglue_tests` (tests/CMakeLists.txt), and ctest only lists a placeholder for each program
  # that was not built. Built here, after the default target, so the check phase runs them all.
  postBuild = ''
    ninja -j"$NIX_BUILD_CORES" rexglue_tests
  '';

  doCheck = true;

  checkPhase = ''
    runHook preCheck
    export LD_LIBRARY_PATH="${lib.makeLibraryPath runtimeLibraries}"
    export HOME="$TMPDIR/home"
    export XDG_RUNTIME_DIR="$TMPDIR/xdg-runtime"
    mkdir -p "$HOME" "$XDG_RUNTIME_DIR"
    chmod 700 "$XDG_RUNTIME_DIR"
    mkdir -p "$NIX_BUILD_TOP/test-results"
    set -o pipefail
    ctest_status=0
    ctest --output-on-failure --no-tests=error -j "$NIX_BUILD_CORES" \
      --output-junit "$NIX_BUILD_TOP/test-results/ctest-junit.xml" \
      2>&1 | tee "$NIX_BUILD_TOP/test-results/ctest.log" || ctest_status=$?
    echo "ctest exited with $ctest_status"

    # tools/check_ctest_runs.py, not check_ctest.py: two tests of this release share one name,
    # and check_ctest.py, which keys the JUnit report by name and cannot change without moving
    # the recorded SDK paths, would see one test fewer than ran. The shared name is declared.
    python3 ${../tools/check_ctest_runs.py} \
      --junit "$NIX_BUILD_TOP/test-results/ctest-junit.xml" \
      --log "$NIX_BUILD_TOP/test-results/ctest.log" \
      --exit-code "$ctest_status" \
      --emit-verdicts "$NIX_BUILD_TOP/test-results/verdicts.txt" \
      --total ${toString expected.total} --passed ${toString expected.passed} --skipped ${toString expected.skipped} \
      ${lib.concatMapStringsSep " " (name: "--expect-failure ${lib.escapeShellArg name}") expected.failures} \
      ${lib.concatMapStringsSep " " (s: "--shared-name ${lib.escapeShellArg s}") expected.sharedNames}

    python3 ${../tools/check_test_verdicts.py} \
      --verdicts "$NIX_BUILD_TOP/test-results/verdicts.txt" \
      ${lib.concatMapStringsSep " " (c: "--count ${lib.escapeShellArg c}") expected.counts} \
      ${lib.concatMapStringsSep " " (name: "--expect-skipped ${lib.escapeShellArg name}") expected.skippedTests}

    runHook postCheck
  '';

  postInstall = ''
    mkdir -p "$out/share/rexglue-sdk"
    cp "$NIX_BUILD_TOP/test-results/verdicts.txt" "$out/share/rexglue-sdk/test-verdicts.txt"
    # The record tools/check_sdk_variant.py reads: no patch, and the release it is.
    printf '%s\n' "upstream v0.15.0 0a5135fadf3befbf7782a7417cef68c730c5b443, no patch" \
      > "$out/share/rexglue-sdk/patch-set.txt"
  '';

  meta = {
    description = "ReXGlue v0.15.0 as released, the C-candidate of LOT-05C (SDK built from source)";
    homepage = "https://github.com/rexglue/rexglue-sdk";
    license = lib.licenses.bsd3;
    platforms = [ "x86_64-linux" ];
    mainProgram = "rexglue";
  };
}
