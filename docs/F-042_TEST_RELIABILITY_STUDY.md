# F-042 — a reliability study of the intermittent test

**2026-12-21. A study: no test, patch, SDK build, candidate or workflow is changed by it.**

The owner's mandate (F-102, arbitrage 13): *"Je demande une étude indépendante de fiabilisation du
test intermittent, dans un lot distinct. Reproduire la concurrence, étudier l'isolation des fichiers
temporaires, préserver les assertions, tester les exécutions répétées et parallèles, mesurer les
conséquences sur les dérivations Nix."* Limits: *"Aucune modification de la liste des échecs
attendus. Aucune relance automatique. Aucune modification des candidats existants sans arbitrage
complémentaire."* The rule of one manual re-run (F-044) stays in force until the owner decides.

Everything here was done in the cloud, on the pinned SDK's own sources and on this repository's
public CI logs. No game data, no launch, no regeneration. The scripts, the option patches and the
raw figures are in `docs/f042/`.

## 1. Findings

| | Finding | Kind |
|---|---|---|
| 1 | The race is **reproduced** with the pinned SDK's unmodified test code, with both failure signatures seen in CI, and the interleaving F-042 inferred is now **traced** | established |
| 2 | In CI, **4 of 225** test runs of the pinned suite failed this way (1.8 %; 95 % interval 0.5–4.5 %). In all four, the log shows two of the five cases running at once. The fifth recorded occurrence was on the owner's machine | established |
| 3 | It is intermittent because **Catch2 draws the test order at random at each build**. 56 of the 225 runs (25 %) put two of the five cases side by side; the rest could not fail | established |
| 4 | **Any of the five cases can fail**, not only the write-only one, and both cases of a pair can fail together | established, in the cloud only |
| 5 | **A second group has the same defect**: the two `VFS overwrite …` cases share `rexglue_vfs_overwrite_0`. They overlapped in 7 of the 225 CI runs and have not failed there; run side by side here, they fail. **Such a failure would not qualify for the re-run of arbitrage 13** | established |
| 6 | A private temporary folder per test process removes both races, with every assertion unchanged | established, §4 |
| 7 | Every correction moves the store path of the build it is applied to. `nix build --cores 1` does not: it prevents the race with the derivation unchanged, at the price of a slow build | established, §5 |

## 2. How the race works

`tests/unit/core/filesystem_test.cpp` and `tests/unit/core/vfs_overwrite_test.cpp` name their
temporary file from a counter that starts at 0 in each process. `catch_discover_tests` runs every
case as its own process, so each group has one name for all its cases:

| Group | Cases | Shared name |
|---|---|---|
| `OpenExisting …` | 5 | `rexglue_filesystem_test_0.bin` |
| `VFS overwrite …` | 2 | `rexglue_vfs_overwrite_0/` (removed and re-created by each case) |

Every other use of the temporary folder in the pinned suite was read, and in the patches that add
tests: each has a name of its own per case, or a random or clock-based one. One name outside the
temporary folder is only clock-based, `xenia_memory_<ticks>` in `/dev/shm`, from the runtime itself.
Two processes would have to read the same tick; that was not seen, and is outside this study.

**The interleaving, traced** (`docs/f042/interleave.sh`; `strace` holds one system call back, the
test code is unmodified):

| | Write-only case | Neighbour | Outcome |
|---|---|---|---|
| truncated | writes, closes, is about to re-open for reading | opens the same file with `O_TRUNC`, has not written yet | reads 0 bytes: lines **114 and 115**, the signature of runs nº 28 and 88 |
| removed | the same | runs whole and deletes the file | `ENOENT`: line **110**, the signature of runs nº 45 and 71 |
| alone | the same delay, no neighbour | — | passes |

**Why it comes and goes.** The bundled Catch2 lists tests in random order by default.
`unit_tests` is listed once, when it is linked, and `ctest` numbers and starts the cases in that
order. The 225 CI runs show 219 different placements of the five cases. The distance between the two
closest ones follows a uniform shuffle: within three starts in 27 % of the runs, against 25 %
expected. So one build tree has one fixed order, and repeating `ctest` in it does not measure
the intermittence; each iteration below draws a new order.

## 3. Reproduction

**Pairs.** Two cases started 0 to 10 ms apart, on a 4-core container:

| Group | Pairs run | Pairs with a failure | Cases that failed at least once |
|---|---|---|---|
| `OpenExisting …`, 20 ordered pairs | 2 200 | 41 | all five; the write-only case most often |
| `VFS overwrite …`, 2 ordered pairs | 1 100 | 21 | both |

**Whole unit suite**, the 220 `unit.` tests, a new random order each time:

