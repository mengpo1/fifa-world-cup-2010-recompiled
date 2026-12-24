# LOT-05C — closure file for pull requests nº 3 to nº 9

*First published for nº 3 to nº 7; nº 8 and nº 9 (this file) added on the owner's instruction of
2026-12-23. The file keeps its name, which other documents cite.*

> **Merged on 2026-12-23, on the owner's explicit authorisation: the seven merge commits, the CI and what
> stays open are in `docs/DECISIONS.md`, F-108.** The text below is the file the owner decided on, kept as it
> was, but for §6 row 2.

**2026-12-22, last updated 2026-12-23 (definitive closure prepared). A file for the owner's decision. Nothing is merged, and nothing here authorises a merge.**

The owner's mandate (F-106): check that the mandates M3-D, M4 and M5 agree with F-104 and that the
name AUDIO-01 is used consistently, then prepare *"un dossier de clôture consolidé des PR 3 à 7"*:
dependencies and merge order, CI, residual reserves, open decisions, local work left. *"Aucune fusion
autorisée à ce stade. Aucune modification des SDK actuels. Aucune régénération."*

Everything was done in the cloud, from the repository and GitHub. What comes from the owner's machine
is marked **REPORTED**.

## 1. Where things stand

| | |
|---|---|
| **the five pull requests** | one straight chain, continued by nº 8 and nº 9: all drafts, no conflict, every head green in CI (§3) |
| **ready to merge, technically** | yes, in the order **3, 4, 5, 6, 7, 8, 9** (§2). **Not authorised at this stage** (the owner, 2026-12-22 and 2026-12-23) |
| **what a merge does not settle** | no anomaly is closed: `BUG-001` to `BUG-008` and F-042 stay open |
| **M5 and M3-D** | the official comparison of the M5 build says **`IDENTICAL`** (REPORTED, §6), the condition the owner had set on M3-D. The owner has **lifted M5's local reserve**. M3-D has begun; first results of one run (§6). None of the pull requests depends on it |
| **a tool under correction** | `tools/compare_object_code.py` and the command M4 step 5 gives for it come with nº 4. The owner has ordered one or the other corrected (2026-12-22), in a pull request of its own, nº 8 (F-107). Merging nº 4 now puts them in the reference branch as they are (§7, decision 2) |

## 2. Dependencies and merge order

Each branch contains the one before it. No commit of the target branch is missing from the chain.

| Order | Pull request | Head | Its base now | Own commits | What it brings |
|---|---|---|---|---|---|
| 1 | nº 3, LOT-05C-A | `ccaf5aa` | `lot-00-feasibility` (`baa9949`) | 3 | the study of the SDKs and of the other ports |
| 2 | nº 4, LOT-05C-B | `8fbd2f1` | nº 3's branch | 5 | the A- and B-candidates, experimental 0201, the local mandates, the comparison tools |
| 3 | nº 5, LOT-05C-C | `62c48e5` | nº 4's branch | 9 | the local results of 2026-12-14, the C-candidate (v0.15.0), F-102 |
| 4 | nº 6, LOT-05C-D | `692192a` | nº 5's branch | 10 | patch 0107, the A+0107 variant, the M3-D mandate, F-104 |
| 5 | nº 7, F-042 | `1d81dfa` | nº 6's branch | 6 | the reliability study and the owner's decisions E-1 to E-3 (F-105); documentation, study scripts, and the comments of `linux.yml` |
| 6 | nº 8, the comparator | `9291a4f` | nº 7's branch | 6 | `compare_object_code.py` corrected, its tests, the mandates M3-D, M4 and M5 (F-107) |
| 7 | nº 9, this file | its last commit | nº 8's branch | — | this file, F-106, the sixth F-042 occurrence |

**Simulated** in a scratch tree: seven merge commits in this order onto `baa9949`. No conflict; after
each one the tree is exactly that pull request's head, and `check_no_game_data.py` passes.

### The procedure, for the day the owner authorises it

For each pull request, in order:

1. check that its head is still the SHA above, and its CI green (changing a base does not run CI again);
2. for nº 4 to nº 9, **change its base to `lot-00-feasibility`** once the previous one is merged.
   Otherwise it would merge into the previous lot's branch and the reference branch would not move;
