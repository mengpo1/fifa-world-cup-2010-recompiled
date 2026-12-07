# Roadmap

The goal this roadmap was ordered by — a **first playable match on Linux** — was reached on
2026-12-07. Lots 00 to 05 are **closed** (`docs/DECISIONS.md` F-031). What is open is LOT-05B, the
stabilisation of that result, and after it macOS and the launcher.

Every lot says what it depends on, what proves it done, and — for a closed one — what it left
behind. Nothing after LOT-05B starts without the owner's go-ahead.

**The order after LOT-05B is set** (the owner, 2026-12-07, F-041): **LOT-06, macOS, is the priority
once Linux is stabilised**, and no side project that this transition does not need is to be opened
before it. A Windows build check comes before LOT-07, not before LOT-06 (arbitrage 9).

## The numbering, and the names that do not follow it

**The numbering of this document is the official one**, and the closure is made against it. Two
other uses of the same labels exist and are not renamed, because they are history:

| Name in use | Where | What it is in this roadmap |
|---|---|---|
| "LOT-01" | `docs/LOT-01_EXECUTABLE_COMPARISON.md`, `docs/LOT-01_SDK_ON_LINUX.md`; the mandate *"LOT-01 — Compatibilité des exécutables et préparation Linux"* | LOT-01 (the comparison of the two copies) **and** LOT-02 (the SDK under Nix) |
| "LOT-02" | `docs/LOT-02_PROTOCOL.md`; the mandates of 2026-12-06 and 2026-12-07 on the edition, the first generation and the two launches; *"Prépare la clôture de LOT-02"* | the resolution of LOT-01, then LOT-04 and LOT-05. Its §3 is LOT-06 material |

So the *"clôture de LOT-02"* the owner asked to have prepared on 2026-12-07 is, in this numbering,
the closure of lots 01, 04 and 05 — which the table below carries out together with the rest.

## The path

```
LOT-00 feasibility  ──►  LOT-01 the disc question  ──►  LOT-02 SDK under Nix        all closed
                                                          │
                            LOT-03 the platform seam  ◄───┤
                                                          │
                            LOT-04 first Vulkan run   ◄───┘
                                     │
                            LOT-05 first match on Linux                      closed 2026-12-07
                                     │
                            LOT-05B Linux stabilisation                               open
                                     │
                            LOT-06 macOS/MoltenVK                the priority after LOT-05B; prepared
                                     │
                            Windows CI validation                        before LOT-07 (arbitrage 9)
                                     │
                            LOT-07 launcher and packaging                              not started
```

## The closure of lots 00 to 05

| Lot | Its "done when" | Verdict | Evidence | Left behind, and where it went |
|---|---|---|---|---|
| **00** Feasibility | the five study documents exist and the two deciding findings are named | **closed** 2026-12-06, validated by the owner | `docs/FEASIBILITY.md`; F-001, F-002 | nothing |
| **01** The disc question | the owner has chosen, and the configuration is known valid against our image | **closed** 2026-12-06 by the owner's choice (F-020): our 0.0.0.3 copy is kept | route C measured (`docs/LOT-01_EXECUTABLE_COMPARISON.md`, F-016); route B taken and costed (F-017); the configuration rebuilt with its evidence (F-022 to F-026) | "known valid" rests on a clean generation, a clean link and one played match. LOT-05B's trials widen it. The request to upstream (F-011) is moot and was not recorded as sent |
| **02** The SDK under Nix | the SDK builds under `nix build` with its own suite green, and the fetch exponent reads word 3 | **closed** 2026-12-06, with its criterion **restated**: the suite is not green and was never going to be | F-008, F-012, F-014; patch `0009`; then `0010` (F-021) | the suite's verdict is *1 668 passed, 5 failed by name, 4 skipped* (F-009), not "green". The four time failures stay unfixed (F-010) and reachable only outside 1678–2262 |
| **03** The platform seam | the executable links on Linux, and the Windows presets are untouched | **closed** 2026-12-06 | three changes instead of the four planned: the data folder, the launcher hand-off, CMake | **the Windows build has not been made from this fork.** The presets gained a host condition, `RC` and the icon moved inside `if(WIN32)`, and `tools/setup_sdk.ps1` applies the SDK patches by glob, so Windows receives 0009, 0010 and 0011 untested there. Arbitrage 9 below |
| **04** First Vulkan run | a window, a rendered menu, and the app's log line showing both settings on | **closed** 2026-12-07 | `unclipped draws on CPU=true, invalid fetch constants=true`, read from the log (F-028) | the boot-fix hook of F-026 was never needed: no access violation in 538 s. Invalid fetch constants measured **0**, so that setting is kept as upstream's precaution, not on a measurement of ours |
| **05** First playable match | the owner says they played a match | **closed** 2026-12-07: *"tout fonctionne parfaitement"*, formally validated the same day | F-028; the milestone `first-playable-match-linux-20261207` | one match, one session. The executable's reproducibility was **not** measured (F-036). Route A (F-029) is how that build runs |

