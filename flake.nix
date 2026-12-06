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
        rexglue-sdk = pkgs.callPackage ./nix/rexglue-sdk.nix { src = rexglue-src; };
        # The nine-patch tree, kept buildable so the effect of 0010 is comparable and the
        # state validated before it stays reproducible.
        rexglue-sdk-nine = pkgs.callPackage ./nix/rexglue-sdk.nix {
          src = rexglue-src;
          withVertexFetchFix = false;
        };
        default = self.packages.${pkgs.system}.rexglue-sdk;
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