3. take it out of draft (GitHub refuses to merge a draft);
4. merge with **a merge commit**, as for nº 2 (F-090). Not a squash or a rebase: the records cite these
   commits by SHA, and the next pull request would no longer descend from its base;
5. check that the tree of `lot-00-feasibility` equals the merged head's;
6. **wait for the two runs the merge starts, and go on only when both are green.** On F-042, F-105's
   rule; on anything else, stop and report.

Steps 2 to 4 need GitHub's API. The assistant can do them once the owner's authorisation is given;
otherwise the owner does them on the site.

**The sheet for that day.** The starting point is `baa9949` on `lot-00-feasibility`. After each merge the
tree of that branch must be the one given:

| Pull request | Head expected, in full | Tree after the merge |
|---|---|---|
| nº 3 | `ccaf5aa670e187742799eb8956465d965a95f350` | `db3a3d191ebb` |
| nº 4 | `8fbd2f111b4f2db06c7b97862b7a77e295826925` | `a9dce0f62204` |
| nº 5 | `62c48e521612481ed3b0e7ab25bee574e8f965e2` | `05220b47d827` |
| nº 6 | `692192a72f8036348f26cc05f576bec8172ce342` | `366607baaeba` |
| nº 7 | `1d81dfa83ea6c9682262777181670e9720b0e510` | `b1f91609061e` |
| nº 8 | `9291a4f5d091a6cd95adc4747cb20e5419cc77ab` | `beb15a2f69a3` |
| nº 9 | the head named in its description | that head's tree |

After the last one: the tag `first-playable-match-linux-20261207` still on `1f5f9fe`, `main` still at
`498d18a`, no backup reference on the remote, nº 3 to nº 9 shown as merged by GitHub, nº 1 not edited. The
merges and their SHAs are then recorded in `docs/DECISIONS.md`, as F-090 did.

The lots' branches are kept, as `lot-05b-linux-stabilisation` was. No force-push at any point.

**Two effects to know before authorising:**

* **Pull request nº 1 moves by itself.** Its head *is* `lot-00-feasibility`, so it will show what is
  merged, and its CI will run. This happened with nº 2 (F-090). Nobody edits it.
