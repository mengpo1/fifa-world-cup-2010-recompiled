# Every existing build with each option of the F-042 study applied by an override, to evaluate its
# store path. Nothing in the flake uses this file. From the root of the repository:
#   nix eval --impure --json -f docs/f042/options.nix paths
let
  f = builtins.getFlake "git+file://${toString ../..}";
  p = f.packages.x86_64-linux; pkgs = f.inputs.nixpkgs.legacyPackages.x86_64-linux;
  names = [ "rexglue-sdk-nine" "rexglue-sdk-ten" "rexglue-sdk" "rexglue-sdk-candidate-a-diag" "rexglue-sdk-candidate-a" "rexglue-sdk-experimental-edram" "rexglue-sdk-candidate-a-depth" ];
  patch = file: d: d.overrideAttrs (o: { patches = o.patches ++ [ file ]; });
  serial = d: d.overrideAttrs (o: { checkPhase = builtins.replaceStrings [ ''-j "$NIX_BUILD_CORES"'' ] [ "-j 1" ] o.checkPhase; });
  launcher = d: d.overrideAttrs (o: { cmakeFlags = o.cmakeFlags ++ [ "-DCMAKE_CROSSCOMPILING_EMULATOR=${pkgs.writeShellScript "private-tmp" (builtins.readFile ./option-W-launcher.sh)}" ]; });
  each = g: builtins.listToAttrs (map (n: { name = n; value = g p.${n}; }) names);
  options = { asis = each (d: d); T = each (patch ./option-T-unique-folder.patch); L = each (patch ./option-L-ctest-lock.patch); S = each serial; W = each launcher; };
in {
  inherit options;
  paths = builtins.mapAttrs (_: builtins.mapAttrs (_: d: d.outPath)) options;
}
