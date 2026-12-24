// The stand-in for a recompiled module: one exported function, so the host can tell that the
// library it loaded is this one and that its code runs.
extern "C" __attribute__((visibility("default"))) int sdkcheck_demo_answer() {
  return 2010;
}