* **A red run is likely along the way.** Each merge starts two runs (the push, and nº 1). Merging one
  by one means 52 test runs of the pinned suite for nº 3 to nº 7, 80 with nº 8 and nº 9. At the 1.8 % measured by the F-042 study, taken as
  independent, that is about a **61 %** chance of meeting F-042 at least once (23 to 91 % over the
  study's interval), or **77 %** with nº 8 and nº 9 (33 to 97 %). F-105's rule then applies: read the log, one re-run by hand.

**An alternative**: point nº 4 to nº 9 at `lot-00-feasibility`, then merge nº 9 alone, which contains
all the others. That is 14 test runs and about 22 % (7 to 47 %), but one merge commit for seven pull
requests.
**Recommended: one by one.** Each lot keeps its own merge and can be reverted by itself, from the last
one back.

## 3. CI

Read from GitHub on 2026-12-22. Each head has two runs, the push and the pull request.

| Pull request | Head | Runs | Jobs per run | Result |
|---|---|---|---|---|
| nº 3 | `ccaf5aa` | 77, 78 | 2 | all green, first attempt |
| nº 4 | `8fbd2f1` | 85, 86 | 6 | all green, first attempt |
| nº 5 | `62c48e5` | 113, 114 | 7 | all green, first attempt |
| nº 6 | `692192a` | 115, 116 | 8 | all green, first attempt |
| nº 7 | `1d81dfa` | 128, 129 | 8 | all green, first attempt |
| nº 8 | `9291a4f` | 138, 139 | 8 | all green, first attempt |
| nº 9 | `232e5b6` | 136, 137 | 8 | all green, first attempt; the present update has its own runs, reported on the pull request |
| target | `baa9949` | 71, 72 | 2 | green; nº 71 at its second attempt (F-042, F-091) |

On the way, one F-042 in these five pull requests: run nº 88 of nº 5, on an earlier commit (`a55400b`),
one re-run, passed. A sixth occurrence came on
nº 9 while this file was being prepared: run nº 127 on `41640a8`, in `candidate-a`, identified by F-105's
rule, one re-run, passed. It is in the table of F-042. **The owner took note of it on 2026-12-23**: F-105 is
kept, recurrences stay watched, and the present SDK builds are not changed. No review comment is open on any of the five.

**What CI does not show**: it builds the SDKs and runs their tests. It never builds the port, starts
the game or uses a GPU.

## 4. Consistency of the mandates

### M3-D, M4 and M5 against F-104

For a **new** build the substance agrees: the A-candidate only, a new isolated folder, both comparisons
`IDENTICAL`, a stop on any difference, no regeneration in M3-D, nothing extended to A+0107, B or C. For
the **reuse** of a build it does not (row 1).

| | Discrepancy found | Where it is corrected |
|---|---|---|
| 1 | **M3-D's step 1.2 would accept the present M5 build despite its `DIFFERENT`.** To reuse a port it requires the run path and the plugin's hash; the verdicts of the two comparisons are only to be "recorded". Step 1.2b and F-104 require both `IDENTICAL` | pull request nº 8 |
| 2 | F-104's own table and M3-D's step 1.2b say **only an M5 build** serves M3-D; M3-D's header, §1 and step 1.2, the LOT-05C-D dossier, the roadmap and F-104's summary row still said "M5 or M4" | dossier, roadmap and row: here. M3-D: pull request nº 8 (below) |
| 3 | **M4 and M5 never state the value of `depth_float24_convert_in_pixel_shader`.** The local launcher now turns it on by default (F-101, D-3). M5 is compared with M2-R, whose record mentions no such setting: left to the launcher, two things would differ | pull request nº 8 |
| 4 | M6 asks for a look at `/dev/shm` before the first session of the M5 build. M3-D may now be that first session, and does not mention it | the same |
| 5 | building the SDK locally can meet F-042; neither mandate says what to do then (F-105: one re-run with `--cores 1`) | the same |
| 6 | M5 still speaks of an open authorisation question, and the mandates' header says none has been run | the same |
| 7 | LOT-06 has its own steps named M4 and M5 | the same: "LOT-05C's M4 and M5" where it could be misread |
| 8 | M5 judges back-port 0104 against M2's session G, whose setting was not shown to take effect (F-098), and predates `BUG-003a` and `BUG-003b` (F-102) | the same |

The two mandate files are left alone here: the owner's later mandate on `compare_object_code.py` asks
its own pull request to update M3-D, M4 and M5. The list above was sent to it.
That pull request is **nº 8** (draft, F-107, stacked on nº 7). At its commit `f56f864` the eight rows are
corrected in both mandate files; read here, line by line. Its head has moved since (§8). They take effect when nº 8 is merged.

**Until those corrections are made, F-101, F-104 and the owner's block on M3-D prevail over the
mandates' wording.**

### AUDIO-01

**Consistent.** Every mention of the owner's former "M8" in F-102, the LOT-05C-C study, the anomaly
register and the roadmap names it AUDIO-01, or is a quotation explained beside it. LOT-06 keeps its own
M8, "First match". The state is the same everywhere: prepared locally, session **not yet run**
(REPORTED, 2026-12-21). The name of the private document is not in the repository.

## 5. Residual reserves

Every numbered reserve of these lots (R-41 to R-104) is recorded as treated in the cloud, **except
R-42's stderr check, which is the owner's**. R-65 to R-69 are not used. The verdict of every review was
*favourable with reserves*, but **no final head was reviewed**:

| Pull request | Last state reviewed | What came after |
|---|---|---|
| nº 3 | the dossier as submitted (`0597176`) | the corrections of its eighteen findings |
| nº 4 | the second round, before publication | the treatment of its findings, `8fbd2f1` |
| nº 5 | `00cb090` | the treatment of R-81 to R-93; the AUDIO-01 clarification |
| nº 6 | `93bac51` | the treatment of R-70 to R-80; F-104 and the "M5 only" rule |
| nº 7 | its first commit, `0b2c77f` | the treatment of R-94 to R-104; the `--cores 1` measurement; F-105; the comments of `linux.yml` |

For nº 5 to nº 7 what came after is documentation only, and for nº 7 comments of the workflow, whose
parsed content is unchanged. Reviewing a final state again is the owner's
to ask, as those dossiers say. What the cloud cannot settle:

| From | What remains |
|---|---|
| nº 3 | the links between upstream corrections and our anomalies are hypotheses; only part of the 675 upstream commits was read line by line |
| nº 4 | the A-candidate's effect in the game is unknown; **R-42**: whether the local surveillance keeps stderr is the owner's check, before the first session on **any** A build (patch 0101 is in all of them), M3-D's included; **R-45**: identical compiled code is the open point of §6; 0104 on Direct3D 12 waits for the Windows validation after LOT-06 |
| nº 5 | the results of 2026-12-14 are REPORTED; the port has never been built on v0.15.0, and none of our patches applies to it as it is |
| nº 6 | 0107 has never run in the game; that A's folder with one file replaced behaves as an A+0107 port is inferred, and checked by M3-D's step 3.4; MoltenVK untested |
| nº 7 | option T is applied nowhere, and was built on the eleven-patch SDK only; the nine-, ten- and eleven-patch SDKs keep the race |
| nº 8 | two harmless alterations of the tool are refused by no test (F-107); the tests of R-137 and R-138 were read by no third party, **a reserve the owner accepts** if CI is green and the tool unchanged (§8); the tool reads Linux objects only, not macOS or Windows ones |
| all | Windows and macOS were never built |

## 6. Local work left, on the owner's machine

**The M5 build is done (REPORTED, 2026-12-22)**: A SDK conforming, 364 of 364 compiled, generated trees
`IDENTICAL` over 703 files, no unresolved dynamic symbol, the eleven-patch candidate and the milestone
intact. The official object comparison says **`DIFFERENT`**: four objects present on one side only, no
difference in the seven pairs compared. A wider diagnostic found none in 357 pairs. The owner **refuses
a waiver** and has ordered the comparator or its instructions corrected.

**The cause, as nº 8 establishes it on synthetic objects**: the mandate's `--under` looked at the
executable's own folder only, which holds none of the generated code; and two objects of the SDK carry
its store path in their names, so they could not be paired.
**The official comparison, run by the owner with the tool of `23b5ba9` (REPORTED, 2026-12-23, not verified
in the cloud): `IDENTICAL`, 359 objects, exit status 0.** 9 + 328 + 22 pairs in the three folders, exactly
two of them made through the SDK's declared folder: the figures nº 8 expected. Beside it, all the same:

| Installed headers | Static libraries | Compiler | Compile commands |
|---|---|---|---|
| 1 169 files | 17 files | clang 20.1.8 | 374, normalised |

No line said *NOT READ*. So, by this report, the compiled code of the M5 build is that of the current
candidate. That says nothing about how either behaves in the game.

**Since then (REPORTED)**: the A+0107 SDK is built locally; `$PORTAD` is ready, and over 389 files compared only
the graphics plugin differs from `$PORTA`; **M3-D's run R-W has been made** on the A-candidate, with nine
private captures: the depth storage defect is reproduced (189 pixels out of 189 agreeing), the conversion is
confirmed off in all nine, blur and haze are reproduced. Nothing is compared yet and no anomaly is closed.

**The complete M5 block of `513d04a`, run again read-only (REPORTED)**: the same verdict and the same figures,
status 0, nothing on stderr, the eight intermediate commands at 0, *NOT READ* for a folder that does not exist,
the builds intact. **R-134 and R-135 are confirmed; the owner lifts the local reserve on M5.**

> **Since then (F-109, 2026-12-24)**: the owner validated the order of what is left: M3-D, M4, AUDIO-01 where it fits,
> M5's sessions and the rest of M6, then the protocols of `BUG-006` and `BUG-005`, now written
> (`docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md`) and not run. M3-D's further pass is done (REPORTED), its report to
> come. M4's build is confirmed as authorised. The table below is kept as it was.

| Order | Work | State |
|---|---|---|
| 1 | the M5 block of nº 8 run again, in its present form | **done** (REPORTED): R-134 and R-135 confirmed |
| 2 | R-42's check that stderr is kept, and M6's look at `/dev/shm`, both due before the first session on an A build | **done** (REPORTED, 2026-12-23, after the merges were authorised): stderr kept, checked with a dummy and again in R-W; no `xenia_memory` name before R-W (F-108) |
| 3 | **M3-D**: configurations R, S, P, PS, two runs each | R-W done, a further pass planned for the confetti and the missing scenes; seven runs left |
| 4 | M4's build and sessions (`BUG-007`, `BUG-008`, `BUG-001`) | build authorised (F-096, F-104); each launch on the owner's word |
| 5 | M5's sessions, after M4's as the register plans for `BUG-008`; then M6's other steps | each launch on the owner's word |
| 6 | AUDIO-01 | prepared, not run (REPORTED, 2026-12-21) |
| 7 | details still missing: the two times of M2-G's `BUG-008` lines; the provenance of 629/734, of "5 outside" and of 627/732; the SDK of the old tree; M7's four answers | when convenient |
| — | M2-F | postponed, no date |
| — | the keyboard and gamepad together (`BUG-006`), and Trial 5's revalidation, both handed on by LOT-05B (F-090) | not started |

## 7. Decisions still open

| | Decision | When | Recommendation |
|---|---|---|---|
| **1** | **Merge nº 3 to nº 9?** *"Aucune fusion autorisée à ce stade"* (the owner, 2026-12-22, again on 2026-12-23) | when the owner says | one by one as in §2. The merges change no SDK path and no local folder |
| 2 | Merge before or after the comparator's correction? | with 1 | **before**: its correction, nº 8, follows nº 7 and changes files nº 4 and nº 6 bring. Meanwhile the reference branch holds the tool as it is. The other choice is to merge nº 3 and hold nº 4 to nº 7 |
| 3 | Pull requests nº 8, then nº 9 (this file) | after nº 7 | in that order (§8) |
| 4 | C-5: our audio counter 0103 or upstream's | at the migration to v0.15.0 | wait for AUDIO-01, as decided |
| 5 | When the A-candidate line next moves, and takes option T | after M3-D, macOS and Windows | nothing now |
| 6 | What M3-D's result changes for `BUG-002`, `BUG-003a`, `BUG-003b` | after M3-D | none is closed before |
| 7 | Whether the local launcher keeps turning the depth setting on by default (*"provisionally"*, D-3) | after M3-D | — |
| 8 | Pull request nº 1, `lot-00-feasibility` into `main`, which will then carry all of this | later | outside this file |
| 9 | The migration to v0.15.0, and the opening of LOT-06 | later | outside this file |

Decided and not reopened: D-1 to D-5, C-1 to C-4, Q-1 to Q-5, E-1 to E-3.

## 8. Pull request nº 8, integrated after its counter-check

Prepared on the owner's instruction of 2026-12-22. It is not one of the five; it comes right after them.

| | |
|---|---|
| **head** | `9291a4f`. Since `23b5ba9`, the commit the owner used, **the tool is the same, byte for byte**; its tests and the documents changed. It contains nº 7's `1d81dfa`. Base now: nº 7's branch, to be changed to `lot-00-feasibility` like the others |
| **content** | `tools/compare_object_code.py` and its tests, the mandates M3-D, M4 and M5, F-107. No SDK, patch or workflow change of its own |
| **CI** | `23b5ba9`: runs 130, 131, 8 jobs each, all green, first attempt. `513d04a`: runs 134, 135, the same. `9291a4f`: §3 |
| **reviews** | independent, favourable with reserves, R-120 to R-127 treated. Then the counter-check the owner ordered, on `f56f864`, aimed at false `IDENTICAL` verdicts and at the compiler and compile-command checks: **nothing blocking or major**; R-120 to R-127 confirmed, R-123 in part; six minor findings, R-128 to R-133, treated. Then the **last counter-check** the owner ordered on 2026-12-23, of R-128 to R-133, on `23b5ba9`: **favourable, nothing blocking or major, no unjustified `IDENTICAL` found**. R-130 to R-133 confirmed, R-128 and R-129 in part; three minor findings |
| **the three findings** | **R-134** (compile commands read *DIFFERENT* for nothing on some paths) and **R-135** (*same* possible when one command failed on both sides): corrected in the mandates' commands, and read again by another agent. **R-136** (four alterations of the tool that its tests do not catch): first recorded and left, then treated on the owner's order, below |
| **the real builds** | `IDENTICAL`, 359 objects, and the four other checks the same (REPORTED, with `23b5ba9`; §6) |
| **R-136, taken up again** | on the owner's order of 2026-12-23, tests only: no functional defect was found, so the tool is unchanged. **The four alterations are now refused**, under gcc and clang. **None was equivalent**: one gave a false `IDENTICAL`, one a false `DIFFERENT`, two a traceback in place of the verdict. Independent counter-check of the new tests: **favourable, minor reserves, no defect of the tool**. Its two findings on coverage, R-137 and R-138, have their own tests, written after it and read by no third party. **The owner accepts that reserve** (2026-12-23) on two conditions: CI green (§3), and the tool kept identical (checked: the same file in `23b5ba9`, `513d04a`, `9291a4f` and here) |

**Merged after nº 7** in the scratch tree: no conflict, tree identical to its head. Then comes nº 9, this
file, which contains nº 8. Merging these two adds 28 test runs of the pinned suite to the 52 of §2.

The block to run is that of `docs/LOT-05C-B_LOCAL_MANDATES.md`, section M5, **at `513d04a` or later** (`9291a4f` prints the same commands).
**Expected: `IDENTICAL` on 359 objects, then *same* four times** (headers, static libraries, compiler,
compile commands). The object comparison itself has not changed since `23b5ba9`: the
owner's verdict, obtained with that commit, stands. The owner has since run the whole block of
`513d04a`, with the same verdict: R-134 and R-135 are confirmed (REPORTED).

## 9. Limits

* The state of GitHub is that of 2026-12-23. Any new commit on one of the branches makes §2 and §3
  to be read again.
* The 61, 77 and 22 % assume independent builds and rest on four failures in 225 runs.
* Nothing local was verified: §6 repeats the owner's report.
* The reviews of the five lots were not redone here; §5 takes their verdicts from their own
  records.

## 10. Independent review of this file

A separate agent, read-only, with no part in the writing, checked this file against the history, GitHub,
the registers and the workflow. **Verdict: favourable with reserves.** It redid the merges, the commit
counts, the CI table and the test-run counts, and found them right. Its reserves:

| | Reserve | Treated |
|---|---|---|
| **R-105** | R-42's stderr check was placed before M4 only | before any session on an A build (§5, §6) |
| **R-106** | M3-D's step 1.2 lets a `DIFFERENT` build be reused; "the substance agrees" was too strong | §4, row 1; sent to pull request nº 8 |
| **R-107** | no wait for CI between two merges | §2, step 6 |
| **R-108** | nº 4 brings the comparator under correction, unsaid | §1; §7, decision 2 |
| **R-109** | not every reserve was treated: R-42's check; R-65 to R-69 do not exist | §5 |
| **R-110** | the final heads were not reviewed, unsaid | table in §5 |
| **R-111** | 61 % and 22 % had no range | §2 |
| **R-112** | the other comparisons M3-D and M4 ask for were not listed | §6, row 1 |
| **R-113** | M5's sessions came before M4's | order restored, §6 |
| **R-114** | items missing: keyboard and gamepad, Trial 5, the launcher's default, nº 1 | §6, §7 |
| **R-115** | "every head green" while nº 7 was still running | published after its two runs ended (§3) |
| **R-116** | the fifth merge was simulated on an older head | redone on `9298416`, then on `1d81dfa`, §2 |
| **R-117** | who does the GitHub steps was not said | §2 |
| **R-118** | M5 judges 0104 against a session whose setting is not known to have applied | §4, row 8 |
| **R-119** | AUDIO-01's state was not dated | §4, §6 |
