# Roadmap

The goal this roadmap was ordered by — a **first playable match on Linux** — was reached on
2026-12-07. Lots 00 to 05 are **closed** (`docs/DECISIONS.md` F-031). What is open is LOT-05B, the
stabilisation of that result, and after it macOS and the launcher.

**Where things stand on 2026-12-12**: **LOT-05B is CLOSED** (F-090). The owner validated its
closure, *"technique et fonctionnelle … avec toutes ses limites documentées"*, and pull request nº 2
is **merged into `lot-00-feasibility`** by the merge commit `16aa6a9e1f3b0d55b9ee18cbb024dfc6ab20b501`.
**Closing the lot closes no anomaly**: **`BUG-001` to `BUG-008` are all open** and pass into the scope
of **LOT-05C** — the owner's insertion of 2026-12-10, before LOT-06 — with `BUG-007` keeping its
criticality. **LOT-05C and LOT-06 are not started**, and each waits on the owner's go-ahead. Pull
request nº 1, from `lot-00-feasibility` to `main`, is a **draft, untouched and not merged**.

**Since 2026-12-13 (F-093 to F-095)**: LOT-05C-A's study was submitted (F-092) and **the owner
validated its ten arbitrages**. **LOT-05C-B is under way**: an A-candidate SDK (the eleven patches,
three diagnostics, three back-ports) and an independent B-candidate (ReXGlue v0.14.0) are built and
tested as SDKs; the verifications and trials on the owner's machine are **prepared, not run**
(`docs/LOT-05C-B_LOCAL_MANDATES.md`). **No anomaly is closed.** LOT-06 is not started.

**Since the review of 2026-12-13 (F-097)**: M1, M7, M2 and M3 are **authorised, in that order**,
for the owner to run on their machine; an experimental EDRAM patch is prepared outside the
A-candidate, off by default, not tried; 0104's D3D12 validation is deferred to the Windows
validation after LOT-06; reserves R-41 to R-46 are treated in the cloud. Nothing was merged at that date.

**Since 2026-12-23 (F-108)**: LOT-05C-A to LOT-05C-D, the F-042 study, the object comparison and their
closure file, pull requests **nº 3 to nº 9, are merged into `lot-00-feasibility`** (`71c126f`), CI green.
**No anomaly is closed**, the reference SDK has not moved, and LOT-06 is not started. LOT-05C goes on with the
sessions on the owner's machine, M3-D first.

**Since 2026-12-24 (F-109)**: pull request nº 10 is merged (`0d21ae4`). **The order is validated**: M3-D, then M4,
AUDIO-01 where it fits, M5's sessions and the rest of M6, the protocols of `BUG-006` and `BUG-005`, then the choice
of corrections and the migration, then LOT-06. The last two are **not authorised at this stage**.

Every lot says what it depends on, what proves it done, and — for a closed one — what it left
behind. Nothing after LOT-05B starts without the owner's go-ahead.

**The order after LOT-05B is set** (the owner, 2026-12-07, F-041 and F-044): once LOT-05B is
closed, **LOT-06 — the native port to macOS on Apple Silicon — is the absolute priority**, and no
side project is opened before it. The Windows build check comes **after LOT-06 and before LOT-07**
(arbitrage 9).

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
                            LOT-05B Linux stabilisation                      closed 2026-12-12
                                     │                          eight anomalies open, passed to LOT-05C
                                     │
                            LOT-05C graphics and sound anomalies    the owner's insertion of 2026-12-10
                                     │
                            LOT-06 macOS/MoltenVK        the priority once LOT-05C is done; prepared
                                     │
                            Windows CI validation         after LOT-06, before LOT-07 (arbitrage 9)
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

## LOT-05B — Linux stabilisation  *(CLOSED 2026-12-12 — F-090; pull request nº 2 merged; eight anomalies open, passed to LOT-05C)*

**Depends on**: LOT-05. Ordered by the owner on 2026-12-07 in five parts, then, after the
independent review, by a second mandate the same day: four reserves on the rebuild tool, six
arbitrages, and the order of the validation (F-039, F-040, F-041). A last mandate that day
validated the arbitrages, took the reserves as treated after review of the code, and set the
eight operations that close the lot (F-044).

| Part | What it is | State |
|---|---|---|
| A | Closure of lots 00 to 05; documents, decisions and protocols harmonised | written (this document, F-031, F-035). The independent review returned four reserves, R-12 to R-15, all of them on part C; the owner takes them as **treated after review of the code** (F-044) |
| B | Patch 0011: the module is loaded from the folder of the executable | integrated, built and measured: 1 682 tests, 1 673 passed, 5 failed, 4 skipped (F-032, F-033, F-034). **Not yet run with the game** |
| C | A complete build from a pristine private tree | **prepared, and the review's four reserves treated** (F-039): `tools/rebuild_milestone.py` confines what it starts to the work folder, refuses to run on an unprotected milestone without changing it, verifies a continued tree again, and ends with one of four verdicts. Run on synthetic data only: **the reserves' operational validation is still to be done**, and it is operations 3 to 5 below, on the owner's machine (F-036, F-044) |
| D | Functional validation: the module-load trial first, then seven trials | **prepared**: `docs/LOT-05B_VALIDATION.md`. Every step waits for the owner's availability (F-037, F-041) |
| E | LOT-06 prepared, not started | written: `docs/LOT-06_MACOS_PREPARATION.md` (F-038) |

### The eight operations that close the lot, in the owner's order (F-044)

**Operations 1 to 7 are on the owner's machine, and none starts before the owner confirms
availability.** The owner confirmed it on 2026-12-08; the state below is of 2026-12-09 (F-045 to F-052).

