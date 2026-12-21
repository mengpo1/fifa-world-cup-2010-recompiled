# The C-candidate's test figures: ReXGlue v0.15.0 as released, with the PPC instruction tests
# (nix/rexglue-sdk-candidate-c.nix, docs/LOT-05C-C_SDK_V0150_STUDY.md §9). MEASURED, not derived
# from the pin's or from the B-candidate's.
#
# Measured on 2026-12-21 in the Nix SANDBOX, as an unprivileged build user, which is how the
# derivation runs here and in CI: 4 904 tests, 4 890 passed, 0 failed, 14 skipped, ctest exit 0.
# The first build ran with the B-candidate's figures in place of these, and the derivation's own
# check REFUSED it (6 anomalies: the totals and the skip count) -- the check works on this release.
#
# Against v0.14.0 (the B-candidate, 4 522 / 4 509 / 0 / 13): 382 more tests, all in the unit family
# (2 740 -> 3 121) except one more "init audit" test (13 -> 14); the PPC family is the same size
# (1 756). The fourteenth skip is new: "A run limit stops the app with exit code 0" skips itself in
# a Release build, by its own SKIP("the run limit handler is compiled out of Release")
# (tests/unit/app/app_test.cpp:306-313 at v0.15.0). The thirteen others are the B-candidate's, by name.
{
  total = 4904;
  passed = 4890;
  skipped = 14;
  # No failure: the five the pin is known for do not occur (as at v0.14.0).
  failures = [ ];
  # The one name two different tests share at v0.14.0 is still shared, and still the only one.
  sharedNames = [ "unit.a text prompt returns the accepted text=2" ];
  # Every test belongs to one of these families, and each has this size.
  counts = [
    "unit.=3121"
    "ppc.=1756"
    "init audit =14"
    "configure_target_rejects_=4"
    "rexglue_exit_code_=5"
    "install_=2"
    "gpu_no_runtime_include=1"
    "ppc_header_isolation=1"
  ];
  # The tests the suite skips itself, by name, so that another skip is not just a figure.
  skippedTests = [
    "unit.A run limit stops the app with exit code 0"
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
