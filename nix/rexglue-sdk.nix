# The ReXGlue SDK, built from source for the Linux leg of this port.
#
# The source (`src`) is the flake input `rexglue-src`, pinned in flake.lock to the commit
# patches/rexglue-sdk/README.md names -- `bd833a2`, whose tree is identical to the upstream
# tag v0.10.1 -- with every git submodule. Nothing is downloaded at build time: the build
# runs in the Nix sandbox without network access.
#
# This replaces the first and third steps of upstream's build.ps1 on Linux. Windows keeps
# tools/setup_sdk.ps1 unchanged.
#
# The SDK's own tests are built and run in checkPhase, and their outcome is checked against
# expected figures by tools/check_ctest.py, so a test result is never claimed without the
# run that produced it and a run is never claimed complete without being counted.
{
  lib,
  llvmPackages_20,
  src,
  # false builds the nine-patch reference, so the effect of 0010 can be compared and so the
  # state the owner validated before it stays reproducible (F-015, F-020).
  withVertexFetchFix ? true,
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
  version = if withVertexFetchFix then "0.10.1" else "0.10.1-nine";

  inherit src;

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
  ]
  # 0010 is the backport of upstream cf75b89 (BSD-3, the same licence): the Vulkan and the
  # Direct3D command processors skipped `SharedMemory::RequestRange` for a vertex buffer whose
  # address and size were unchanged, so a range invalidated by a guest write was never
  # re-uploaded. The address and the size are not what goes stale; the contents are. Two
  # projects reached this independently on the two renderers (docs/DECISIONS.md F-018).
  ++ lib.optional withVertexFetchFix ../patches/rexglue-sdk/0010-request-the-range-when-a-vertex-fetch-goes-out-of-sync.patch;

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
    # The targeted check for 0010: the cache it removes must be gone from both command
    # processors, and the range request must no longer sit behind a condition. A rebase that
    # reintroduced either would otherwise pass every test, because no test exercises a stale
    # shared-memory range (docs/DECISIONS.md F-015, F-018).
    if [ "${if withVertexFetchFix then "1" else "0"}" = 1 ]; then
      for f in src/graphics/vulkan/command_processor.cpp src/graphics/d3d12/command_processor.cpp \
               include/rex/graphics/vulkan/command_processor.h \
               include/rex/graphics/d3d12/command_processor.h; do
        if grep -q "vertex_buffer_states_" "$f"; then
          echo "0010: the vertex buffer cache is still in $f" >&2
          exit 1
        fi
      done
      for f in src/graphics/vulkan/command_processor.cpp src/graphics/d3d12/command_processor.cpp; do
        if ! grep -q "kVertexFetchCount" "$f"; then
          echo "0010: $f does not use the plain fetch count" >&2
          exit 1
        fi
      done
      echo "0010: both command processors request the range unconditionally"
    else
      grep -q "vertex_buffer_states_" src/graphics/vulkan/command_processor.cpp \
        || { echo "the nine patch reference should still carry the cache" >&2; exit 1; }
      echo "nine patch reference: the vertex buffer cache is present, as at the pin"
    fi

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
  # The same workaround upstream's own Linux builds need.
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
    # "${PACKAGE_PREFIX_DIR}//nix/store/...-rexglue-sdk/lib/librexfilesystem.so", so a host
    # built with rexglue_configure_target could not link. The package has a single output,
    # so the relative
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
    # ctest's verdict is not taken on trust. Five tests of this SDK version fail on Linux
    # and all five are upstream bugs rather than anything to do with this port: four are a
    # nanosecond-range overflow of std::chrono::system_clock on libstdc++ (the NT epoch is
    # 369 years before 1970, outside int64 nanoseconds) and one is a backslash the test
    # itself gets wrong. v0.11.0 fixed them. docs/LOT-01_SDK_ON_LINUX.md has the measurements.
    #
    # They are named rather than skipped, and the run is then checked for completeness
    # against two independent records -- the console log and the JUnit report -- plus
    # ctest's own exit code. A suite that quietly ran a fraction of its tests, or whose two
    # records disagree, or where one of these five started passing, fails the build.
    set -o pipefail
    ctest_status=0
    ctest --output-on-failure --no-tests=error -j "$NIX_BUILD_CORES" \
      --output-junit "$NIX_BUILD_TOP/test-results/ctest-junit.xml" \
      2>&1 | tee "$NIX_BUILD_TOP/test-results/ctest.log" || ctest_status=$?
    echo "ctest exited with $ctest_status"

    python3 ${../tools/check_ctest.py} \
      --junit "$NIX_BUILD_TOP/test-results/ctest-junit.xml" \
      --log "$NIX_BUILD_TOP/test-results/ctest.log" \
      --exit-code "$ctest_status" \
      --emit-verdicts "$NIX_BUILD_TOP/test-results/verdicts.txt" \
      --total 1677 --passed 1668 --skipped 4 \
      --expect-failure "unit.Depfile escapes characters make treats as syntax" \
      --expect-failure "unit.from_sys then to_sys round-trips for whole-second values" \
      --expect-failure "unit.calendar recomposition: decompose then recompose round-trips" \
      --expect-failure "unit.calendar decomposition: NT epoch (1601-01-01)" \
      --expect-failure "unit.calendar recomposition: known dates produce correct FILETIMEs"

    runHook postCheck
  '';

  # What gets installed as the record of the test run is a **normalised** verdict list, not
  # ctest's raw log and JUnit report. Those two carry a duration for every test and the order
  # the parallel runner happened to finish in, so they differ between two builds of the same
  # derivation by construction -- and measured: with the raw files installed, `nix build
  # --rebuild` reported the output as non-deterministic, and those two files were the *only*
  # difference out of the whole output. Every binary, library, header and CMake file was bit
  # identical.
  #
  # Keeping them would mean `--rebuild` always fails, which is worse than useless: a check
  # that is always red cannot report a regression. The verdict list says which tests ran and
  # what each one did, which is the part that is evidence, and it is reproducible.
  postInstall = ''
    mkdir -p "$out/share/rexglue-sdk"
    cp "$NIX_BUILD_TOP/test-results/verdicts.txt" "$out/share/rexglue-sdk/test-verdicts.txt"
  '';

  meta = {
    description = "ReXGlue: Xbox 360 recompilation runtime and toolkit (SDK built from source)";
    homepage = "https://github.com/rexglue/rexglue-sdk";
    license = lib.licenses.bsd3;
    platforms = [ "x86_64-linux" ];
    mainProgram = "rexglue";
  };
}