| | Operation | Where it is written | State |
|---|---|---|---|
| 1 | **Protect the ten-patch SDK**: a lasting garbage-collection root (arbitrage 8) | `docs/REPRODUCIBILITY.md` §4.4, step 0 | **done** (2026-12-08): the root is in place and listed |
| 2 | **Compare its content hash** with the three machines already measured (arbitrage 11) | `docs/REPRODUCIBILITY.md` §2 | **done** (2026-12-08): **identical** on the owner's machine — four machines agree |
| 3 | **Verify the confinement and the milestone's integrity**: a bubblewrap that confines there, then the tool's first step alone — it generates nothing and builds nothing | `docs/REPRODUCIBILITY.md` §4.4, steps 0 and 1 | **done** (2026-12-08): bubblewrap confines there; `check` ended `PARTIAL SUCCESS`, the milestone matches its manifest and is untouched |
| 4 | **Rebuild the ten-patch milestone**, in a new folder, and record its verdict whatever it is | `docs/REPRODUCIBILITY.md` §4.4, steps 2 to 4 | **done** (2026-12-08): **`DIVERGENCE`** (F-046). A first attempt had stopped on a defect of the tool, corrected (F-045). Generated and built without error; the same functions with the same code, **distributed differently among the files** of the second module; one binary of three identical. The milestone is untouched |
| 5 | **Build the eleven-patch candidate** | `docs/LOT-05B_VALIDATION.md` §1, P2 | **done** (2026-12-08, F-048): authorised by the owner with the criterion of F-047, and the criterion is met — the candidate's generated code is **identical**, file for file, to the pristine ten-patch rebuild's. The eleven-patch SDK was built there after the one re-run of arbitrage 13. **The candidate has not been run** |
| 6 | **Trial 0**: the module loads with no `LD_LIBRARY_PATH` and no workaround link | `docs/LOT-05B_VALIDATION.md` §2 | **done** (2026-12-09, F-050): **passed, by the owner's statement** — *"Oui tout fonctionne parfaitement"*. A first trial on 2026-12-08 (F-049) had established that the module loads with neither workaround, and was not passed as a whole: the keyboard, off in this configuration, did not answer, and no gamepad had been tried. The new trial, with the gamepad and the configuration unchanged (arbitrage 15): the module loads the same way, the menus respond, and nothing is left afterwards but the one file rule 6 now provides for |
| 7 | **The functional campaign**, trials 1 to 7, the owner playing | `docs/LOT-05B_VALIDATION.md` §3 to §9 | **STATE ON 2026-12-11, and it is what this cell asserts in the present tense; everything after it is a chronology and its sentences are true of their own date, not of today.** Trials **0, 0b, 1, the ten-patch control, 2 (sessions A, B, B-bis, C), 3 (two sessions) and 4 are run and judged**; **Trial 6's session 1 is run and judged** (F-073) and its sessions 2 and 3 are not, session 2 waiting on two distinct words of the owner's — the `mnk_mode` edit, then the launch. **Trial 5 keeps its unfavourable result** for revalidation after LOT-05C. **Trial 7 has its criteria approved, C1 to C9 with C4 settled as option (c)**, and its full protocol comes after Trial 6. **`BUG-001` to `BUG-007` are all open**, `BUG-006` precised by Trial 6's session 1 and kept open until the three sessions can be read together. **Operation 8 has not begun.** &nbsp; · &nbsp; **Chronology, in the order it happened:** **open since 2026-12-09**, the gate being passed. **Trial 1, a full match, was run the same day** (F-052): by the owner's answers it ran from the kick-off to the final whistle and back to the menu; **the owner finds the sound and the image defective**, and Trial 5, folded into it at the owner's choice, is not passed as it stands. Its reductions — the frame rate read from the game's log (arbitrage 16, F-051), the memory figures — are still to come. No other trial has been run. **Arbitrage 17 is closed** (2026-12-10): a control session on a copy of the pristine ten-patch rebuild comes first, and **no trial of the campaign ran before it** (F-053, `docs/LOT-05B_VALIDATION.md` §13). It was **run the same day on the owner's authorisation, and it answers**: all three defects are there on a build without patch 0011, so **none of the three is patch 0011's** and they are limits of the port as it stands (F-055, under the owner's reserves R-16 to R-18, F-054). **Trial 2 is what comes next**: the owner validated the session on 2026-12-10, kept the eleven-patch SDK and the candidate as they are, and ordered the campaign on at Trial 2 — save, close, reload — with particular attention to the `rmcsave:` error and to whether saves effectively persist. Its **session A was started and a machine freeze voided it** (F-057): nothing of it is usable, the saves it had moved aside are intact and stay there, and the previous boot's logs — pstore and its archive included — do not say why the machine froze (F-058). **Session A was then authorised and run** (F-059): the profile was asked for, a setting was changed, 2 save files were written, rule 6 was met and the initial saves were never touched — but §4's requirement that it quit through the game's own menu could not be met by a console title. **The owner amended §4 the same day** (F-060): all three sessions end by closing the window normally, and B and C divide the three verifications they named — the re-reading, the modification, the persistence. **`BUG-004` was not reproduced** — four of the five runs show no `rmcsave:` error — and the owner **keeps it open until Trial 2's complete verdict**. **Session B was authorised and run on 2026-12-11** (F-061): **the save of the day before was found again** — no profile setup asked for, the file read without being rewritten — which is patch `0008`'s symptom not happening. `BUG-004` fired in the same session, in Trial 1's exact ordering, **and the save was found anyway**. The modification half was not carried out, so the owner chose a **session B-bis**, authorised and run the same day (F-062): the difficulty and the match time were changed, held across matches, and **were never written to disk** — a setting changed in session is **not persisted** on this build, and the change is lost. The termination was a **deliberate close**, by the title's own log, which settles the earlier sessions too. **Session C was then authorised and run, and Trial 2 is complete** (F-063): the profile is kept, the difficulty and the match duration are lost — the owner saw it in the game, the listings show it on disk. The owner created **`BUG-005`** for it. So Trial 2's chain reads: creation yes, re-reading yes, modification not written, persistence lost. **The owner closed Trial 2 with its reserves on 2026-12-11 and ordered the campaign on** (F-064): Trials 3, 4, 6 and 7 are to be run, Trial 5 keeps its unfavourable result and is revalidated after LOT-05C, and **LOT-05B is not closed now**. `BUG-006` was created for the keyboard, provisional until Trial 6. **Trial 3 was authorised and run on 2026-12-11** (F-065): the competition mode works, a group match was played in full, and **the profile, the settings and the competition progression all survive a restart** — the game's own save function **writes**, which narrows `BUG-005` without closing it. **And session 2's log holds 41 976 940 unhandled guest access violations from start-up**, where every earlier session had zero: a candidate anomaly the owner is to name. **`BUG-007` was created for it and classed critical priority for LOT-05C** (F-066), its log archived losslessly and verified; **`BUG-005` is split** between an explicit save that works and an unprompted settings change that does not. **Trials 4, 6 and 7 remain**: Trial 4's watch on `BUG-007` was **approved with six amendments and validated against dummies — 31 checks, 0 failures** (F-067), the thresholds moved to meet the dummies rather than the machine saturated, and it is **in force** for a trial that is still **not run**. Each launch waits on a word of the owner's, and **a recurrence of `BUG-007` suspends the trial and puts its early treatment to them as an arbitrage**. Operation 8 comes after the remaining trials and their summary, and **will not present an open anomaly as resolved**. A second complete freeze would **suspend the campaign** and open its own investigation (`docs/LOT-05B_VALIDATION.md` §11). The three defects are registered as `BUG-001` to `BUG-003` in `docs/ANOMALIES.md` and belong to **LOT-05C**; `BUG-004`, the `rmcsave:` error, is qualified by Trial 2 itself. No audio or renderer investigation is opened. Trial 1's deferred readings are **done**, on the logs already kept: the frame rate by segment, the memory at the bounds, when the `rmcsave:` error appears, the audio lines, and what sets the log to debug level — which answers F-051's open question. **Trial 4 was run and judged on 2026-12-11** (F-069): three matches back to back in one process, 4 763 s, **COMPLETE SUCCESS on both of its questions** by the owner's answers — the matches followed one another and *"les graphismes étaient strictement identiques sans ralentissement"* — with **not one of the six thresholds warning**, **0 access violations**, and `VmRSS` gaining **11 MiB** between the two fulltimes against a 400 MiB warn. `BUG-007` did not recur and **stays open** on the owner's ruling. The session turned up one thing: **a settings file written although the owner invoked no save**, recorded in `BUG-005` and, by the owner's ruling of the same day, **not judged a malfunction until the original's expected behaviour is established** (F-071). **R-22 was then treated by controlled fault injection** — 33 checks, the 51 earlier ones re-run, **84 in all, 0 failures** — which found **two real defects of the instrument**: the grace loop read a `systemctl` failure as the process going away, and the automatic stop was a **no-op precisely when systemd was unavailable**. Both are corrected, the process's **identity** is now checked and not merely its PID, and **R-22 had no incidence on Trial 4**, examined rather than assumed (F-070). **Trial 6 is prepared and not started** (F-071): three sessions — the keyboard untouched, the keyboard with `mnk_mode` enabled, the gamepad — built on a read-only reading of the pinned SDK which shows that **`mnk_mode` is false by default and the candidate sets it nowhere**, while the host's own `F2` and `F4` bypass the emulation and so become the **discriminator** that lets session 1 confirm, precise or dismiss `BUG-006`. `trial6.sh` keeps Trial 4's corrected guard rails, verified by re-running R-22's cases against it, and is validated in **59 checks, 0 failures**; the instrument **never edits a control parameter**, and session 2 needs an authorisation of its own. **Trial 7's criteria are submitted, C1 to C8**, awaiting the owner — C4 being a real choice, since any pass mark on the frame figures would fail the session they judged perfect |
| 8 | **Submit LOT-05B to the owner's final validation**: the record of 1 to 7 on the pull request | F-044 | **submitted 2026-12-12 (F-085) and validated the same day (F-086)**: the owner validated Trial 7 with reserves **R-35** and **R-36**, validated **R-12 to R-15 operationally** while **keeping operation 4's `DIVERGENCE` and the milestone's limits of reproducibility**, created **`BUG-008`**, and wrote *"Je valide la fin de la campagne fonctionnelle de LOT-05B."* **What remains is the technical closure**: the publication — a fast-forward of the unpublished commits and the tag, once SSH access is persistent — and the owner's last word. **The pull request stays a draft and is not merged**; **`BUG-001` to `BUG-008` all stay open**; **LOT-05C and LOT-06 are not started** &nbsp; · &nbsp; **STATE AFTER THE PUBLICATION, 2026-12-12 (R-40, F-088, F-089)**: the unpublished history was rewritten to keep the owner's machine out of it — seven lines, verified to differ by nothing else — and **published as a fast-forward, without force**. **Verified by the owner's independent review**: the branch at `0849f2cffe30c7c277f6d5672485fcae49187dca`, **37 commits** ahead of the previous remote tip `b9b490f`; the tag `first-playable-match-linux-20261207` present, object `2bcc843ecb2911002e87113c67cbf5faa488ae95` on commit `1f5f9fe810fd8d832ef96204840311d2192e43c0`; **both CI runs of `0849f2c` succeeded**. The review's four last reserves — **R-37** to **R-40** — are treated and published as a further fast-forward (F-089). **What remains: the owner's final validation, then the merge, which is theirs and has not happened.** &nbsp; · &nbsp; **CLOSED on 2026-12-12 (F-090)**: the owner validated R-37 to R-40 definitively and *"la clôture technique et fonctionnelle de LOT-05B, avec toutes ses limites documentées"*, and authorised the merge. Pull request nº 2 was taken out of draft on the owner's side and **merged into `lot-00-feasibility` by a merge commit, `16aa6a9e1f3b0d55b9ee18cbb024dfc6ab20b501`**, pushed without force after the remote head and its two CI runs were verified once more. |

Operations 3 to 5 are also where the reserves R-12 to R-15 are validated in operation; F-044 says
which exercises which.

**The SDK's tests are not a validation of the game**, and this roadmap does not count them as one:
parts B and C are measured on the SDK and on synthetic data, and the game is validated by
operations 6 and 7, by the owner.

**Done when**: the reserves of the review, treated in the code, have been validated in operation;
the complete rebuild has been run and its verdict recorded **whatever it is**; the trials have been
run by the owner and their results recorded; the milestone is byte for byte what it was; and the
owner, to whom the whole is submitted (operation 8), has given the final validation. The merge is
the owner's and comes after that, not before (*"Ne pas fusionner prématurément"*). **Nothing about
the upstream projects is among these conditions**: arbitrage 10 is closed, and by the owner's
decision it is no prerequisite of this lot's closure (F-043, F-044). **Nor is the tag of
arbitrage 7**: it names a commit, and its absence changes nothing the lot measures.

**Against those conditions, on 2026-12-12** (R-40): the reserves R-12 to R-15 are validated in
operation (F-086) — the owner keeping operation 4's `DIVERGENCE` and stating that validating the
instrument is not complete reproducibility; the rebuild's verdict is recorded as it fell; the trials
are run and judged, with their reserves R-35 and R-36; operation 8 is submitted, validated in its
substance and **published**. ~~**Still open: the owner's final validation, and the merge after it.**~~
**Both are done** (F-090): the owner gave the final validation on 2026-12-12 and the pull request is
merged. What the lot leaves behind is the register — **eight anomalies, all open** — and the two
studies entered in LOT-05C below.

**What it must not do**: move the SDK from `bd833a2` or add a patch to it, modify the old port,
modify the milestone, start anything on the owner's machine without the owner, publish anything
private, post anything to the upstream developers, open a side project, or merge early.

## LOT-05C — The graphics, sound and save anomalies  *(the owner's insertion of 2026-12-10, broadened 2026-12-11; all eight anomalies in its scope since LOT-05B's closure, F-090; **LOT-05C-A submitted (F-092), its arbitrages validated (F-093), LOT-05C-B to LOT-05C-D built in the cloud and merged (F-108); the local sessions under way**)*

### State on 2026-12-24 — the order validated, two protocols written (F-109)

| | |
|---|---|
| **M3-D** | first in order. The further pass of R (R-W2) is done (reported): 989 s, 37 captures, 11 with the confetti, ten replays. **R-W2 is R's reference**, R-W a historical observation: the mandate's user data folder is corrected (R-139). Interpretation and SPIR-V check to come; **no conclusion before the owner's definitive report** |
| **M4** | second. Its build is confirmed as authorised, on the diagnostic A-candidate only; no automatic launch |
| **`BUG-005`, `BUG-006`** | protocols written: `docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md`. **Not run**; they come after M5 and M6 |
| **Trial 5's revalidation** (sound and commentary, `BUG-001`) | protocol written (F-110): `docs/LOT-05C_PROTOCOL_TRIAL-5_SOUND.md`. **Not run.** **Proposed**: its reference taken in M4's sessions; the revalidation itself waits for a sound correction, **not authorised** |

### State on 2026-12-23 — the object comparison of the M5 build (F-107)

| | |
|---|---|
| **M5, on the owner's machine** | **built** (reported): generated trees `IDENTICAL`, no undefined symbol. The object comparison first answered `DIFFERENT` for a cause that was in the mandate and the tool, both corrected in the cloud, the owner refusing a waiver. **It now answers `IDENTICAL` on 359 objects**, headers, static libraries, compiler and commands the same (reported on 2026-12-23, not verified in the cloud) |
| **M3-D, on the owner's machine** | no longer blocked by it. A+0107 built, its folder prepared, session R-W run on the A-candidate (reported): depth storage defect, blur and haze reproduced, conversion confirmed off in nine captures. Nothing compared yet |
| **next, on the owner's machine** | M3-D: a further pass of R for the confetti and the missing scenes, then the other runs. The M5 block run again confirmed R-134 and R-135; **M5's local reserve is lifted** (reported) |

### State on 2026-12-21, evening — LOT-05C-D's arbitrages (F-101)

| | |
|---|---|
| **decided** | D-1 M3-D authorised (R, S, P, PS), without regeneration; D-2 A+0107 separate, A reproducible until macOS and Windows; D-3 the setting off in the candidates, imposed explicitly in every M3-D session (the local launcher now defaults to on); D-4 no extension of F-096. M3-B-G abandoned; M2-F postponed; 0104 kept in A |
| **prepared for the owner's machine, not run at that date** | **M3-D**, executable: `docs/LOT-05C-D_M3-D_LOCAL_MANDATE.md`. It builds nothing: A+0107's folder is A's with the GPU plugin replaced |
| **D-5, decided (F-104)** | M3-D needs a port already built against A: reused if one conforms; otherwise built as M5 (an M4 build does not serve M3-D) under F-096, which the owner confirmed still applies (A only, F-096's initial conditions), in a new isolated folder, generated trees and object code compared, stop on any unexpected difference. Nothing waits on the owner for LOT-05C-D but the local runs. |
| **pull requests nº 3 to nº 9** | closure file submitted: `docs/LOT-05C_CLOSURE_PR3-7.md` (F-106). **Merged on 2026-12-23** (F-108) |
| **the anomalies** | **all open**; `BUG-003` followed as `BUG-003a` (haze) and `BUG-003b` (blur, depth of field) |

### State on 2026-12-21, later — LOT-05C-D (F-100)

| | |
|---|---|
| **LOT-05C-D, done in the cloud** | patch **0107** (the float24 oDepth halving of upstream `aee7113c`, that hunk only) and the variant **A+0107** (`rexglue-sdk-candidate-a-depth`) beside the unchanged A-candidate; A rebuilt (1 698 / 1 689 / 5 / 4), A+0107 built on the committed tree (`r9jhp92k…`, 1 703 / 1 694 / 5 / 4), the installed trees identical but for the GPU module; a CI job: `docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md`. Its own pull request, nº 6, merged (F-108) |
| **prepared for the owner's machine, not run** | **M3-D**: A, A with the setting, A+0107, A+0107 with the setting, on M3-B-R's scenes — no regeneration needed |
| **waiting on the owner at that date** | D-1 to D-4 (that dossier §13; decided since, F-101), and everything listed for LOT-05C-C below |
| **the anomalies** | **`BUG-001` to `BUG-008` all open** |

### State on 2026-12-21 — LOT-05C-C (F-098, F-099); the 2026-12-13 state below is kept as it was

| | |
|---|---|
| **M1, M7, M2-R, M2-G, M3-A, M3-B-R** | **run by the owner on 2026-12-14** and **reported** on 2026-12-21 — recorded, not verified in the cloud: `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` |
| **LOT-05C-C, done in the cloud** | the **C-candidate** SDK (v0.15.0) built and tested in the Nix sandbox (4 904 / 4 890 / 0 / 14), a CI job added; the seventeen patches matched against it; A, B and C compared: `docs/LOT-05C-C_SDK_V0150_STUDY.md`. Its own pull request, nº 5, merged (F-108) |
| **the owner's decisions (F-102)** | v0.15.0 the reference for migration, B kept for comparison; A kept for M4/M5; the depth lead via the setting then 0107 (LOT-05C-D); 0201 kept, off; C-5 deferred, with the results of AUDIO-01 (`BUG-001`'s audio diagnostic, the owner's former "M8"; prepared locally, not run). `BUG-003` subdivided into `BUG-003a` (haze) and `BUG-003b` (blur, depth of field). M3-B-G abandoned; M2-F postponed. A reliability study of F-042 in a separate lot |
| **the reliability study of F-042 (F-103)** | done in its own lot, `docs/F-042_TEST_RELIABILITY_STUDY.md`: a study, nothing changed. **Decided by the owner on 2026-12-22 (F-105)**: option T for the A-candidate line at its next voluntary change; one local re-run with `--cores 1`; F-042 extended to `VFS overwrite`, with the overlap shown |
| **not done, by the mandate** | no migration of the reference SDK, no regeneration, no launch, no merge |
| **the anomalies** | **`BUG-001` to `BUG-008` all open**, `BUG-003` with its two subdivisions `BUG-003a` (haze) and `BUG-003b` (blur, depth of field), both open (F-102) |

### State on 2026-12-13 — read this first; the entry below it is the record as it was written

| | |
|---|---|
| **LOT-05C-A** | the comparative study, `docs/LOT-05C-A_SDK_STUDY.md`, pull request nº 3 (F-092), merged (F-108) |
| **the owner's arbitrages** | all ten validated (F-093): diagnostics and two back-ports on the pin, the first fault logged once with the loop kept, `48846eeb` back-ported, an independent v0.14.0 candidate, the settings and capture trials allowed, the generator's corrections deferred, the macOS SDK chosen after the comparison |
| **LOT-05C-B, done in the cloud** | the **A-candidate** SDK (`patches/rexglue-sdk-candidate-a/`, two variants), built and tested in the cloud; the **B-candidate** SDK (v0.14.0), built and tested in the Nix sandbox (4 522 tests, 4 509 passed, 0 failed, 13 skipped) after two corrections; CI jobs added for all three; the three existing SDK builds unmoved; an independent review, favourable with reserves, all treated (`docs/LOT-05C-B_IMPLEMENTATION.md`) |
| **LOT-05C-B, prepared for the owner's machine, not run** | M1 the generated-code reads (arbitrage 1); M2 the two graphics settings, **before** any correction; M3 captures; M4–M5 the A-candidate's two builds and sessions; M6 the `/dev/shm` validation; M7 a static read of `sub_82050908` |
| **after the review (F-097)** | M1, M7, M2, M3 authorised in that order, **for the owner's machine**; the experimental EDRAM patch 0201 and its own build, outside the A-candidate, off by default; 0104's D3D12 validation **deferred to the Windows validation after LOT-06**; reserves R-41 to R-46 treated (`docs/LOT-05C-B_IMPLEMENTATION.md` §13) |
| **waiting on the owner** | the results of M1, M7, M2, M3; the go-ahead for each local mandate's launches. **Regeneration is authorised for the A-candidate only** (F-096), on the condition that the generated code is identical; the B-candidate's port waits. The grouped questions of `docs/LOT-05C-B_IMPLEMENTATION.md` §10 are answered (F-097) |
| **the anomalies** | **`BUG-001` to `BUG-008` all open** |
| **superseded** | the sentence *"move the SDK from `bd833a2` or add a patch to it"* under *What it must not do* below: the owner's arbitrages 2, 3, 5 and 10 allow new SDK builds **beside** the pin for this lot. The pin, the eleven patches, the milestone and the current candidate are still not modified |


**Depends on**: LOT-05B being closed. **Decided by the owner on 2026-12-10**: *"Je souhaite
intercaler un LOT-05C consacré à la correction des anomalies graphiques et sonores, après LOT-05B et
avant LOT-06 macOS."* It therefore **comes before LOT-06**, and amends the order F-044 set, where
LOT-06 followed LOT-05B directly. It is the owner's own lot, not a side project: the clause that
rules those out stands unchanged for anything else.

**What it is for.** **Broadened by the owner on 2026-12-11** (F-063): *"Élargir LOT-05C à la
correction des anomalies graphiques, sonores et de sauvegarde."* So:

| | |
|---|---|
| `BUG-001` | the audio crackle in the 3D scenes |
| `BUG-002` | the particles drawn in the wrong order |
| `BUG-003` | the grey haze and the abnormal blur |
| `BUG-005` | **a settings change made without the game's own save function is not persisted** — the explicit save itself is validated and is not a defect (F-066) |
| **`BUG-007`** | **repetitive guest access violations at `0x00000004` on thread `0xF800002C`** — 42 million in 441 s, from start-up. **The owner classed it critical priority: it comes first in this lot** (F-066) |

The first three are the owner's own observations, seen on the eleven-patch candidate and **again on a
build without patch 0011** (F-055), so the patch **did not introduce them** — its *influence* on
them was never measured, and nothing is established about it for the other anomalies (R-38,
`docs/ANOMALIES.md`). `BUG-004`, the `rmcsave:` error,
was **qualified inside LOT-05B**: Trial 2 is complete and no consequence of it has been observed, so
it reaches this lot only if the owner closes it otherwise. **`BUG-004` and `BUG-005` stay distinct and
no causal link between them is established.**

**What it must begin with, on the owner's instruction**: *"Prévoir dans ce futur lot une étude
comparative des autres portages du même jeu et des corrections apportées aux versions ultérieures de
ReXGlue, afin de ne pas refaire des investigations déjà réalisées ailleurs."* So the first work of
the lot is reading, not debugging:

| | What is read |
|---|---|
| the other ports of this same game | the three already studied in `docs/THIRD_PORT_STUDY.md` and `docs/LOT-01_EXECUTABLE_COMPARISON.md`, and the copies kept beside this repository. Whether any of them shows these three defects, and what each did about them |
| the later ReXGlue versions | the pin is `bd833a2`, tree-identical to `v0.10.1`; upstream is at `v0.13.1` (`docs/UPSTREAM_REPORTS.md`). What changed in the Vulkan backend and in the audio path between them, and which of those changes bears on these three defects |
| this project's own Vulkan work | patches `0009` and `0010` already carried here (F-015, F-018, F-021), and what they did and did not cover |
| **how saves behave elsewhere** | **added by the owner on 2026-12-11**: *"Prévoir dans ce futur lot une comparaison du comportement des sauvegardes avec celui du jeu original et des autres portages, lorsque des références exploitables sont disponibles."* What the original title does with a settings change — on the console, where a dashboard shutdown exists — and what the other ports of it do, **when a usable reference is at hand**: the condition is the owner's and it is not assumed to be met |

**What it must not do**, carried over unchanged: move the SDK from `bd833a2`, modify the milestone or
the old port, communicate anything to the upstream developers (arbitrage 10 is closed, F-043), or
merge early. A correction in this lot is a patch of this repository, decided one at a time, with the
owner.

### The SDK strategy study — entered on the owner's instruction of 2026-12-12, NOT STARTED

*"Inscrire une étude comparative entre : le maintien du SDK épinglé avec rétroportages sélectifs ;
la migration vers une version plus récente de ReXGlue ; la validation comparative sur deux
candidats indépendants. Cette étude devra tenir compte des sept anomalies recensées, des
corrections amont et des exigences du futur portage macOS. Ne pas commencer cette étude
maintenant."*

| The three branches to compare | What the study has to weigh, and what is already known |
|---|---|
| **1. keep the pin at `bd833a2`, with selective back-ports** | the known cost: **three upstream defects are now demonstrably present in our tree** (F-081, `docs/BUG-007_DIAGNOSIS.md` §3ter) — `d48a36c`'s stale suspend token, `8585745`'s missing critical-section architecture, `5899c92`'s constant task handle — and each back-port is a patch to carry, review and revalidate against `BUG-001`…`BUG-007`. The known benefit: **the milestone, the eleven patches and every measurement of LOT-05B stay comparable**, which is the whole basis of this campaign's evidence |
| **2. migrate to a later ReXGlue** | the pin is tree-identical to `v0.10.1`; upstream is at `v0.13.1` (`docs/UPSTREAM_REPORTS.md`). The study has to establish **which of our eleven patches upstream has since absorbed**, which would conflict, and **what a migration invalidates**: every figure of LOT-05B was measured on `bd833a2`, so a migration **restarts the comparison**, it does not inherit it |
| **3. comparative validation on two independent candidates** | the campaign already has the instrument for it — the ten-patch control of 2026-12-10 was exactly that experiment — and the study has to say **what a second candidate costs** in build time, disk and owner's time, and **what it buys**: for a state- or scheduling-dependent defect like `BUG-007`, two candidates double the sessions per unit of evidence without making a rare event less rare |

**The three inputs the owner named, and what each contributes**:

| | |
|---|---|
| **the anomalies — EIGHT since 2026-12-12** (the owner's text said seven when it was written; they added `BUG-008` to this study the same day, F-086) | **`BUG-008`**, `BaseHeap::Release failed because address is not a region start`, is a **memory-management anomaly to investigate, criticality not established, no link with `BUG-007` presumed** — and it is an SDK-side line, so **which branch still emits it is exactly a question for this comparison**. `BUG-001` to `BUG-003` (graphics and sound) are **the lot's own subject**; `BUG-004` (the `rmcsave:` probe) and `BUG-005` (settings not persisted, and an unprompted write) are **save behaviour**; `BUG-006` is **a default-configuration matter already decided** by Trial 6's session 2; and `BUG-007` is **open, critical, and the only one with upstream candidates attached**. A strategy that fixes `BUG-007` and loses `BUG-001`…`BUG-003` is not a gain, so the study is a **whole-register** comparison, not a `BUG-007` one |
| **the upstream corrections** | the three read on 2026-12-12 are a **sample, not an inventory**: between `v0.10.1` and `v0.13.1` there is far more, and the study's first task is to read what exists rather than to decide between the branches from these three |
| **the macOS port's requirements** | LOT-06 needs the SDK's **Metal/MoltenVK and `threading_posix` paths**, and `bd833a2`'s macOS code is already visible in what was read (`#if defined(__APPLE__)` in the suspend paths, `threading_win.cpp` beside it). If a later ReXGlue carries macOS work we would otherwise write ourselves, **that weighs for branch 2** — and it is a reason to settle this study **before** LOT-06, not after |

**Not started, by the owner's own words.** This entry is the record that it is owed; no reading, no
build and no comparison has begun. **The owner validated its inscription on 2026-12-12** and
repeated: *"Ne pas commencer cette étude maintenant."*

### Keyboard/gamepad coexistence — entered on the owner's instruction of 2026-12-12, PROTOCOL WRITTEN, NO SESSION RUN

> **2026-12-24 (F-109)**: the protocol for both points below is written, `docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md` §3.
> No session has been run. The text below is that of 2026-12-12.

*"Prévoir dans LOT-05C la vérification de la coexistence clavier/manette."* `BUG-006` is requalified
as a **default-configuration defect within the scope actually tested** and stays **open until its
definitive correction is validated**. Two things are owed to it in this lot, and neither is begun:

| | |
|---|---|
| **the coexistence check** | the keyboard's device is **synthetic, lands on player one where a pad lands too, and the two states are merged** (F-071). LOT-05B never observed the two together — its keyboard sessions **refused to start with a pad connected**, precisely so that the keyboard's own behaviour stayed observable. What happens with both is unknown |
| **the exhaustive command validation** | 25 declared keybinds, and **an unbound key logs nothing**: it needs a per-key protocol with the owner at the keyboard, not a log |
| **the definitive correction** | not designed. Shipping `mnk_mode = true` is the obvious candidate and is **not proposed here**: whether it is right depends on the coexistence check above |

**State on 2026-12-10**: **nothing is started.** No implementation, and no deep investigation —
*"Aucune implémentation ni investigation approfondie de LOT-05C pour le moment. Terminer LOT-05B en
priorité."* What exists is this entry and the register the anomalies are in.

## LOT-06 — macOS Apple Silicon  *(prepared, not started; it follows LOT-05C)*

**Depends on**: LOT-05B and now LOT-05C, and the owner's go-ahead. It was *"la priorité absolue"*
after LOT-05B in the owner's words of 2026-12-07 (F-044): *"Après la clôture de LOT-05B, la priorité
absolue devient LOT-06 : le portage natif sous macOS Apple Silicon."* **The owner inserted LOT-05C
before it on 2026-12-10**, and that is the order now. Nothing peripheral is opened between the Linux
stabilisation and these two lots.

Build the pinned SDK's Vulkan backend under MoltenVK and read what it refuses. Still the largest
unknown of the plan (`FEASIBILITY.md` §7 R2). `docs/LOT-06_MACOS_PREPARATION.md` orders the
measurements and the stop criteria; no implementation exists. The SDK stays at `bd833a2` for it.

## LOT-07 — Launcher and distribution

**Depends on**: LOT-05, LOT-06 for the macOS half, **and a Windows build of this fork validated in
CI** (arbitrage 9, decided 2026-12-07). Until that job exists and passes, "the Windows build is kept
working" is a reading of the changes, not a build: patches 0009 to 0011 reach Windows through
`tools/setup_sdk.ps1` and none has been compiled there. The job is **not started**, and its place
is set (F-044): **after LOT-06, before this lot**. It is a precondition of this lot, not a part of
LOT-05B or of LOT-06.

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

### Decided by the owner (F-040, F-043, F-044 on 2026-12-07; F-047, F-049 on 2026-12-08; F-051 on 2026-12-09), and where each stands

| | Question | Decision | State |
|---|---|---|---|
| 7 | Tag the commit the milestone was built from (`1f5f9fe`) in git? | **yes: create and publish the tag** | the annotated tag `first-playable-match-linux-20261207` was created on `1f5f9fe`, and **its publication was refused** to the session that made it, **three times** — the second on the owner's renewed order (F-044), the third on 2026-12-10 when the owner authorised it from their own machine (F-053). The first two refusals were of the tag reference alone, the session being allowed to push its branch; the third was **the remote itself**, unreachable because the host alias it names is defined nowhere in that session, so the branch cannot be pushed either and pull request nº 2 cannot be updated from there. The tag now exists in the owner's clone, on the right commit, published nowhere. The commands are in F-040 for the owner, and **when the remote is reachable again its ancestry is checked before anything is published, with no force-push** (the owner, 2026-12-10, F-054): the published tip must be an ancestor of the local one, or nothing is pushed and the divergence is reported. Until the push succeeds the commit is reachable from two published branches, and from no tag &nbsp; · &nbsp; **PUBLISHED on 2026-12-12** (F-088): the remote being reachable again, its ancestry was checked against the live remote first, and the tag was pushed **without force** — tag object `2bcc843ecb2911002e87113c67cbf5faa488ae95`, on commit `1f5f9fe810fd8d832ef96204840311d2192e43c0`, **confirmed present by the owner's independent review** (F-089). Everything before this sentence in this cell is the history of the refusals, true of its own dates |
| 8 | Keep a garbage-collection root for the ten-patch SDK on the owner's machine? | **yes** | the command is `docs/REPRODUCIBILITY.md` §4.4 step 0; **run on the owner's machine on 2026-12-08** (F-045): the root is in place, and the rebuild tool reports the SDK as held by one lasting root |
| 9 | Check the Windows build of this fork? | **yes, as a CI job, before LOT-07 but after LOT-06** (F-044) | recorded as a precondition of LOT-07. **Not started**, and not to be opened before LOT-06 |
| 10 | Send the relevant defects to the upstream developers? | first **yes, after verification**; then **amended by the owner the same day: no contact with either upstream, the report kept as internal documentation with no external publication** (F-043), and confirmed: **only the internal documentation is kept** (F-044) | **closed.** The verification was made and is kept in `docs/UPSTREAM_REPORTS.md`; nothing was sent and nothing is to be; the one letter that was still in the repository, the older draft of F-011, is removed. **Not a condition of LOT-05B's closure** |
| 11 | Compare the ten-patch SDK's content hash between machines? | **yes** | **measured on four machines, the owner's among them** (F-045): the CI job `sdk-ten` built it on two hosted runners, the cloud container had recorded it, and the copy on the owner's machine — the one the milestone was built against — was read on 2026-12-08. One content hash |
| 12 | Make CI fail, and not only report, when an SDK it builds has the recorded store path and other bytes? | **not yet: the check stays informative for now** | unchanged, and now said in the workflow itself. To be asked again once the observation is longer |
| 13 | The pinned SDK's own test suite has a race that failed one CI build in thirty-one (F-042). Leave it, retry it in CI, or patch it in the eleven-patch SDK? | **keep the eleven-patch SDK as it is: no patch 0012, no change to the expected failures, no automatic retry; one re-run by hand is allowed when the defect reappears in isolation** (F-044) | **closed.** Nothing was changed. What counts as an isolated reappearance, and what happens when the re-run fails too, is written in F-044; each occurrence is listed at the end of F-042. **2026-12-21**: a separate reliability study is decided, the rule kept meanwhile (F-102). **2026-12-22**: amended by F-105 — what counts as F-042, the local re-run with `--cores 1`, and option T for the A-candidate line at its next voluntary change; the ten- and eleven-patch SDKs unchanged |
| 14 | Operation 4 ended `DIVERGENCE` (F-046): no pristine tree can give the milestone's recorded fingerprints. Does operation 5 go ahead, and against what is the candidate's generated code judged? | **it goes ahead, with the criterion restated**: *"J'autorise l'opération 5 avec le nouveau critère proposé."* The candidate's generated code is compared with that of the pristine ten-patch rebuild of 2026-12-08, by a comparison tool added to this repository (F-047) | **closed** (2026-12-08). `tools/compare_generated_trees.py` is added and tested; the rebuild is kept as the control |
| 15 | After Trial 0 (F-049): **(a)** how is the gate tried again — with the gamepad and the configuration unchanged, or with the keyboard turned on? **(b)** the pinned SDK cannot end without leaving one file in `/dev/shm`, so rule 6 fails at every trial as it was written | *"J'autorise le nouvel essai 0 à la manette et la suppression proposée."* — **(a)** a new Trial 0 with the gamepad, the configuration unchanged; **(b)** that one file is recorded, then removed after each trial once nothing holds it, anything else left remaining a failure | **closed** (2026-12-08). No SDK patch (arbitrage 13); the keyboard stays the subject of Trial 6 |
| 16 | The frame-rate instrument of the campaign writes nothing on a Release build against the pinned SDK (F-051), and no log counts draws under Vulkan. Does Trial 1 go ahead, and where does a frame rate come from? | *"J'autorise la voie 1."* — **Trial 1 goes ahead as defined**; the frame rate of its phases is read afterwards from the presentation lines of the game's log, by a reading tool added to this repository and tested first; no draw count | **closed** (2026-12-09). `tools/summarise_present_log.py` is added and tested on synthetic logs; it is run on the log of the new Trial 0 before it is trusted on a match. No other build of the SDK or of the candidate |

### Open, for the owner

| | Question | State |
|---|---|---|
| 17 | Trial 1 found the sound and the image defective on the candidate (F-052), and it is not known whether any other build shows the same defects. What is done about them, and does the campaign go on meanwhile? | **closed** (2026-12-10): *"Contrôle sur la reconstruction à dix correctifs"*. A copy of the pristine ten-patch rebuild of operation 4 is run with the owner, started with route A since that SDK loads the module no other way. It differs from the candidate **by patch 0011 alone**, so it attributes the defects or clears 0011 of them (F-053, `docs/LOT-05B_VALIDATION.md` §13). No trial of the campaign runs before it, and nothing is investigated and nothing changed |
