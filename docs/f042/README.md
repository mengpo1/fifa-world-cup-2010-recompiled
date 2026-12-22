# Scripts, options and figures of the F-042 study

They go with `docs/F-042_TEST_RELIABILITY_STUDY.md`. **The option files are proposals, option T being the one retained
for the A-candidate line's next voluntary change (F-105): nothing in
the build, in `patches/` or in the workflow uses them.** The scripts need a build tree of the pinned
SDK at `/build/source`, where the Nix sandbox compiles it.

| File | What it is |
|---|---|
| `ci_overlaps.py`, `ci_test_runs.csv` | the reading of the public CI logs, and one line per test run |
| `run_pairs.py` | two cases started 0 to 10 ms apart, many times |
| `run_suite.py` | the suite many times, in a new order each time |
| `interleave.sh` | the interleaving under `strace` |
| `figures.json` | what `run_pairs.py` and `run_suite.py` gave |
| `option-T-unique-folder.patch`, `option-L-ctest-lock.patch`, `option-W-launcher.sh` | three of the four options (the fourth is `ctest -j 1`) |
| `options.nix` | every build with each option applied by an override, to evaluate its store path |
| `compare_outputs.py` | two installed SDKs compared file by file |