| Tests | `ctest -j` | Runs | Two `OpenExisting` cases at once | Two `VFS overwrite` cases at once | Runs refused |
|---|---|---|---|---|---|
| as it is | 4 | 400 | 87 | 14 | **2** |
| as it is | 16 | 150 | 108 | 11 | **2** |
| T | 4 | 150 | 36 | 5 | **0** |
| T | 16 | 150 | 105 | 15 | **0** |
| L | 4 | 150 | 0 | 0 | **0** |
| L | 16 | 150 | 0 | 0 | **0** |
| W | 4 | 150 | 26 | 3 | **0** |
| W | 16 | 150 | 107 | 16 | **0** |

T, L and W are the options of §4. The four refusals of the unmodified suite are five failures of three
different `OpenExisting` cases; in one run two cases failed together. All four runs had an overlap.
Most of the option runs shared the machine with an SDK compilation; their overlap counts (T and W)
are those of the unmodified suite.

The three full runs of all 1 682 tests made here were accepted (the five known failures, no other).
The 1 462 `ppc.` tests are numbered after the unit tests and use no temporary file.

**In CI** (`docs/f042/ci_overlaps.py`, `ci_test_runs.csv`): runs nº 1 to 94, every finished job, all
attempts.

| | Runs with an overlap | Runs with a failure | Failures without an overlap |
|---|---|---|---|
| `OpenExisting …` | 56 of 225 | 4 | **0** |
| `VFS overwrite …` | 7 of 225 | 0 | 0 |

One run of the workflow now tests the pinned suite **seven times** (eleven, ten, three A-candidate
builds, then A and A+0107), and a commit on a pull request starts two runs. At 1.8 % each, taken as
independent, that is about a **12 %** chance of a red run and **22 %** per commit. The rate per build
has not visibly grown; the number of builds has. F-042's *"one CI build in thirty-one"* was the
count on its first day.

## 4. Isolation, with the assertions kept

Four ways were tried in scratch trees. None is applied to the repository.

| | What it does | Covers | Changes |
|---|---|---|---|
| **T** — `docs/f042/option-T-unique-folder.patch` | each fixture takes a folder claimed under a random name; upstream does the same from v0.11.0 on (`TempFolder`) | both groups | test sources only |
| **L** — `option-L-ctest-lock.patch` | a CTest `RESOURCE_LOCK` per group: its cases never run together | both groups, by name | test CMake only; must be re-made for each patch set that edits the same file |
| **W** — `option-W-launcher.sh` | a launcher gives each test process its own `TMPDIR` (`CMAKE_CROSSCOMPILING_EMULATOR`) | every temporary file, known or not; not `/dev/shm` | build recipe only; it uses a CMake variable for something it was not made for |
| **S** — `ctest -j 1` in the check phase | nothing runs in parallel | everything | build recipe only |

| Side by side | As it is | T | W |
|---|---|---|---|
| `OpenExisting …`: pairs with a failure, of 2 200 | 41 | **0** | **0** |
| `VFS overwrite …`: pairs with a failure, of 1 100 | 21 | **0** | **0** |

L and S are judged on the suite runs (§3): with L no two cases of a group ever overlapped.

**The assertions.** T leaves every `TEST_CASE`, `REQUIRE` and `CHECK` line of both files identical
(compared line by line). They also still detect a real defect. Two were put into the SDK's
`FileHandle` in a scratch tree, and the original and the T tests were run against each:

| Defect introduced | Original tests | T tests |
|---|---|---|
| none | 7 cases pass, 57 assertions | the same |
| `Write` ignores the requested offset | 1 case fails, `CHECK(buffer[1] == patch)` | the same assertion |
| every handle is opened read-only | 5 cases fail, 6 assertions | the same 6 assertions |

## 5. Consequences for the Nix derivations

**Store paths** (evaluated, `docs/f042/options.nix`; first eight characters):

| Build | As it is | T | L | W | S |
|---|---|---|---|---|---|
| `rexglue-sdk-nine` | `9ylvyfp6` | `x7ysw4cs` | `q1j6yxgc` | `yx8813dq` | `2ln367l2` |
| `rexglue-sdk-ten` | `l8k5skhg` | `iwfb3ram` | `sy1yf9p1` | `4v0w3sn2` | `3ljx2xzq` |
| `rexglue-sdk` (eleven) | `wdj0wmbh` | `alzdy227` | `zwk486fa` | `hmjm6q6p` | `4i2r48aq` |
| `rexglue-sdk-candidate-a-diag` | `1qd1na95` | `791g6gsn` | `mxyljbgp` | `7l9zmfgv` | `ni8kks9a` |
| `rexglue-sdk-candidate-a` | `8bsjj9ir` | `ncc25cmy` | `9hkrwwfc` | `wk0014c3` | `g3vg9gjb` |
| `rexglue-sdk-experimental-edram` | `09898jiv` | `g18cd5dm` | `riv8hjv5` | `zlgnj9kj` | `zfdrhwfq` |
| `rexglue-sdk-candidate-a-depth` | `r9jhp92k` | `m9sa34hh` | `hqar8f6p` | `r7f8aqn0` | `9wcg3la8` |

