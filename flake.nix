# Nix build of the Linux leg of this port (docs/ARCHITECTURE.md section 4).
#
# Upstream builds on Windows with build.ps1, which clones the SDK, pins it, applies the
# patches and builds it. On Linux the same three steps are one derivation, so the SDK's pin,
# its patches and the backported Vulkan fix are reproducible instead of being a script that
# mutates a checkout. The Windows path is untouched.
#
# Nothing here reads the game: no XEX, no generated code and no disc ever enters the store.
{
  description = "2010 FIFA World Cup South Africa: Recompiled -- the Linux and macOS port";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    # The commit patches/rexglue-sdk/README.md pins. Its tree is identical to the tag v0.10.1.
    rexglue-src = {
      url = "git+https://github.com/rexglue/rexglue-sdk?rev=bd833a2ab69d305f99ddf57418fc38ffec8af93d&submodules=1&shallow=1";
      flake = false;
    };
    # LOT-05C's B-candidate (arbitrage 5, docs/DECISIONS.md F-095): the commit the tag v0.14.0
    # names. Its own input, so the pin's input and every store path derived from it stay as they
    # are.
    rexglue-src-v0140 = {
      url = "git+https://github.com/rexglue/rexglue-sdk?rev=54dc932a01b044847f022810a6abbb9d4f8ca4d4&submodules=1&shallow=1";
      flake = false;
    };
    # LOT-05C-C's C-candidate (docs/LOT-05C-C_SDK_V0150_STUDY.md): the commit the tag v0.15.0
    # names. Its own input again, so no node of flake.lock that an existing build reads moves.
    rexglue-src-v0150 = {
      url = "git+https://github.com/rexglue/rexglue-sdk?rev=0a5135fadf3befbf7782a7417cef68c730c5b443&submodules=1&shallow=1";
      flake = false;
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      rexglue-src,
      rexglue-src-v0140,
      rexglue-src-v0150,
    }:
    let
      systems = [ "x86_64-linux" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAll (pkgs: {
        # The SDK this project builds with: the pin and the eleven patches. Its version reads
        # "0.10.1-eleven" and its output says which patches it carries
        # (share/rexglue-sdk/patch-set.txt), so it cannot be taken for either reference below.
        rexglue-sdk = pkgs.callPackage ./nix/rexglue-sdk.nix { src = rexglue-src; };
        rexglue-sdk-eleven = self.packages.${pkgs.system}.rexglue-sdk;
        # The ten-patch tree: the SDK the first playable match was built with, and the one
        # that milestone has to be rebuilt with (docs/REPRODUCIBILITY.md). It is the same
        # derivation `rexglue-sdk` named until 0011 was integrated; nix/reference-sdk.json
        # holds its store path and CI fails if it moves.
        rexglue-sdk-ten = pkgs.callPackage ./nix/rexglue-sdk.nix {
          src = rexglue-src;
          withNamedModuleLoad = false;
        };
        # The nine-patch tree, kept buildable so the effect of 0010 is comparable and the
        # state validated before it stays reproducible.
        rexglue-sdk-nine = pkgs.callPackage ./nix/rexglue-sdk.nix {
          src = rexglue-src;
          withVertexFetchFix = false;
          withNamedModuleLoad = false;
        };
        # LOT-05C's A-candidate (nix/rexglue-sdk-candidate-a.nix): the eleven-patch SDK plus the
        # lot's diagnostics, and plus its three back-ports. Overrides, so none of the three builds
        # above moves; neither is the default, and nothing of the port uses them until the owner
        # builds a candidate with one on their machine.
        rexglue-sdk-candidate-a-diag = pkgs.callPackage ./nix/rexglue-sdk-candidate-a.nix {
          rexglue-sdk = self.packages.${pkgs.system}.rexglue-sdk;
          withBackports = false;
        };
        rexglue-sdk-candidate-a = pkgs.callPackage ./nix/rexglue-sdk-candidate-a.nix {
          rexglue-sdk = self.packages.${pkgs.system}.rexglue-sdk;
          withBackports = true;
        };
        # Outside the A-candidate: its full variant plus the experimental patch 0201 (F-097). Its
        # setting defaults to the SDK's behaviour; it is built and tested, and nothing of the port
        # is built against it without the owner's authorisation.
        rexglue-sdk-experimental-edram = pkgs.callPackage ./nix/rexglue-sdk-candidate-a.nix {
          rexglue-sdk = self.packages.${pkgs.system}.rexglue-sdk;
          withBackports = true;
          withExperimentalEdram = true;
        };
        # LOT-05C-D: the full A-candidate plus patch 0107, the float24 oDepth halving on Vulkan
        # back-ported from upstream aee7113c (nix/rexglue-sdk-candidate-a-depth.nix). An override
        # of the A-candidate, which keeps its store path; not the default, and nothing of the port
        # is built against it without the owner's authorisation.
        rexglue-sdk-candidate-a-depth = pkgs.callPackage ./nix/rexglue-sdk-candidate-a-depth.nix {
          rexglue-sdk-candidate-a = self.packages.${pkgs.system}.rexglue-sdk-candidate-a;
        };
        # LOT-05C's B-candidate (nix/rexglue-sdk-candidate-b.nix): upstream v0.14.0 as released,
        # independent of the pin and of the A-candidate. Not the default, and nothing of the port
        # is built against it: re-targeting the port to it ends in a regeneration (stage C6).
        rexglue-sdk-candidate-b = pkgs.callPackage ./nix/rexglue-sdk-candidate-b.nix {
          src = rexglue-src-v0140;
        };
        # LOT-05C-C's C-candidate (nix/rexglue-sdk-candidate-c.nix): upstream v0.15.0 as released,
        # built and tested like the B-candidate and independent of every other build. Not the
        # default, and nothing of the port is built against it.
        rexglue-sdk-candidate-c = pkgs.callPackage ./nix/rexglue-sdk-candidate-c.nix {
          src = rexglue-src-v0150;
        };
        default = self.packages.${pkgs.system}.rexglue-sdk;
      });

      # `nix flake check` and CI. Nothing here reads the game either.
      checks = forAll (pkgs: {
        # A stand-in for the game, built against the installed SDK, loads a module from the
        # folder of its executable with no LD_LIBRARY_PATH (nix/sdk-consumer-check.nix).
        sdk-consumer-loads-a-module = pkgs.callPackage ./nix/sdk-consumer-check.nix {
          rexglue-sdk = self.packages.${pkgs.system}.rexglue-sdk;
        };
      });

      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          name = "fifawc10-linux";
          packages = [
            pkgs.cmake
            pkgs.ninja
            pkgs.llvmPackages_20.clang
            pkgs.pkg-config
            (pkgs.python3.withPackages (p: [ p.cryptography ]))
            pkgs.vulkan-tools
            pkgs.git
          ];
          buildInputs = [ self.packages.${pkgs.system}.rexglue-sdk ];
          shellHook = ''
            export rexglue_DIR="${self.packages.${pkgs.system}.rexglue-sdk}/lib/cmake/rexglue"
            echo "fifawc10: ReXGlue SDK at ${self.packages.${pkgs.system}.rexglue-sdk}"
          '';
        };
      });
    };
}
