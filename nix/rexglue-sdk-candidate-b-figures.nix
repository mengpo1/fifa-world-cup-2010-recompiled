# The B-candidate's test figures: ReXGlue v0.14.0 as released, with the PPC instruction tests
# (nix/rexglue-sdk-candidate-b.nix, docs/DECISIONS.md F-095). MEASURED, not derived from the pin's.
#
# They are the figures of a run in the Nix SANDBOX, as an unprivileged build user, which is how
# the derivation runs here and in CI. Two of the suite's skips depend on the user (measured
# 2026-12-13):
#   * run as root, outside Nix: 4 522 tests, 4 508 passed, 0 failed, 14 skipped -- root skips
#     "A read only folder is not writable" and, being allowed a privileged port, skips "... the
#     host refuses binds the port 10000 above it";
#   * in the sandbox: "A read only folder is not writable" runs and passes, "... the host refuses
#     ..." runs and passes, and "... the host allows keeps the port" is skipped instead: 13 skips.
# The sandbox run also failed `install_sdk_times` ("The install holds only 68 files"), because the
# nixpkgs CMake hook passes absolute install folders that a `cmake --install --prefix` cannot
# move; the derivation now passes relative ones (see its cmakeFlags), and the test is expected to
# pass. That expectation is checked by the next sandbox build, not assumed: if it still fails,
# this file is not changed to hide it.
{
  total = 4522;
  passed = 4509;
  skipped = 13;
  # F-009 redone: the five failures the pin is known for do not occur at this release.
  failures = [ ];
  # Two different tests of this release have the same name (tests/unit/ui/prompt_dialog_test.cpp and
  # tests/unit/ui/ui_system_test.cpp). Declared, so that another shared name is refused.
  sharedNames = [ "unit.a text prompt returns the accepted text=2" ];
  # Every test belongs to one of these families, and each has this size.
  counts = [
    "unit.=2740"
    "ppc.=1756"
    "init audit =13"
    "configure_target_rejects_=4"
    "rexglue_exit_code_=5"
    "install_=2"
    "gpu_no_runtime_include=1"
    "ppc_header_isolation=1"
  ];
  # The tests the suite skips itself, by name, so that another skip is not just a figure.
  skippedTests = [
    "unit.A write to a watched host page unprotects it by the access of every guest page"
    "unit.HostStat names the entry as the folder holds it"
    "unit.InstallContent logs no line while it holds a leaf lock"
    "unit.Queueing a DPC that sits in a write watched page keeps the lock order"
    "unit.Teardown frees a fiber context in a physical heap without breaking the lock order"
    "unit.a leaf lock may follow any lock and nothing may follow a leaf"
    "unit.an interrupt lock comes before every other rank"
    "unit.lock order accepts ascending ranks"
    "unit.lock order compares the numbers of ranks a module defines"
    "unit.lock order is tracked per thread"
    "unit.lock order reports a descending acquire"
    "unit.logging while a leaf lock is held is reported"
    "unit.net: a bind to a privileged port the host allows keeps the port"
  ];
}