* Every option moves the path of every build it is applied to. Applied to one build by an override
  it moves that build alone; applied to the eleven-patch SDK it also moves the four built on it.
* The **ten-patch** path is the one the milestone's binaries name and the **eleven-patch** path the
  one the current Linux candidate was built with. **No correction can go into them** without giving
  up those records.
* The expected figures and the list of expected failures stay as they are with every option.

**Contents.** The eleven-patch SDK and the same with T, both built here in the Nix sandbox with
their full checks:

| | As it is | With T |
|---|---|---|
| Store path | `wdj0wmbh…`, the recorded one | `alzdy227…` |
| Content hash | `sha256-4QwKQL9W…`, the recorded one | `sha256-PRV0qk76…` |
| Test run | 1 682 tests, 1 673 passed, 5 failed as expected, 4 skipped | the same |
| Files | 1 240 | 1 240, **all identical** once each tree's own store hash is read as equal |

So the tests are an input of the store path but leave no trace in what is installed: the content
hash differs only because each file that names its own path names another one. An integrated patch
would add one line to `share/rexglue-sdk/patch-set.txt`.

**`--cores 1`, the way that moves nothing.** The check phase runs `ctest -j "$NIX_BUILD_CORES"`,
and that value is a build setting, not an input of the derivation. `nix build … --cores 1` therefore
keeps the store path and runs one test at a time. It also compiles on one core:

(measurement running)

It applies to every existing build, the ten- and eleven-patch ones included.

**The other candidates.** B (v0.14.0) and C (v0.15.0) take a randomly named folder per case for both
groups (read in their sources). 26 CI runs of them show no failure. The defect ends with the pin, whenever the owner
decides the migration.

## 6. Options and arbitrages for the owner

**E-1 — the correction.**

| | | For | Against |
|---|---|---|---|
| A | nothing; the re-run rule stays | no path moves | about one red commit in five |
| **B, recommended** | **T, as a new patch of the A-candidate line only, held until that line is next moved on purpose**. D-2 keeps A as it is until the macOS and Windows validations | upstream's own approach; no path that M3-D, M4 or D-2 relies on moves | nothing changes until then; afterwards the ten- and eleven-patch jobs keep the race: two builds in seven |
| C | T in the A-candidate line now | five builds in seven corrected at once | moves the recorded A path (`8bsjj9ir…`) and A+0107's just before M3-D, against D-2 |
| D | wait for v0.15.0 (C-1) | nothing to maintain | no date |

B can be decided now and cost nothing now. If the migration comes before A is moved, B becomes D.

**E-2 — the re-run.** Keep one manual re-run, and on the owner's machine make it with
`--cores 1`, so that it cannot meet the race again. **Recommended.** In CI the re-run repeats the
job as written; using `--cores 1` there would be a workflow change and about 25 minutes per build.

**E-3 — what counts as F-042.** Today: exactly one unexpected failure, an `OpenExisting …` case.
Two failures with the same cause fall outside: a `VFS overwrite …` case, and two cases of one pair
failing together. **Recommended:** the unexpected failures are one or two cases **of one group**,
**and** the log shows them, or the failed one and a neighbour, running at the same time. This is wider
on the names and stricter on the proof: a failure with no overlap would no longer qualify.
All four CI occurrences meet it. Until the owner decides, the rule of F-044 applies as written.

## 7. Limits

* The rates of §3 are this container's. The pairs are started together on purpose, so their rate is
  that of a collision, not of a build.
* The 22 % per commit assumes independent builds and rests on four events.
* The shuffle of §3 re-orders the discovered list with a script instead of relinking; it stands for
  Catch2's own order, which the CI placements show to be uniform.
* T was built and checked on the eleven-patch SDK. On the A-candidate line it was evaluated, not
  built. Windows and macOS were not tried: T uses the C++ standard library only, and
  `std::filesystem::create_directory` reports on each of them whether it created the folder.
* A first series for W was discarded: it had run without the launcher, because the script re-used a
  test list saved earlier. The script was corrected and the series run again; the figures are the second.
* The occurrence on the owner's machine is recorded from F-042; its log was not available here.

`BUG-001` to `BUG-008` are not concerned and stay open. F-042 stays open too.

## 8. Independent review

(pending)
