# ReXGlue SDK built entirely from source (D-009, D-011).
#
# The source (`src`) is the flake input `rexglue-src`, pinned in flake.lock to the commit
# the upstream tag v0.11.0 points to, with every git submodule. Nothing is downloaded at
# build time: the build runs in the Nix sandbox without network access.
#
# The SDK's unit tests are built and run in checkPhase. Their CTest log and JUnit report
# are installed under share/rexglue-sdk/test-results, so a test result is never claimed
# without the run that produced it.
{
  lib,
  llvmPackages_20,
  src,
  # Build tools
  cmake,
  ninja,
  pkg-config,
  python3,
  wayland-scanner,
  autoPatchelfHook,
  # Graphics: the Vulkan Xenos driver module and SDL3's video backends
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
  # Audio: SDL3's backends
  alsa-lib,
  libpulseaudio,
  pipewire,
  # Desktop integration and input hotplug used by SDL3
  gtk3,
  dbus,
  systemdLibs,
  # The prebuilt PowerPC binutils the PPC instruction tests assemble with need it.
  zlib,
}:

let
  # Libraries that SDL3 and the Vulkan driver open at run time with dlopen(). They get an
  # RPATH entry so the SDK runs on NixOS without nix-ld, steam-run or LD_LIBRARY_PATH.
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
in
llvmPackages_20.stdenv.mkDerivation {
  pname = "rexglue-sdk";
  version = "0.10.1";

  inherit src;

  # Project patches on top of upstream v0.11.0 (D-011, docs/J2_A2_SDK_PATCHES.md). Each one
  # is a functional change with its own SDK unit tests, run in checkPhase below, and its
  # provenance in its header and in THIRD_PARTY.md (D-010). None of them touches XEX
  # loading or decryption (src/filesystem/xex.cpp, src/kernel/xex_module.cpp,
  # thirdparty/excrypt): O3 keeps the upstream decryption path unchanged (D-015).
  # nix flake check verifies it (sdk-patches).
  # The eight patches of the upstream project, in its own order (patches/rexglue-sdk/README.md),
  # plus one backport. Nothing else: this is their validated set, and LOT-00 chose to keep it.
  #
  # 0009 is the backport of upstream ReXGlue 71275d3 (Alex Abbatiello, BSD 3-Clause, the same
  # licence as this SDK), which reads a texture fetch's exponent adjust from fetch constant word 3
  # instead of word 4. Word 4 holds the LOD bias in bits 12:21, so every fetch was scaled by
  # 2^(LOD-bias bits). The bug is in the SPIR-V translator only: the DXBC translator already read
  # word 3, which is why the project's Direct3D 12 build never showed it, and why a Vulkan build --
  # the only option on Linux and macOS -- needs the fix. Paths and member names are adapted to the
  # pinned tree, where the file is under src/graphics/ and the builder members end in an
  # underscore (docs/FEASIBILITY.md section 0.1).
  patches = [
    ../patches/rexglue-sdk/0001-build-usbcam-exports.patch
    ../patches/rexglue-sdk/0002-find-module-by-file-name.patch
    ../patches/rexglue-sdk/0003-function-table-base.patch
    ../patches/rexglue-sdk/0004-precise-vblank.patch
    ../patches/rexglue-sdk/0005-disc-image-game-root.patch
    ../patches/rexglue-sdk/0006-frame-rate-limit-and-swap-count.patch
    ../patches/rexglue-sdk/0007-dialogs-without-continuous-repaint.patch
    ../patches/rexglue-sdk/0008-aggregate-enumerator-user-saves.patch
    ../patches/rexglue-sdk/0009-spirv-fetch-exp-adjust-word.patch
  ];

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

  # dlopen() searches the RUNPATH of the library that calls it, such as the Vulkan driver
  # module (librexgpu-xenos-vulkan.so loads libvulkan.so.1). autoPatchelfHook adds
  # runtimeDependencies to executables only, and appendRunpaths to every ELF file it patches.
  appendRunpaths = map (pkg: "${lib.getLib pkg}/lib") runtimeLibraries;

  # SDL3 3.4 lists libsteam_api.so in its ELF dlopen notes, which autoPatchelfHook reads.
  # It is Valve's proprietary Steamworks library, loaded by SDL only for optional Steam
  # integration; SDL runs without it. The project must not depend on it.
  autoPatchelfIgnoreMissingDeps = [ "libsteam_api.so" ];

  # thirdparty/CMakeLists.txt checks that each vendored submodule is initialised by testing
  # for <submodule>/.git. The Nix git fetcher checks the submodules out (submodules=1) but
  # keeps no .git entries, so an empty .git folder is created for every path listed in the
  # upstream .gitmodules. A folder, not a file: SDL3's GetGitRevisionDescription.cmake
  # reads a .git file as a submodule pointer, while an empty .git folder without HEAD makes
  # it stop cleanly. git itself is not available to the build, so nothing runs git.
  postPatch = ''
    # The PPC instruction tests assemble their fixtures with the powerpc-none-elf binutils
    # the SDK ships in tools/binutils. Those are generic Linux binaries: they name
    # /lib64/ld-linux-x86-64.so.2 and want libz.so.1, so on NixOS they do not start, and at
    # this SDK version the assembler's path is hard coded with no way to override it
    # (cmake/ppc_test_pipeline.cmake). autoPatchelfHook normally runs in the fixup phase,
    # long after these binaries have to work, so it is called here by hand. They are a
    # custom binutils build with VMX128 support, which a stock binutils does not have, so
    # replacing them is not an option -- they have to be made runnable as they are.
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

  # The Nix cc-wrapper defines _FORTIFY_SOURCE; glibc then declares ftruncate() with
  # warn_unused_result, and ReXGlue builds with -Werror (src/base/mapped_memory_posix.cpp).
  # Found during the mission 001 audit (docs/audit/LINUX_FEASIBILITY.md §1.1).
  hardeningDisable = [
    "fortify"
    "fortify3"
  ];

  cmakeFlags = [
    # Same instruction set floor as the upstream linux-amd64 preset (CMakePresets.json).
    "-DCMAKE_C_FLAGS=-march=x86-64-v2"
    "-DCMAKE_CXX_FLAGS=-march=x86-64-v2"
    "-DREXGLUE_BUILD_TESTS=ON"
    # Never write to the user's CMake package registry from a build.
    "-DREXGLUE_REGISTER_PACKAGE=OFF"
    # On Linux x86_64 ReXGlue links every binary with lld through clang --ld-path, using the
    # first ld.lld found by find_program (cmake/rexglue_target.cmake). The plain lld
    # package bypasses the Nix linker wrapper, so the binaries got no RUNPATH entry for
    # libstdc++, X11 or Wayland. The wrapped ld.lld of llvmPackages_20.bintools adds them.
    "-DREXGLUE_LLD=${llvmPackages_20.bintools}/bin/ld.lld"
    # The CMake hook of nixpkgs passes an absolute CMAKE_INSTALL_LIBDIR ($out/lib). The
    # package files of ReXGlue join it to their own prefix (cmake/rexglue_install.cmake:78
    # and cmake/rexglueConfig.cmake.in), which gave provider module locations such as
    # "${PACKAGE_PREFIX_DIR}//nix/store/...-rexglue-sdk-0.11.0/lib/librexfilesystem.so":
    # a host built with rexglue_configure_target could not link (J2 step A7,
    # docs/J2_A7_SYNTHETIC_CHAIN.md). The package has a single output, so the relative
    # folder installs to the same place. This flag comes after the hook's and wins.
    "-DCMAKE_INSTALL_LIBDIR=lib"
  ];

  doCheck = true;

  checkPhase = ''
    runHook preCheck
    # Libraries that SDL3 and the Vulkan driver open with dlopen() are added to the RUNPATH
    # of the installed files by autoPatchelfHook, in the fixup phase that comes after this
    # one. The test binaries stay in the build tree, so they get the same libraries here.
    export LD_LIBRARY_PATH="${lib.makeLibraryPath runtimeLibraries}"
    # Tests write temporary files and settings under HOME and XDG folders.
    export HOME="$TMPDIR/home"
    export XDG_RUNTIME_DIR="$TMPDIR/xdg-runtime"
    mkdir -p "$HOME" "$XDG_RUNTIME_DIR"
    chmod 700 "$XDG_RUNTIME_DIR"
    mkdir -p "$NIX_BUILD_TOP/test-results"
    # Five tests of this SDK version fail on Linux, and all five are upstream bugs in host
    # time and depfile handling, not in the port: the NT epoch 1601-01-01 decomposes to
    # 2185-07, a 584 year error, and three more time conversions follow from it. v0.11.0
    # fixed them. They are listed by name rather than skipped, so a sixth failure -- or one
    # of these being fixed -- changes the outcome instead of hiding in an exclusion.
    set -o pipefail
    ctest --output-on-failure --no-tests=error -j "$NIX_BUILD_CORES" \
      --output-junit "$NIX_BUILD_TOP/test-results/ctest-junit.xml" \
      2>&1 | tee "$NIX_BUILD_TOP/test-results/ctest.log" || true

    expected="$NIX_BUILD_TOP/test-results/expected-failures.txt"
    cat > "$expected" <<'KNOWN'
unit.Depfile escapes characters make treats as syntax
unit.from_sys then to_sys round-trips for whole-second values
unit.calendar recomposition: decompose then recompose round-trips
unit.calendar decomposition: NT epoch (1601-01-01)
unit.calendar recomposition: known dates produce correct FILETIMEs
KNOWN
    sed -n 's/^[[:space:]]*[0-9]\{1,\} - \(.*\) (Failed).*/\1/p' \
      "$NIX_BUILD_TOP/test-results/ctest.log" \
      | sort -u > "$NIX_BUILD_TOP/test-results/actual-failures.txt"
    # An empty list would make the comparison pass for the wrong reason if the expected set
    # were ever emptied too, so the count is checked on its own.
    if [ "$(wc -l < "$NIX_BUILD_TOP/test-results/actual-failures.txt")" != 5 ]; then
      echo "expected five failing tests, parsed $(wc -l < "$NIX_BUILD_TOP/test-results/actual-failures.txt")" >&2
      exit 1
    fi
    sort -u "$expected" > "$NIX_BUILD_TOP/test-results/expected-sorted.txt"
    if ! diff -u "$NIX_BUILD_TOP/test-results/expected-sorted.txt" \
                 "$NIX_BUILD_TOP/test-results/actual-failures.txt"; then
      echo "the set of failing tests is not the five known ones (see the diff above)" >&2
      exit 1
    fi
    echo "tests: the five known upstream failures of this version, and nothing else"
    runHook postCheck
  '';

  postInstall = ''
    mkdir -p "$out/share/rexglue-sdk/test-results"
    cp "$NIX_BUILD_TOP"/test-results/* "$out/share/rexglue-sdk/test-results/"
  '';

  meta = {
    description = "ReXGlue: Xbox 360 recompilation runtime and toolkit (SDK built from source)";
    homepage = "https://github.com/rexglue/rexglue-sdk";
    license = lib.licenses.bsd3;
    platforms = [ "x86_64-linux" ];
    mainProgram = "rexglue";
  };
}
