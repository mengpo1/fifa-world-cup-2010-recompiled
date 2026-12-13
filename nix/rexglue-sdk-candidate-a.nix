# The A-candidate of LOT-05C: the eleven-patch SDK plus this lot's own patches, built as a
# separate derivation (docs/LOT-05C-B_IMPLEMENTATION.md, docs/DECISIONS.md F-094).
#
# It is an override of the eleven-patch derivation, never an edit of nix/rexglue-sdk.nix: the
# store paths of the nine-, ten- and eleven-patch builds are derived from that file's strings,
# the milestone's binaries name the ten-patch path, and the current Linux candidate was built
# against the eleven-patch one. None of the three moves (tools/check_candidate_a.py evaluate,
# run in CI, and tools/check_sdk_variant.py --evaluate for the two references).
#
# Two variants, so that each change stays attributable (arbitrage 3, narrow form):
#
#   withBackports = false   rexglue-sdk-candidate-a-diag   0101-0103: the three diagnostics only
#   withBackports = true    rexglue-sdk-candidate-a        0101-0106: the diagnostics, then the
#                                                          three back-ports 87bf97d2, 4c26323f and
#                                                          48846eeb
#
# and, outside the A-candidate, one experimental build on top of its full variant (owner decision
# of 2026-12-13, docs/DECISIONS.md F-097):
#
#   withExperimentalEdram = true   rexglue-sdk-experimental-edram   0101-0106, then
#                                  patches/rexglue-sdk-experimental/0201: an init-only GPU setting
#                                  whose default is the SDK's behaviour. Built and tested here
#                                  only; the regeneration authorised for the A-candidate's two
#                                  variants does not extend to it, so nothing of the port is built
#                                  against it without the owner's authorisation.
#
# Every patch here touches src/ (outside src/codegen/) and tests/ only, never an installed header,
# a code generation template or the code generator: the generated text of the game cannot change
# (tools/check_candidate_a.py patches, run in CI). Whether the objects compiled from it are the
# same is checked on the owner's machine (docs/LOT-05C-B_LOCAL_MANDATES.md, M4 step 5).
{
  lib,
  rexglue-sdk,
  withBackports ? true,
  withExperimentalEdram ? false,
}:

assert lib.assertMsg (withExperimentalEdram -> withBackports)
  "rexglue-sdk-candidate-a: the experimental patch goes on the full variant only";

let
  dir = ../patches/rexglue-sdk-candidate-a;
  diagnostics = [
    (dir + "/0101-report-the-first-unclaimed-fault-once-with-its-context.patch")
    (dir + "/0102-report-the-context-of-a-refused-heap-release.patch")
    (dir + "/0103-count-the-silence-the-audio-callback-splices-in.patch")
  ];
  backports = [
    (dir + "/0104-decode-gamma-on-an-8888-to-gamma-render-target-transfer.patch")
    (dir + "/0105-stop-freeing-title-owned-apcs-after-delivery.patch")
    (dir + "/0106-remove-shared-memory-names-left-by-dead-processes.patch")
  ];
  experimental = [
    (../patches/rexglue-sdk-experimental
      + "/0201-let-the-last-render-target-stop-at-the-end-of-edram.patch")
  ];
  added =
    diagnostics ++ lib.optionals withBackports backports ++ lib.optionals withExperimentalEdram experimental;

  # The tests the patches add to the SDK's own suite, required by name. Measured, not derived:
  # docs/DECISIONS.md F-094 has the runs.
  diagnosticTests = [
    "unit.unclaimed fault: a maps line is parsed and its folder is dropped"
    "unit.unclaimed fault: stack words are copied only from a readable mapping, never past its end"
    "unit.unclaimed fault: the handler copies no stack word from an unreadable page, and stops at a readable mapping's end"
    "unit.unclaimed fault: the report is formatted into a bounded buffer that never overflows"
    "unit.unclaimed fault: threads that fault together record one report and every fault is counted"
    "unit.unclaimed fault: the real handler reports the first unclaimed fault once, with its context"
    "unit.heap release report: a refusal is still a refusal, and it is counted"
    "unit.heap release report: the description names the address, its region and the thread"
    "unit.heap release report: the host call chain names modules, not folders"
    "unit.audio underrun counter: start-up silence and spliced silence are told apart"
    "unit.audio underrun reporter: a line only when silence was spliced, at most every period"
  ];
  backportTests = [
    "unit.stale file mappings: a new name puts the process id after the prefix"
    "unit.stale file mappings: only the names of dead processes are removed"
    "unit.stale file mappings: only the exact form of a name is recognised"
    "unit.stale file mappings: live and unknown processes keep their names, and a refused removal stops nothing"
    "unit.stale file mappings: only ESRCH from kill makes a process dead"
  ];
  experimentalTests = [
    "unit.edram wrap: with wrapping the last render target may reach the first one's base"
  ];
  addedTests =
    diagnosticTests
    ++ lib.optionals withBackports backportTests
    ++ lib.optionals withExperimentalEdram experimentalTests;
  addedCount = builtins.length addedTests;

  # The eleven-patch figures, as nix/rexglue-sdk.nix writes them; the override replaces them and
  # fails to evaluate if they are not found, rather than silently checking the old figures.
  elevenFigures = "--total 1682 --passed 1673 --skipped 4";
  elevenCounts = "--count ppc.=1462 --count unit.=220";
  figures = "--total ${toString (1682 + addedCount)} --passed ${toString (1673 + addedCount)} --skipped 4";
  counts = "--count ppc.=1462 --count unit.=${toString (220 + addedCount)}";

  replaceOnce =
    from: to: text:
    assert lib.assertMsg (lib.hasInfix from text) "rexglue-sdk-candidate-a: '${from}' not found";
    builtins.replaceStrings [ from ] [ to ] text;
in
rexglue-sdk.overrideAttrs (old: {
  version =
    if withExperimentalEdram then
      "0.10.1-experimental-edram"
    else if withBackports then
      "0.10.1-candidate-a"
    else
      "0.10.1-candidate-a-diag";

  patches = old.patches ++ added;

  # What the patches must have done to the source, read from it before anything is compiled, and
  # for the diagnostic variant what must still be as at the pin.
  postPatch = old.postPatch + ''
    python3 ${../tools/check_candidate_a.py} source --source . \
      --expect ${if withBackports then "full" else "diagnostics"} \
      ${lib.optionalString withExperimentalEdram "--experimental-edram"}
  '';

  # The signal half of 0101 is checked from its object files, after they are compiled: the only
  # functions they may call are on the async-signal-safe list.
  postBuild = (old.postBuild or "") + ''
    python3 ${../tools/check_candidate_a.py} objects --build .
  '';

  checkPhase =
    replaceOnce elevenCounts
      "${counts} ${
        lib.concatMapStringsSep " " (name: "--require-passed ${lib.escapeShellArg name}") addedTests
      }"
      (replaceOnce elevenFigures figures old.checkPhase);

  postInstall = old.postInstall + ''
    printf '%s\n' ${lib.escapeShellArgs (map baseNameOf added)} >> "$out/share/rexglue-sdk/patch-set.txt"
  '';
})