**What the closure is not.** It is not a claim that the port is finished, that every mode works, or
that the build can be reproduced. It says the six lots met their criteria as recorded above, with
the reserves in the last column carried forward rather than dropped.

## LOT-00 — Feasibility  *(closed)*

The reference commit is pinned, the project is read file by file, the Windows coupling is counted,
the two GPU settings are checked on the Vulkan path at both SDK versions, our XEX hashes are
measured against the expected ones, and the five documents exist.

**Outcome**: feasible. Two findings decided the rest — the pinned SDK's Vulkan exponent-bias bug, and
the mismatch between our copy and the one upstream was built from. See `docs/FEASIBILITY.md` §0.

## LOT-01 — The disc question  *(closed: route C measured, then route B taken)*

**Depended on**: LOT-00. **Blocked**: everything downstream that generates code.

Our two XEX hashes differ from the ones upstream was built from, and its 17 027 lines of code
pointers are tied to its image. The technical referential's own audit already ruled that such a
configuration *"cannot be assumed valid"*, and the referential's state is what happens when one is
used anyway: 5 373 extra function seeds, 1 146 one-instruction function fragments. That project was
built from **the same disc as this one** — what did not fit was its configuration (F-035).

| | Route | What happened |
|---|---|---|
| C | Measure first how far apart the two images are | **done first**: the same release built twice, 0.0.0.2 against our 0.0.0.3 (F-016) |
| A | Obtain the exact disc upstream was built from | recommended by F-007 on an *estimate* of route B's cost, accepted in principle, then **abandoned** when the cost was measured (F-020) |
| B | Rebuild the configuration against our image with upstream's own tools | **taken.** 1.4 s for the pointers (F-017); the real work was `setjmp`/`longjmp`, `function_table_base`, the hooks and ten boundaries (F-022 to F-026) |

## LOT-02 — The SDK under Nix, with the Vulkan fix  *(closed)*

**Depended on**: nothing. Ran in parallel with LOT-01.

`flake.nix` pins `bd833a2` with submodules — a tree **identical to the `v0.10.1` tag** — and
`nix/rexglue-sdk.nix` applies upstream's eight patches and the backported
`0009-spirv-fetch-exp-adjust-word`. The build found and fixed one real Linux defect (F-008). `0010`
was registered later the same day (F-021), and `0011` on 2026-12-07 (F-032): three builds of the
same pin now exist, and F-031 says which is which.

## LOT-03 — The platform seam  *(closed, and smaller than planned)*

**Depended on**: nothing.

Upstream already guards `crash_handler.cpp` and `debug_watch.cpp` with `#ifdef _WIN32` and a no-op
`#else`, so only **three** changes were needed: the data folder (XDG on Linux,
`~/Library/Application Support` on macOS), the launcher hand-off (a message instead of
`ShellExecute`), and CMake (the `RC` language and the icon resource inside `if(WIN32)`, plus
`linux-x64` presets). The Windows presets carry a host condition so a Linux shell does not list
them.

## LOT-04 — First Vulkan run  *(closed)*

**Depended on**: LOT-01, LOT-02, LOT-03.

Generated, built and started on Linux, with the private build tree of `docs/BUILDING_LINUX.md`.
The first launch stopped on the module's file name (F-029); the second reached the menus and a
match.

