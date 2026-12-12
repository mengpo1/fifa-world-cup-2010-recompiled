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
  };

  outputs =
    { self, nixpkgs, rexglue-src }:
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