## LOT-05 — First playable match on Linux  *(closed 2026-12-07)*

**Depended on**: LOT-04. **This was the goal, and it is reached.**

> Validated by the owner after the second trial, in their words: *"tout fonctionne parfaitement"*,
> and formally on the same day: *"Je valide formellement le premier match jouable sous Linux."*
> The state is a read-only milestone, the project's **functional reference** (F-031). F-028 records
> what the log measured and what it could not.

## LOT-05B — Linux stabilisation  *(open)*

**Depends on**: LOT-05. Ordered by the owner on 2026-12-07 in five parts, then, after the
independent review, by a second mandate the same day: four reserves on the rebuild tool, six
arbitrages, and the order of the validation (F-039, F-040, F-041).

| Part | What it is | State |
|---|---|---|
| A | Closure of lots 00 to 05; documents, decisions and protocols harmonised | written (this document, F-031, F-035). The independent review returned four reserves, R-12 to R-15, all of them on part C |
| B | Patch 0011: the module is loaded from the folder of the executable | integrated, built and measured: 1 682 tests, 1 673 passed, 5 failed, 4 skipped (F-032, F-033, F-034). **Not yet run with the game** |
| C | A complete build from a pristine private tree | **prepared, and the review's four reserves treated** (F-039): `tools/rebuild_milestone.py` confines what it starts to the work folder, refuses to run on an unprotected milestone without changing it, verifies a continued tree again, and ends with one of four verdicts. Run on synthetic data only; the real run needs the owner's machine (F-036) |
| D | Functional validation: the module-load trial first, then seven trials | **prepared**: `docs/LOT-05B_VALIDATION.md`. Every step waits for the owner's availability (F-037, F-041) |
| E | LOT-06 prepared, not started | written: `docs/LOT-06_MACOS_PREPARATION.md` (F-038) |

### The order of what remains, all of it on the owner's machine and with the owner

| | Step | Where it is written | State |
|---|---|---|---|
| 1 | A lasting garbage-collection root for the ten-patch SDK (arbitrage 8), and its content hash read there (arbitrage 11) | `docs/REPRODUCIBILITY.md` §4.4 step 0, §2 | commands verified on another machine; **not run on the owner's** |
| 2 | The real rebuild of the **ten-patch milestone** | `docs/REPRODUCIBILITY.md` §4.4 | not run |
| 3 | The **eleven-patch candidate** | `docs/LOT-05B_VALIDATION.md` §1, P2 | not run |
| 4 | **Trial 0**: the module loads with no `LD_LIBRARY_PATH` and no workaround link | `docs/LOT-05B_VALIDATION.md` §2 | not run |
| 5 | The campaign, trials 1 to 7 | `docs/LOT-05B_VALIDATION.md` §3 to §9 | not run |

**The SDK's tests are not a validation of the game**, and this roadmap does not count them as one:
parts B and C are measured on the SDK and on synthetic data, and the game is validated by steps 4
and 5, by the owner.

**Done when**: the reserves of the review are closed; the complete rebuild has been run and its
verdict recorded **whatever it is**; the trials have been run by the owner and their results
recorded; the milestone is byte for byte what it was; and the owner has merged. No merge before
the reserves are closed and the validation is done (the mandate of 2026-12-07). **Nothing about
the upstream projects is among these conditions**: arbitrage 10 is closed, and by the owner's
decision it is no prerequisite of this lot's closure (F-043).

**What it must not do**: move the SDK from `bd833a2`, modify the old port, modify the milestone,
start anything on the owner's machine without the owner, publish anything private, or merge early.

## LOT-06 — macOS Apple Silicon  *(the priority after LOT-05B; prepared, not started)*

**Depends on**: LOT-05B, and the owner's go-ahead. **It is what comes next** (the owner,
2026-12-07, F-041): nothing peripheral is opened between the Linux stabilisation and this lot
unless the transition itself needs it.

Build the pinned SDK's Vulkan backend under MoltenVK and read what it refuses. Still the largest
unknown of the plan (`FEASIBILITY.md` §7 R2). `docs/LOT-06_MACOS_PREPARATION.md` orders the
measurements and the stop criteria; no implementation exists. The SDK stays at `bd833a2` for it.

## LOT-07 — Launcher and distribution

**Depends on**: LOT-05, LOT-06 for the macOS half, **and a Windows build of this fork validated in
CI** (arbitrage 9, decided 2026-12-07). Until that job exists and passes, "the Windows build is kept
working" is a reading of the changes, not a build: patches 0009 to 0011 reach Windows through
`tools/setup_sdk.ps1` and none has been compiled there. The job is **not started**: it is a
precondition of this lot, not a part of LOT-05B or of LOT-06.

Avalonia UI as the WPF replacement, then packaging. F-006 is still a proposal.

## Arbitrages

### Settled

| | Question | Answer |
|---|---|---|
| 1 | LOT-01: disc A, revalidation B, or measure first C? | C, then **B** (F-020) |
| 2 | Keep the SDK at `bd833a2` or move to v0.11.0+? | **kept**; the mandate of 2026-12-07 rules out a major version change |
| 3 | Make the GitHub fork now or after LOT-01? | made on 2026-12-06 (F-002) |
| 4 | Carry the Nix machinery and the data protections across? | both carried (F-005, F-013) |
| 5 | Keep the Windows build working? | **yes** (F-005) — see arbitrage 9 for what that has not yet been checked against |
| 6 | Integrate patch 0011 now or after the first match is secured? | integrated on 2026-12-07 as its own step, on the owner's validation (F-032) |

### Decided by the owner on 2026-12-07 (F-040), and where each stands

| | Question | Decision | State |
|---|---|---|---|
| 7 | Tag the commit the milestone was built from (`1f5f9fe`) in git? | **yes: create and publish the tag** | the annotated tag `first-playable-match-linux-20261207` was created on `1f5f9fe`, and **its publication was refused** to the session that made it: that session may push its branch and no tag. The two commands are in F-040 for the owner. Until then the commit is reachable from two published branches, and from no tag |
| 8 | Keep a garbage-collection root for the ten-patch SDK on the owner's machine? | **yes** | the command is `docs/REPRODUCIBILITY.md` §4.4 step 0; it was run on another machine, where it roots the path without building anything. **Not run on the owner's machine.** The rebuild tool now reports an SDK that no lasting root keeps |
| 9 | Check the Windows build of this fork? | **yes, as a CI job, before LOT-07** | recorded as a precondition of LOT-07. **Not started**, deliberately: LOT-06 comes first |
| 10 | Send the relevant defects to the upstream developers? | first **yes, after verification**; then **amended by the owner the same day: no contact with either upstream, the report kept as internal documentation with no external publication** (F-043) | **closed.** The verification was made and is kept in `docs/UPSTREAM_REPORTS.md`; nothing was sent and nothing is to be. **Not a condition of LOT-05B's closure** |
| 11 | Compare the ten-patch SDK's content hash between machines? | **yes** | **measured between three machines that are not the owner's**: the CI job `sdk-ten` built it on two hosted runners and both report the content hash recorded from the cloud container. **The owner's machine has not been read**: one command (`docs/REPRODUCIBILITY.md` §2) |
| 12 | Make CI fail, and not only report, when an SDK it builds has the recorded store path and other bytes? | **not yet: the check stays informative for now** | unchanged, and now said in the workflow itself. To be asked again once the observation is longer |

### Open, for the owner

| | Question | Our recommendation |
|---|---|---|
| 13 | The pinned SDK's own test suite has a race that failed one CI build in thirty-one (F-042). Leave it, retry it in CI, or patch it in the eleven-patch SDK? | **leave it, and run a failed job again by hand**, for now. The ten-patch SDK cannot be changed at all — its store path is the milestone's — so the race has to be lived with there whatever is done elsewhere. A twelfth, test-only patch would cure the eleven-patch build and **move its store path**; if the owner wants it, the moment is **before the candidate is built** (step 3 of LOT-05B), not after. A narrow automatic retry in CI — only when the one unexpected failure is an `OpenExisting` case — is the middle course, and is a tool to write and test, not a line of YAML |
