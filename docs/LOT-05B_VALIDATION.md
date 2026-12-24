# LOT-05B — The functional validation campaign

Prepared 2026-12-07 (`docs/DECISIONS.md` F-037), and ordered the same day by the owner's second
mandate (F-041): the real rebuild of the ten-patch milestone, then the eleven-patch candidate, then
**the module-load trial first**, then the campaign, *"avec mon concours"*. **Nothing here has been
run.** Every step from P1 on happens on the owner's machine and every trial needs the owner at it;
the mandates are explicit: *"Attends ma disponibilité pour les essais nécessitant une intervention
humaine"*, *"Aucun lancement sans ma disponibilité"*, and, on the last one (F-044): *"Attends ma
confirmation de disponibilité avant les opérations sur ma machine."*

**Where this document sits in the owner's eight operations** (F-044; the table is in
`docs/ROADMAP.md`): operations 1 to 4 — protect the ten-patch SDK, compare its hash, verify the
confinement and the milestone's integrity, rebuild the ten-patch milestone — are P0 and P1 below
and are written out in `docs/REPRODUCIBILITY.md`; **operation 5** is P2, the candidate;
**operation 6** is Trial 0; **operation 7** is trials 1 to 7; operation 8, the submission to the
owner's final validation, is what §10 and §12 prepare the record for.

**The SDK's tests do not validate the game**, and nothing in this repository may say they do. What
they establish is listed in §2 beside what they cannot; the game is validated by the owner, at the
screen, trial by trial.

The first match (F-028) was one match in one session. This campaign widens what is known, one
question at a time: a whole match, a save that survives a restart, the World Cup competition,
several matches in a row, sound, controls, and how fast and how heavy it all is.

## 0. The rules, which are the same for every trial

| | Rule | Where it comes from |
|---|---|---|
| 1 | **The milestone is never what gets run, and never what gets changed.** The trials run a *candidate*: a new build in its own folder, with its own saves, cache, logs and configuration | F-031 |
| 2 | The owner plays and judges. The assistant prepares, starts the game on the owner's word, and reads logs. **It never looks at the image**, and reads no screenshot | carried over from the technical referential; `docs/LOT-02_PROTOCOL.md` §2bis.2 |
| 3 | Nothing is changed during a trial: no setting, no file, no rebuild | the mandates of 2026-12-07 |
| 4 | **No automatic relaunch.** A trial that fails is recorded as failed. Starting again is a new trial, on the owner's word | same |
| 5 | The game runs confined, in a transient systemd scope whose `RuntimeMaxSec` carries the deadline — systemd ends the trial, not the assistant's attention | F-028 |
| 6 | After every trial: no process, no scope, nothing left in shared memory. Checked, not assumed, and checked on the control group, not on the unit's record. **Amended 2026-12-08 (arbitrage 15, F-049)**: the pinned SDK ends the process at once when its window closes and never removes the file that backs the guest's memory, so **that one file** — created in `/dev/shm` by the trial's own process — is recorded, then removed after the trial once it is verified that no process holds it. Held by a process, it fails the rule and is left alone. Anything else left fails the rule as before | F-028, first imprecision; F-049 |
| 7 | **A phase boundary is a file, not a sentence.** `touch <trial folder>/<phase>` is what the instruments watch. If the owner says it in conversation instead, the assistant touches the file itself and records that the timestamp is its own, and late. **Since 2026-12-09 (F-050)**: how late is not left unknown — the time at which the owner's word was received is recorded beside the file's, and it is that time which bounds the phase | F-028, second imprecision; F-050 |
| 8 | A log can count; it cannot see. Every trial below separates what the log establishes from what only the owner can say, and the second column is never filled in from the first | F-028 |
| 9 | Each instrument is first run against a dummy process, the same day, before it is trusted on the game | the two imprecisions of F-028 were both instruments |
| 10 | What is published is verdicts and aggregate figures. Trial folders, logs, save listings and anything naming a private path stay private | governance |
| 11 | **Nothing is started without the owner's availability** — not a generation, not a build, not a launch. Preparing a command is not running it | the mandate of 2026-12-07, F-041 |
| 12 | **A passed SDK test is never reported as a validated game.** A trial is passed by the owner's statement, and by nothing else | same |
| 13 | **How a session ended is established by rule 13bis below, not by `Result=success` and not by the close line alone.** Corrected 2026-12-11 after a static reading of the SDK (F-074) | F-062, then F-074 |

### 13bis — what establishes a deliberate close, and why the obvious test is not enough

The campaign's test since F-062 has been the title's own log line *"Window closing, shutting down…"*.
**That line is necessary and it is not sufficient**, and the reason is in the pinned SDK:

| Read in `bd833a2` | |
|---|---|
| `ReXApp::OnClosing` logs the line | `src/ui/rex_app.cpp:525` |
| `OnClosing` is sent to the listeners by `Window::Close()` | `src/ui/window.cpp:566` |
| a user closing the window raises `SDL_EVENT_WINDOW_CLOSE_REQUESTED`, which reaches it | `src/ui/window_sdl.cpp:541` |
| **but so does a signal**: `SDL_EVENT_QUIT` is turned into a **synthetic** `SDL_EVENT_WINDOW_CLOSE_REQUESTED` on every window, *"rather than terminating the message loop directly"* | `src/ui/windowed_app_context_sdl.cpp:197` (`ProcessQuitRequest`) |
| and SDL3 raises `SDL_EVENT_QUIT` on **SIGINT and SIGTERM**, this SDK setting no `SDL_HINT_NO_SIGNAL_HANDLERS` | verified by its absence in the whole tree |

**So `systemctl --user stop` and an expiry of `RuntimeMaxSec` — both of which send `SIGTERM` — produce
exactly the same line through exactly the same code path as the owner's own click.** The line says a
close request was handled; it does not say whose.

**The rule, from 2026-12-11 and amended by R-23 on 2026-12-12.** Four technical conditions, printed by
the instruments rather than assumed:

1. the title logged *"Window closing, shutting down…"*;
2. **no stop was asked of the scope by the instrument** — no interruption record exists;
3. **the deadline did not fire** — `Result=success`, not `timeout`;
4. the session ended **before** that deadline.

> **R-23 (the owner, 2026-12-12)**: *"distinguer une demande de fermeture traitée d'une fermeture
> volontaire effectivement confirmée par l'utilisateur."*
>
> **What the four conditions establish is only that no signal of ours produced the line.** They
> exclude **one** author — this instrument — and nothing more: they cannot tell the owner's click from
> any other `SIGTERM` the machine might deliver, and they say nothing whatever about intent. So:
>
> | | |
> |---|---|
> | all four hold | **a close request was handled and no `SIGTERM` of ours produced it.** The termination is recorded as **author awaiting the owner's confirmation** |
> | the owner then states they closed the window | **a deliberate close, confirmed.** That statement, and only it, makes it one |
> | 1 holds, any of 2 to 4 does not | **a close request handled, author unattributed** — never the owner's |
> | 1 does not hold | R-20 applies: a process that went away without that line is a **disappearance**, not a close |
>
> The instruments no longer print *"a deliberate close by the owner, established"* on the four
> conditions alone, and `trial6.sh` was corrected the day the reserve arrived.

**Every session of this campaign was re-examined against the four conditions** when the defect was
found, and **all twelve that carry the close line satisfy them** (F-074): no interruption record,
`Result=success`, and each one ending far short of its deadline. So **no session's line was produced
by a signal of ours**, and no technical verdict changes.

**But under R-23 the label does change for the sessions whose owner never said so** (F-076). A close
is *confirmed* only where the owner's own words are in the record. Where they are not, the termination
now reads **"close request handled, author awaiting confirmation"** — which is not a doubt about the
facts, only an honest account of who has stated what.

### What "the owner's words" means

For every trial the record holds the owner's judgement **verbatim**, in their language, dated. A
trial with clean logs and no statement from the owner is **not passed**: it is unjudged.

## 1. Preparation — what can be made ready before the owner sits down

None of this needs the owner at the screen, but all of it happens on the owner's machine and
**step P2 generates and builds**, so it needs the owner's go-ahead like any generation.

| | Step | Done when |
|---|---|---|
| P0 | **Operations 1 to 3.** Step 0 of `docs/REPRODUCIBILITY.md` §4.4 — a lasting root for the ten-patch SDK, its content hash read (§2 there), and in `$BWRAP` a bubblewrap this machine allows a user namespace — then step 1, the tool's check alone | `nix-store --query --roots` lists the link; the hash is recorded beside the three others, equal or not; `"$BWRAP" --ro-bind / / true` returns 0; the check has said that the milestone matches its manifest and how it is protected, having generated and built nothing |
| P1 | **Operation 4.** The complete rebuild of the **ten-patch milestone**, `docs/REPRODUCIBILITY.md` §4.4, first | it has one of the four verdicts of §4.5 there, **whatever it is**, and the milestone is reported untouched. It is first because it proves the instrument on real data before the campaign depends on it. A `DIVERGENCE` in the rebuilt code or binaries, or a `CANNOT CONCLUDE`, is recorded and reported, and **the owner decides whether P2 goes ahead**: the candidate is judged on its generated code and on the trials, not on the milestone's reproducibility, but that is the owner's call to make with the verdict in hand. **A milestone that no longer matches its own manifest, or `THE MILESTONE CHANGED`, stops everything** (§11) |
| P2 | **Operation 5.** The candidate build | see below |
| P3 | The candidate's folder is made self-contained — **done 2026-12-08** | an empty `portable.txt` beside the executable, and the runtime configuration copied **from** the milestone into `userdata/fifawc10.toml`. Saves, cache and logs then live under `userdata/` there and nowhere else |
| P4 | A copy of the trial script adapted to the candidate — **done 2026-12-08, extended through 2026-12-09** | the copy, not the milestone's: budget per trial, **no `LD_LIBRARY_PATH`**, the phase files of rule 7, memory accounting on the scope |
| P5 | Dry run of every instrument against a dummy process — **done before each trial, 2026-12-08 and 2026-12-09** | the deadline fires and is reported as a deadline; the memory figures are read from the scope's control group; a touched phase file is seen |

**State on 2026-12-08.** P0 is done (F-045). **P1 is done and its verdict is `DIVERGENCE`** (F-046):
the generated code of a pristine tree holds the milestone's functions, distributed differently
among files. By the rule of P1 the owner decided whether P2 goes ahead, and it does, **with the
criterion restated** (F-047): *"J'autorise l'opération 5 avec le nouveau critère proposé."* The
candidate's generated code is judged against the pristine ten-patch rebuild of operation 4, not
against the milestone's fingerprints, which no pristine tree can give. **P2 is done, and that
criterion is met** (F-048): `IDENTICAL`. **P3 to P5 are done, and Trial 0 was run once** (F-049):
the module loads with neither workaround, and the trial as a whole is **not passed** — the owner
saw the menu, the keyboard did not answer, no gamepad was tried, and rule 6 failed on a file the
game left in `/dev/shm`. **The owner decided the same day** (arbitrage 15): a new Trial 0 with the
gamepad, the configuration unchanged, and rule 6 amended for that one file.

**State on 2026-12-09.** **The new Trial 0 is passed, by the owner's statement** (F-050): *"Oui
tout fonctionne parfaitement"*. The module loads with neither workaround a second time, the menus
respond to the gamepad, and rule 6 as amended is met. **The gate is open**; no trial of the
campaign has been run. Two things the campaign inherits: the candidate's data folder now holds the
cache and the saves of two trials — so no trial starts with an empty shader cache, and Trial 2's
first session needs the saves folder set aside first, on the owner's word; and, for every phase, the
time at which the owner's word was received is recorded beside the time of the file (rule 7).

**State on 2026-12-10.** **Trial 1 has been run and recorded** (F-052): the match went from the
kick-off to the final whistle and back to the menu, and **the owner found the sound and the image
defective**. Arbitrage 17, which that opened, is **answered**: the control is the pristine ten-patch
rebuild of operation 4, and §13 below is what it is. Operations 1 to 3 and both trees of 8 December
were verified again that day and are unchanged (F-053). **No trial of the campaign runs before the
control session**, which needs the owner at the screen.

**Found the same day, before Trial 1** (F-051): `FIFAWC10_PERF_LOG=1` writes nothing on a Release
build against the pinned SDK, so the frame-rate rows of §3, §6 and §9 cannot be filled as they are
written, and no log counts draws under Vulkan. The game's log holds one timestamped line per frame
handed over for presentation, from which a frame rate can be read afterwards. **The owner decided
the same day** (arbitrage 16): Trial 1 goes ahead as defined, and the frame rate of each phase is
read afterwards from those lines by `tools/summarise_present_log.py`. No draws are counted. §3, §6
and §9 are amended below, each where it named the old instrument.

**Trial 1 was run the same day** (F-052), with the sound judged during it at the owner's choice
(§7 allows it). By the owner's answers the match ran from the kick-off to the final whistle and
back to the menu. **The owner finds the sound and the image defective**: the sound crackles as
soon as 3D arrives; confetti is drawn in front of everything, and a grey haze or a blur covers the
coaches, corners, some spectators and the replays. Neither is diagnosed, and it is not known
whether the milestone shows them. Two things about this protocol itself came out of the trial:
**§3 asks whether things are there and move, and never whether the image is right**; and
**announcing five phases while holding a gamepad does not work** — half-time and the restart were
not announced, and the kick-off is known only by the owner's estimate. No other trial is started
before the owner decides what follows (arbitrage 17).

### P2 — the candidate

The same commit, the same two modules and the same configuration as the milestone, built against
the **eleven-patch SDK** in a pristine tree. One variable changes: the SDK's runtime, by patch 0011.

```bash
export M="$WC2010_PRIVATE_DIR/milestones-fifawc10/first-playable-match-linux-20261207"
export C="$WC2010_PRIVATE_DIR/candidate-$(date +%Y%m%d-%H%M)"
export SDK="$(nix build .#rexglue-sdk --print-out-paths \
              --out-link "$WC2010_PRIVATE_DIR/gcroots/rexglue-sdk-eleven" | tail -1)"
```

The `--out-link` is deliberate: the candidate's binaries will name that store path, as the
milestone's name the ten-patch one, and the link is what keeps it from the garbage collector.
`$BWRAP` is the one of P0.

```bash
python3 tools/check_sdk_variant.py --sdk "$SDK" --expect eleven
```

```bash
nix develop --command \
    python3 tools/rebuild_milestone.py --milestone "$M" --work "$C" --candidate --sdk "$SDK" \
            --bwrap "$BWRAP" --image "$WC2010_PRIVATE_DIR/iso/<your>.iso"
```

`nix develop` on this branch is the right shell here, since its SDK is the eleven-patch build the
candidate links. The run is confined like the rebuild: what it starts can write to `$C` and to
nothing else, the milestone least of all (`docs/REPRODUCIBILITY.md` §4.6).

What the run reports, and what each line is worth:

| Line | Meaning |
|---|---|
| *generated code … DIFFERENT from the fingerprints recorded for the milestone*, and the two lines `MISMATCH  generated/default` and `MISMATCH  generated/fifadllzf` | **expected since F-046, and no longer the criterion**: no pristine tree gives those fingerprints, whatever the SDK. What judges the generated code is the comparison below (F-047) |
| *binaries … not the milestone's, as expected* | not a verdict on anything |
| *the module is beside the executable* and *no bare-name link* | the two things patch 0011 needs and route A's leftovers would hide |
| *the milestone is untouched* | the seal before and after the run agree |
| `VERDICT: DIVERGENCE -- 2 difference(s) established` | expected for that reason, **and only with exactly those two `MISMATCH` lines**. Any other `MISMATCH`, a `STOPPED`, a `CANNOT CONCLUDE` or `THE MILESTONE CHANGED` means there is no candidate to try. This line says nothing of the milestone's reproducibility — operation 4 did — and the candidate has not been run |

**The criterion, since F-047.** `$W` is the work folder of operation 4's rebuild — the pristine
ten-patch tree, kept:

```bash
python3 tools/compare_generated_trees.py "$W/fifawc10-ours/generated" "$C/fifawc10-ours/generated"
```

It reads both trees and writes nothing. It sets aside, by name, the bookkeeping of a run —
`codegen.stamp`, `codegen.build.stamp`, `codegen.d` — and compares everything else file by file,
then function by function.

| Its verdict | For the candidate |
|---|---|
| `IDENTICAL` | **accepted for Trial 0.** Its generated code is, file for file, that of the pristine ten-patch rebuild, whose functions are the milestone's (F-046). The eleven-patch generator wrote what the ten-patch one writes |
| `SAME FUNCTIONS, ANOTHER DISTRIBUTION` | the functions are the rebuild's, and two pristine generations did not distribute them alike. Recorded and reported; **the owner decides** |
| `DIFFERENT` or `CANNOT COMPARE` | there is no candidate to try |

**What the candidate is, then.** It differs from the milestone by two things: patch 0011 in the
SDK's runtime, and the distribution of the same functions among files. The pristine ten-patch
rebuild differs from the milestone by the second alone, **and is kept as the control**: if a trial
fails on the candidate where the milestone passed, the same trial on the control says which of the
two it was — before anything is concluded about patch 0011.

The same tool, run on the tree the milestone was built in and on `$W`, puts the comparison of F-046
on record with an instrument of this repository; its expected verdict there is
`SAME FUNCTIONS, ANOTHER DISTRIBUTION`.

This is a generation and a full build. **It is the one new generation the campaign needs**, and it
is not avoidable without running the trials in the very tree the milestone describes, which rule 1
forbids.

## 2. Trial 0 — the candidate starts without route A

**The gate.** No other trial runs on the candidate until this one passes.

**Question.** Does a real `libfifawc10_fifadllzf.so` load from the folder of the executable, with no
link and no `LD_LIBRARY_PATH`? The SDK's tests and the consumer check say it should (F-032); nothing
has shown it with the game.

**What is known before this trial, and what is not:**

| Established, without the game | Not established by any of it |
|---|---|
| five tests in the SDK's own suite pass: a library is found beside the executable with `LD_LIBRARY_PATH` unset, one only that variable could reach is refused, the folder of the executable wins over the variable | that the game's own module — recompiled code of the title, not a fixture of a few lines — loads that way |
| a stand-in consumer built against the *installed* eleven-patch SDK loads its module from the folder of its executable (CI, every run) | that the process then starts the title, reaches a menu, draws anything, or plays |
| the candidate's generated code is, file for file, the pristine ten-patch rebuild's (F-048); and that rebuild holds the milestone's functions, every body identical, in another distribution (F-046) | that the candidate behaves as the milestone did: this trial is its first observation |

| | |
|---|---|
| Before | P0–P5 done. Three things are read, not assumed: **no bare-name link** beside the candidate's executable (P2 reports it, and the folder is listed again now); **`LD_LIBRARY_PATH` absent** from the scope's environment, read back from the running process's own environment (`/proc/<pid>/environ`), not from the command that started it; and, once the process is up, **which file it mapped** — the `libfifawc10_fifadllzf.so` line of `/proc/<pid>/maps` must name the candidate's folder and no other |
| The owner | starts on their word; waits for the main menu; quits. **With the configuration of the milestone the device is the gamepad**: the keyboard is off unless the configuration turns it on (§8), and the game has no way out but its window being closed |
| Budget | 10 minutes, stop included |

| The log must show | The log must not show |
|---|---|
| `Registered recompiled module: pe='fifadllzf.xex' guest='fifadllzf.xex' lib='fifawc10_fifadllzf'` — the line has three fields; it was quoted here without the second until Trial 0 showed it (F-049) | `Failed to load shared library for module` |
| `unclipped draws on CPU=true, invalid fetch constants=true` — the two settings, read from the app's own line | an access violation; an invalid indirect call |

**Only the owner can say**: that the menus appear and respond.

**What a pass is worth.** That the module loads with neither workaround, on this machine, once, and
that the owner saw the menus. It is the gate to the campaign, not the campaign: no match has been
played on the candidate at that point.

**If it fails.** The error line now says where the runtime looked (`looked for '…'`). Record that
path and stop. **Do not put route A's link or variable on the candidate to get past it**: that
would make every later trial a trial of route A again. The owner then decides between a corrected
0011 and running the campaign on a ten-patch rebuild.

## 3. Trial 1 — a full match

**Question.** Does a match run from kick-off to the final whistle and back to the menus? The first
match was validated on play, not on completion.

| | |
|---|---|
| Before | Trial 0 passed. The game is started exactly as it was for Trial 0 — the same script, the same configuration — whose log holds the debug-level lines, one per frame presented, that the frame rate is read from (F-051). `FIFAWC10_PERF_LOG=1`, which this row asked for until 2026-12-09, writes nothing on this build |
| The owner | Kick Off, any two teams, the game's default half length; plays both halves; lets the post-match screens run; returns to the main menu; quits |
| Phase files | `kickoff`, `halftime`, `secondhalf`, `fulltime`, `menu` |
| Budget | proposed 40 minutes; the owner sets it from the half length they choose |

| The log can establish | Only the owner can say |
|---|---|
| the process lived from `kickoff` to `menu` with no access violation and no invalid indirect call | players, ball and referee are there and animate through **both** halves |
| errors and warnings, counted by message, and whether any class of them *starts* at a phase boundary | half-time and full-time happen as transitions, not as a cut or a hang |
| presentation **requests** per second, per phase — *not images displayed* (§9.1, C4b) — (`tools/summarise_present_log.py`, one segment per phase, read from the log after the trial) | replays and goal sequences play; the score and the clock are right |
| ~~draws submitted per second, per phase~~ — **not available**: nothing in a Release log counts draws, and under Vulkan nothing counts them at all (F-051) | the post-match screens appear and the game returns to the menu |

**Stop** on a black screen that lasts, a freeze, or controls that stop answering. The owner says
which, and the trial is recorded as failed **at that phase**.

## 4. Trial 2 — save, close, reload

**Question.** Does what the game saves survive a restart? This is the path upstream's patch `0008`
exists for: before it, the game *"found none, asked for the profile setup on every start and wrote a
new save file each time"*.

Three sessions, each ended **by the owner**, never by the deadline — a process killed by
`RuntimeMaxSec` has not been asked to save, so a deadline voids the trial.

**How a session ends — amended 2026-12-10 by the owner** (F-060), after session A found §4's original
requirement unachievable: *"Je valide l'amendement du protocole §4 : fermeture normale de la fenêtre
pour les trois sessions."* So **all three end the same way, by closing the window normally**. What was
to be told apart by the manner of quitting is not, and cannot be, on a console title; what the three
sessions tell apart instead is **what the owner asked for**: *"vérifier successivement la relecture,
la modification et la persistance des sauvegardes"* —

| | What each session is now for |
|---|---|
| A | a save is **written** from nothing. Done (F-059): the profile was asked for, a setting was changed, two files were written |
| B | the save is **read again** — the profile is not asked a second time and A's setting is still there — and then **modified**: a second setting is changed |
| C | the modification **persists**: B's change is found again, and nothing of the three sessions has been lost |

**This mapping of three verifications onto two remaining sessions is a reading of the owner's
sentence, written down so that it can be corrected**, as F-044's reading of arbitrage 13 was. If B
and C were meant to divide the work differently, the owner says so and this table changes.

| Session | The owner | Recorded |
|---|---|---|
| A | starts on an **empty** saves folder; goes through whatever profile setup the game asks for; changes one setting they will recognise, of their choosing; ends by **closing the window normally** | whether a profile setup was asked (expected: yes, once); the listing of `userdata/saves` — names, sizes, times — taken after the process has gone |
| B | starts again; **looks for the setting A changed**; then **changes a second setting** they will recognise; ends by **closing the window normally** | whether a profile setup was asked again (**expected: no**); whether A's setting held; what the second change wrote; the listing again |
| C | starts a third time; **looks for both settings**; ends by **closing the window normally** | whether B's modification is there; whether anything was lost between the three; the listing again |

| The listings can establish | Only the owner can say |
|---|---|
| that session A wrote something, and what changed between A, B and C | that the game did not ask for a profile again |
| that B and C did **not** each add a new profile's worth of files — `0008`'s symptom | that the setting they changed is the one they find |

The listings are private. What is reported is counts and the three answers.

**Not covered here**, deliberately: a save made *inside* a competition is Trial 3; what a forced stop
leaves behind is not tested at all.

### What this trial also records, on the owner's instruction of 2026-12-10

*"Porter une attention particulière à l'erreur `rmcsave:` et à la persistance effective des
sauvegardes."* So, beside the three answers above:

| | |
|---|---|
| **BUG-004** (`docs/ANOMALIES.md`) | every `rmcsave:` line of each session, in order and with its time, and **whether an error falls before the device is registered** — the ordering Trial 1 showed. The three outcomes the qualification can have are written out in the register, and this trial is what chooses between them |
| **the saves, effectively** | the folder is listed **before and after every session** and the two are compared: what the session wrote, what it kept, what disappeared, and whether any file's size or time changed. The count of save **files** is checked by itself — session A must write at least one, and B and C must not end with fewer than they found, which is patch `0008`'s symptom read from the listing rather than from the owner |
| **session A's empty folder** | the saves of Trials 0b and 1 are **moved aside, never deleted**, into a dated folder beside them, and only on the owner's word — `SET_ASIDE_SAVES=1`. Without it session A is refused and nothing is moved (F-050 asked for exactly this) |
| **a deadline voids a session** | already §4's rule, and the instrument now enforces it: `Result=timeout` is written as `SESSION VOID`, not as a result. A session run again is a **new session**, on the owner's word, never a retry (§0, rule 4) |
| **one folder per session** | `trial2a`, `trial2b`, `trial2c`, the three together being Trial 2's record (§10). None is reused |

**Trial 2 is complete, 2026-12-11** (F-063). Session C read the state in the game, changed nothing
before observing it, and ended with a deliberate close. The owner: *"Le profil est conservé. Mais le
reste est perdu (difficulté + durée)"*. So the chain the owner wanted stands as:

| | |
|---|---|
| **creation** | a save is written — at profile creation, two files (session A) |
| **re-reading** | it is found again across a restart and a new day; no profile setup asked (session B), and the profile seen again in the game (session C) |
| **modification** | a setting changed in session **is not written** (session B-bis) |
| **persistence** | and so **it is lost**: the difficulty and the match duration are gone, in the game as on disk (session C). **`BUG-005`** |

**Also on record**: all three sessions, and B-bis, ended with a **deliberate close** established by the
title's own log; `BUG-004` fired in four of the campaign's eight runs with **no observed consequence**;
and rule 6 was met in every session. What is validated, what is an anomaly and what is not conclusive
is set out entry by entry in `docs/DECISIONS.md` F-063.

**State on 2026-12-11, after session B-bis** (F-062), which the owner chose to verify the whole chain:
**a setting changed in session is not persisted.** The difficulty and the match time were changed and
held across matches — memory, not disk — and **not one byte of the saves changed**, before the close or
after it. **The termination was a deliberate close**, established by the title's own log, which also
settles sessions A and B: all three ended with a close request received and handled. The profile
re-reading was not stated for B-bis. **Session C still has no written modification to find again**, and
waits on the owner's authorisation and on what they decide the session is now for.

**Earlier on 2026-12-11, after session B** (F-061): **the re-reading is established** — no profile setup
was asked for and the save of 10 December was read without being rewritten — **the modification was
not carried out**, nothing having been written, and session A's setting stays **inconclusive** for
want of a name. `BUG-004` **fired in that session and the save was found anyway**. So **session C has
nothing new to look for** as the table above defines it: whether a further session B makes the change,
or C goes ahead with the narrower purpose of confirming A's save once more, is the owner's to settle,
and **session C waits on their authorisation** in any case.

**State on 2026-12-10, after session A was run** (F-059): the profile was asked for, a setting was
changed, **2 save files were written** — a settings blob of 494 349 bytes and its header — rule 6 was
met, `BUG-004` was **not reproduced**, and the initial saves were never touched. **But §4's requirement
that session A quit through the game's own menu cannot be met by a console title**: the session ended
with the process exiting, and the instrument cannot tell a closed window from an exit by itself. **The
amendment that follows is the owner's**, and sessions B and C wait on it as well as on their own
authorisation.

**Earlier the same day.** A first session A was started and **a machine freeze interrupted it**: by the rule
above it is **void**, its whole record is empty — the power loss took the contents — and nothing of
it is usable (F-057). The saves it had moved aside are **intact and stay in their set-aside folder**,
on the owner's instruction. The previous boot's logs were examined read-only and **do not say why the
machine froze**: the journal stops twenty seconds before the run began. A new session A waits on the
owner's word, and it is a **new session**, not a retry.

## 5. Trial 3 — the World Cup competition

**Question.** Does the competition mode start, hold its state between matches, and come back after a
restart? Upstream's own README says *"Not every game mode has been played through end to end
yet"*, so **a failure here is not known to be the Linux port's**: there is no reference run on
Windows to compare with, and the record must not assign the blame.

| Phase | The owner |
|---|---|
| `setup` | enters the World Cup competition, picks a team, reaches the group stage |
| `match1` | plays the first group match to the end — or simulates it, and says which |
| `hub` | returns to the competition's own screens; reads the group table |
| `quit` | saves if the game offers to, and quits through the menu |
| `resume` | starts again and resumes the competition |

| The log can establish | Only the owner can say |
|---|---|
| the same as Trial 1 for the match | the group table shows the result just played |
| that no new class of error appears on entering or leaving the competition's screens | the competition resumes where it stopped, with the same team, the same table |
| the save listing before `quit` and after it | the calendar, the squad screens and the draw are drawn and readable |

**Amended 2026-12-11 by the owner** (F-064): *"Essai 3 : vérifier le fonctionnement du mode Coupe du
monde, les résultats, le classement, la progression et la conservation de cette progression après
redémarrage."* Five things, each judged on its own line, and **the fifth is the one Trial 2 makes
worth watching**:

| | What is verified | Who can say it |
|---|---|---|
| 1 | **the mode works**: the competition starts, a team is picked, the group stage is reached, its screens are drawn and readable | the owner |
| 2 | **the result**: the score of the match played is the score the competition records | the owner, reading the game |
| 3 | **the standings**: the group table reflects that result — the right teams, the right points | the owner |
| 4 | **the progression**: the competition advances — the next match is the right one, against the right opponent | the owner |
| 5 | **the progression survives a restart**: after a deliberate close and a fresh start, the competition resumes with the same team, the same table, the same place in the calendar | the owner **and** the listings |

**Why the fifth is the one to watch.** Trial 2 established that a save is written at profile creation
and found again (`0008`'s path works), **and** that a setting changed in session is **not** written
(`BUG-005`). A competition's progression is state written *during* play, not at profile creation.
**So this trial asks of competition state the question `BUG-005` answered for settings**, and the two
answers may differ. The listings say whether anything was written; the owner says whether the game
found it.

| What the listings establish, without the owner | |
|---|---|
| before `quit`, after `quit`, and after `resume` | the saves folder each time: what appeared, what changed size or mtime, what disappeared |
| the save device | every mount and unmount, with its time — a **second** mount was the signature of the write in session A |
| **`BUG-004`** | every `rmcsave:` line and its order against the registration. **This is the first trial that writes inside a competition**, so it is the first that can show a consequence of that error where none has been seen yet |

**Two sessions, both ended by a deliberate window close** (§4 as amended). Nothing is modified before
the state has been observed, as in session C.

Budget: proposed 60 minutes over the two sessions. **One group match is the trial.** Playing the
competition through to the final is a separate decision, and a long one.

## 6. Trial 4 — several matches in one session

**Question.** Does anything degrade with time in one process? This is the shape the third port
documented on its own renderer — *identical state, geometry absent, cumulative across a session*
(F-018) — and the reason patch 0010 exists. Nothing has shown that this game has that failure on
this build; this trial is where it would appear if it did.

| | |
|---|---|
| The owner | three matches, back to back, **without quitting**; different teams or stadiums if they wish, said out loud |
| Phase files | `kickoff1`, `fulltime1`, `kickoff2`, `fulltime2`, `kickoff3`, `fulltime3` |
| Budget | proposed 100 minutes; shorter halves are the owner's choice and are recorded |

| The log can establish | Only the owner can say |
|---|---|
| frame rate per match, the three side by side | the scoreboard, the radar and the other overlays are still drawn in matches 2 and 3 |
| memory of the scope at each `fulltime` (§9) — the three figures, and whether they climb | players and pitch look in match 3 as they did in match 1 |
| whether any error or warning class appears only from match 2 on | nothing has gone missing, dimmed or stopped animating |

**A clean result does not show that 0010 was needed**, and a degraded one does not show that it
failed: no run without it exists to compare with (F-034).

### The watch on `BUG-007`, and the thresholds that stop this trial — **approved with amendments**

**Proposed 2026-12-11 and approved the same day by the owner, with amendments** (F-066, F-067):
*"Je valide les seuils proposés pour l'essai 4 avec les amendements suivants."* The five thresholds
stand; what the owner added is below, and the whole is **in force for Trial 4**, which is still not
run before a launch word of theirs.

**The owner's amendments, all implemented and exercised:**

| | |
|---|---|
| **`MemAvailable`** | a sixth threshold: **warn under 6 GiB, immediate interruption under 3 GiB** |
| **the +400 MiB step between two fulltimes** | **a warn asking for more measurement, never a conclusion of a leak.** The instrument prints exactly that, and the warn names what it asks for: the next fulltime figure, the shape of the curve, and the owner on whether anything looked different |
| **swap** | measured too — the machine's `SwapFree`/`SwapTotal` and the process's own `VmSwap`, with a warn the moment the game has any of its own |
| **the log read incrementally** | only the bytes appended since the previous measurement are scanned. **The file is never re-read whole** — which is what the old 30-second block did, and it is gone |
| **the watch's own cost measured** | per-measurement wall time, its mean and its worst, the shell's and its children's CPU, and the final byte offset reached, all written to `watch-overhead.txt` |

**The interruption arrangement, as the owner set it:**

1. **any interrupt threshold** asks for a **deliberate close** of the window;
2. **no close after 15 seconds** → the scope is **stopped automatically**;
3. **the critical thresholds** — free disk, and `MemAvailable` — **stop the scope at once**, without
   asking and without waiting;
4. **a deliberate close and an automatic interruption are told apart explicitly**, in the record and
   in the verdict;
5. **an interruption voids the verifications that need a normal close, and the technical observations
   gathered stay usable** — the owner's ruling, and the verdict template says so in those terms;
6. **no automatic relaunch**, ever.

**Why this trial needs it.** Trial 4 keeps one process alive across three matches. If `BUG-007`
appears as it did in Trial 3 — about 110 000 violations a second and 14 MiB of log a second — then an
hour of Trial 4 would write **some 50 GiB** and the owner would be judging a game crawling under its
own error handling. The watch exists so that the trial **stops and is documented** rather than
running to the end of the disk.

**The figures the campaign has measured**, which is where the thresholds come from:

| | Outside the storm | In the storm (Trial 3, session 2) |
|---|---|---|
| access violations | **0**, in every session since Trial 0 | ~110 000 per second |
| log growth | 0.045 MiB/s (Trial 1), 0.17 MiB/s (Trial 3 s1) | **14 MiB/s**, to 6.4 GiB in 441 s |
| the process's own memory, `VmRSS` | 542 → 1 030 MiB at the highest | 542 → 787 MiB — *unremarkable* |
| the scope's `memory.current` | 653 → 1 084 MiB | 6 566 MiB, **the log's page cache included** |
| free disk | 1.2 TiB | unchanged |
| machine memory | 30 GiB total | — |

**The thresholds proposed**, two levels, measured every 2 seconds:

| | **Warn** — reported at once, the trial continues unless the owner says otherwise | **Interrupt** — the session ends and is documented as interrupted |
|---|---|---|
| **1. access violations** | **any occurrence at all**: the baseline is zero, so one line is already news | **≥ 1 000 per second, sustained 10 seconds** — which separates a stray violation from a storm |
| **2. log growth** | **≥ 2 MiB/s over 30 seconds** — ten times the busiest healthy session | **the log reaches 2 GiB**, or **≥ 10 MiB/s over 60 seconds** |
| **3. the process's own memory** (`VmRSS`) | **≥ 1 500 MiB** — half again the campaign's highest | **≥ 2 500 MiB**, or **+400 MiB between two consecutive `fulltime` marks**, which is the progressive degradation this trial is for |
| **4. the scope's memory** (`memory.current`) | **≥ 8 GiB** | **≥ 16 GiB** — half the machine's 30 GiB, so the machine is never pushed into swap by a trial |
| **5. free disk** | **< 300 GiB** | **< 100 GiB** |

**The arrangement, when a threshold is crossed:**

1. **a warn**: the instrument writes the line to the run folder and prints it; the assistant reports
   it to the owner **at once**; the trial **continues** — it is the owner's to stop;
2. **an interrupt**: the instrument writes `INTERRUPTION` with the figure that crossed and its time,
   and **asks the owner to close the window**. It does **not** kill the game: a killed process was
   never asked to save (§4), and the owner's deliberate close is what the protocol wants;
3. **one backstop, and only one**: free disk below its interrupt threshold. There the instrument
   **stops the scope itself**, because a full disk harms more than a trial. That stop is written as
   `INTERRUPTED (disk backstop)` and is **explicitly not a verdict**;
4. in every case the session is **interrupted, not failed**; **nothing is relaunched automatically**
   (§0, rule 4); the log is archived losslessly and verified as Trial 3's was; and **what follows goes
   to the owner**.

**What the watch will not do**, on the owner's instruction: it will **not** quiet the violations by
changing the log level, and it will **not** touch the competition save. Both are what the trial
measures.

**Validated 2026-12-11 in 51 checks, 0 failures** (F-067, F-068), with the owner's reserves R-19 to
R-21 treated: elapsed time and CPU reported apart and the share computed correctly; a process
disappearing during the grace **not** counted as a deliberate close unless the title's own log
confirms it; and the **critical thresholds watched throughout the grace**. The log-growth windows
were verified **on the real 30 and 60 seconds**, with the rate scaled down rather than the machine
saturated. **R-22** — the end-of-session detection, its fault-injection cases, and the **identity**
of the process rather than its PID alone — was recorded and treated **after** the trial that was
already running, by the owner's choice.

**R-22 is treated** (F-070): `validate_trial4_r22.sh`, **33 checks, 0 failures**, and the 51 earlier
checks re-run against the modified instrument — **84 in all**. A stub `systemctl` first on `PATH`,
switchable while a session runs, injects a transient negative answer, a temporary D-Bus outage and a
permanent one; **nothing of the machine's systemd or D-Bus is touched**, and that was verified after.
The process's **identity** is now its start time from `/proc/PID/stat`, read once and compared at
every check, so a reused number does not pass for the game and is never signalled. Two real defects
came out of it: the grace loop read a `systemctl` failure as the process going away, and the automatic
stop was a **no-op exactly when systemd was unavailable** — there is now a `SIGTERM`/`SIGKILL`
fallback. **R-22 had no incidence on Trial 4**, examined rather than assumed (F-070).

**Amended 2026-12-11 by the owner** (F-064): *"Essai 4 : vérifier l'enchaînement de plusieurs matchs
et l'absence de dégradation progressive."* So the trial has **two** questions and they are judged
apart: **(a)** that the matches follow one another at all — each starts, plays and ends without the
process dying or a match refusing to begin — and **(b)** that **nothing degrades progressively**,
which is a comparison of match 3 against match 1, not an impression of match 3 alone. The owner is
asked for each overlay and each class of thing they looked at **in both**, and the figures — frame
rate per match, memory at each `fulltime` — are set side by side rather than averaged. `BUG-001`
being known to **vary between runs** (F-061), a difference between match 1 and match 3 inside one
process is not read as the same kind of variation without the owner saying so.

### Result — run 2026-12-11, **COMPLETE SUCCESS on both questions** (F-069)

Session `trial3s4-20261211T172058Z`, 18:20:58 → 19:40:21 +0100, **4 763 s** of the 100-minute budget,
closed **deliberately** — the title's own log, `Window closing, shutting down...` at 19:40:19.612 and
a hard exit 201 ms later.

| | |
|---|---|
| **(a)** the matches followed one another | **validated by the owner**: *"Les 3 matches ont démarré et se sont finis sans aucun problème."* |
| **(b)** nothing degraded progressively | **validated by the owner**: *"Les graphismes étaient strictement identiques sans ralentissement ou autre."* |
| the six thresholds | **not one warn fired.** 0 access violations; log 101 KiB/s peak against a 2 MiB/s warn; `VmRSS` 1 141 MiB against 1 500; **+11 MiB between the two fulltimes** against a 400 MiB warn; scope 2 218 MiB against 8 192; `MemAvailable` 27 GiB against 6; free disk 1 189 GiB against 300; swap 0 |
| `BUG-007` | **0 occurrences**, counted incrementally over 208 MiB of log. **Stays open** on the owner's ruling |
| `BUG-004` | one error, 119 ms before the first of three registrations — a fifth occurrence in nine runs, same ordering |
| what the session turned up | **a settings file written although the owner invoked no save** — the previous one deleted, same size, different content, at the third mount, 6 s before the end of match 2. Recorded in `BUG-005`, no cause attributed |

**Two phase boundaries do not exist.** `kickoff1` and `fulltime1` were never announced and **no time
was invented for them**, the owner's instruction being literal on that. So the per-match figures
cannot be cut for match 1, and **the comparison question (b) asks for could not be computed at all** —
which is why (b) rests on the owner's answer, as this section always said it must.

**A measured difference is kept beside that answer and not over it**: between the two matches that do
have bounds, the longest unbroken run below 28 fps went from 61 s in match 2 to **214 s** in match 3,
with no frameless second in either and a *higher* median in match 3. These are **presentation
requests, not images displayed** (§9), the owner saw no slowdown, and nothing is concluded. The
figures go to Trial 7, whose criteria reach the owner before it runs.

## 7. Trial 5 — sound and commentary

**Question.** Is everything that should be heard, heard, in time with what is seen?

The first match's log showed the audio path alive — XMA handlers registered, an audio client
registered, the worker dispatching (F-028). **That is plumbing, not sound.** A log cannot tell
commentary from silence.

| The owner listens for | In |
|---|---|
| menu music | the menus |
| crowd, and its reaction to play | a match |
| ball, whistle, post | a match |
| **commentary**: present, intelligible, about what is happening, in the expected language | a match |
| timing: sound with the event, not before or after | a goal, a whistle |
| crackle, dropouts, a loop that does not end, sound that carries on after quitting | all of it |
| the game's own volume settings doing what they say | the settings menu |

| The log can establish | Only the owner can say |
|---|---|
| which audio backend was opened, if the log names it | everything in the table above |
| errors and warnings whose message names audio or XMA, counted | |

Budget: 20 minutes. It can be folded into Trial 1 if the owner prefers; it is separate here so that
*"I was watching, not listening"* is not the answer.

**State and standing instruction, 2026-12-11** (F-064): *"Essai 5 : conserver le résultat défavorable
déjà documenté. Prévoir sa revalidation après LOT-05C."* This trial was **folded into Trial 1 at the
owner's choice** and its result is **unfavourable and stands as documented** (F-052): the menus' music
*"présente et correcte"*, the commentary *"présent, intelligible dans la bonne langue"*, and the crowd,
the reactions, the ball and the whistle *"présents, défectueux"*, with the crackle that is now
`BUG-001`. **It is not run again now**, and it is **not** counted among the trials that remain: it is
counted as **not passed**. Its **revalidation is scheduled after LOT-05C**, when there is something to
revalidate against — and `BUG-001`'s known variation between runs (F-061) is why that revalidation
will need more than one session to mean anything.

> **2026-12-24 (F-110)**: the protocol of that revalidation is written, `docs/LOT-05C_PROTOCOL_TRIAL-5_SOUND.md`. Not run;
> the unfavourable result above stands.

## 8. Trial 6 — keyboard and gamepad

**Question.** Does every control do what the table says, on both devices?

**Amended 2026-12-11 by the owner** (F-064, then F-071): *"Essai 6 : vérifier séparément le clavier et
la manette, avec les correspondances de touches effectives"*, and then six points to verify, one
constraint, and one thing the trial must settle:

| The owner's six points | Where it is verified below |
|---|---|
| the **effective mappings** of the keyboard's keys | §8.1 read out before the trial, §8.3 pressed one by one |
| the **configuration of the commands** | §8.1 (what holds it) and §8.4 (the settings overlay, read before anything is changed) |
| **the window focus being taken into account** | §8.5, and it applies to **both** devices |
| the keyboard working **independently of the gamepad** | §8.3, pad **unplugged**, and §8.1 on why they are not exclusive |
| the commands **in the menus and during a match** | each session's two halves |
| the **comparative** working of the gamepad | §8.6 |

> **The owner's constraint, and it orders the sessions**: *"Ne modifier aucun paramètre de commande
> avant d'avoir constaté le comportement initial."* So **session 1 runs the configuration exactly as
> it stands**, nothing edited, nothing enabled — and no control parameter is touched until the owner
> has seen what the candidate does untouched and has authorised the change.

> **And what the trial must settle**: *"L'essai 6 devra permettre de confirmer, de préciser ou
> d'écarter BUG-006."* Three outcomes, provided for in §8.7, and the entry is **not** closed by this
> protocol.

**The guard rails are Trial 4's, in their corrected version** (the owner, 2026-12-11): the six
thresholds, the fifteen-second grace, the critical thresholds watched throughout it, the end of
session decided on **systemd inactive AND the process gone by identity**, and the fallback that
signals the process when systemd cannot be asked (F-068, F-070). `trial6.sh` derives from `trial4.sh`
and keeps them; nothing of them is relaxed for a shorter trial.

### 8.1 What was read out BEFORE the trial, in the sources and in the candidate's own files

**Read-only**, on the SDK pinned at `bd833a2` and on the candidate's `userdata/fifawc10.toml`. No file
was modified. This is the *"correspondances effectives"* the owner asked for, and it is **not**
upstream's Windows table.

**First, and it bears on `BUG-006` before a key is ever pressed:**

| Read | Value |
|---|---|
| `mnk_mode` — *"Enable keyboard/mouse controller emulation"* | declared **`false` by default** (`src/input/mnk/mnk_input_driver.cpp:26`) |
| `mnk_passthrough` — raw keystrokes for titles that read a USB keyboard | declared **`false` by default**, and this title reads a pad, not a keyboard |
| what enables the device at all | `IsEnabled()` returns `mnk_mode \|\| mnk_passthrough` (line 359) |
| what the candidate's `fifawc10.toml` sets | **neither key.** The file holds `game_data_root` and the log levels, and nothing of `[input]` |

**So, as the configuration stands, the keyboard's pad emulation is off.** That is a reading of the
sources and of the file, not a measurement, and §8.3 is what tests it. It is also why **no key is
rebound and nothing is enabled before the owner has seen session 1**.

**The effective keyboard mapping**, from the same file's cvar defaults — what the keys are bound to
*when the emulation is on*:

| Pad control | Key(s) in force | Pad control | Key(s) in force |
|---|---|---|---|
| **A** | `;` or `Space` | **Left stick** | `W` `A` `S` `D`, press `F` |
| **B** | `'` or `Backspace` | **Right stick** | arrow keys, press `K` |
| **X** | `L` | **D-pad** | `Shift` + arrow keys |
| **Y** | `P` | **Back** | `Z` or `Tab` |
| **Left trigger** | `Q` or `I` | **Start** | `X` or `Return` |
| **Right trigger** | `E` or `O` | **Guide** | **unbound** |
| **Left shoulder** | `1` | **Right shoulder** | `3` |

Three things about that table, read in the same source and worth knowing before the owner presses
anything:

* **modifier matching is exact.** `Up` stays silent while `Shift` is held, and `Shift+Up` stays silent
  without it — which is how the D-pad shares the arrow keys with the right stick. A bare modifier can
  never fire;
* **two alternatives are a real alternative**, not a chord: `;` *or* `Space` both give A;
* the mapping is **live-editable** — the binds are rebuilt per call from the cvars.

**Compare upstream's own table**, which earlier versions of this section printed as if it were the
candidate's. It is *for Windows*, and it does **not** match:

| Action | Upstream's key | In force here |
|---|---|---|
| Short pass / A | `Space` | `;` **or** `Space` |
| Shoot / B | `Backspace` | `'` **or** `Backspace` |
| Pause / Start | `Enter` | `X` **or** `Return` |
| Back | `Tab` | `Z` **or** `Tab` |
| Player run, finesse | `1` / `3` | left and right **shoulder** (`1`, `3`) |
| Skill moves | arrow keys | the **right stick** (arrow keys) |

**The host's own keys, which are NOT the game's and do NOT go through the emulation:**

| Key | What it does | Why it matters here |
|---|---|---|
| `F2` | the frame-rate counter | **ours**, registered by this port's host (F-028) |
| `F3` | debug overlay | |
| `F4` | **settings overlay** | this is *"la configuration des commandes"*: it lists the binds and lets them be captured |
| `F7` | achievements overlay | |
| `` ` `` | console overlay | |

These are dispatched by `ReXApp::OnKeyDown → rex::ui::ProcessKeyEvent` (`src/ui/rex_app.cpp:522`),
**independently of `mnk_mode` and of the keyboard driver**. That is the discriminator of §8.3.

**The focus, and it is not only the keyboard's business.** The input system is given an *active*
callback that returns **false when the window does not have focus** (`src/ui/rex_app.cpp:251`), and it
gates **the whole input system — the gamepad included**. The keyboard driver does something further:
on losing focus it **clears every held key** and refreshes the bound keystrokes, so a key held when
the window goes away does not stay held. The gamepad driver's own focus handler is empty; its gating
comes from the same `is_active()`. And when an overlay is open **and ImGui wants the mouse**, that
callback returns false too, so the game receives nothing while such an overlay has the pointer.

**Why the two devices are not exclusive.** The keyboard's device registers itself **synthetic**, and a
synthetic device is assigned to **user 0 — player one** (`src/input/device_assignment.cpp`). A real pad
on ordinal 0 lands on player one as well, and the two states are **merged**: buttons OR'd, triggers
and sticks taken at the larger magnitude. So the keyboard does not need the pad unplugged to work —
but §8.3 unplugs it anyway, because *"indépendamment de la manette"* is only observable when nothing
else can be the cause of a movement.

### 8.2 The sessions, and why there are three

| | Device | Configuration | What it establishes |
|---|---|---|---|
| **S1** | keyboard, **pad unplugged** | **untouched**, exactly as it stands | the **initial behaviour** the owner requires to be seen first. Whether the keys reach the process at all |
| **S2** | keyboard, **pad unplugged** | `mnk_mode = true` added, **between** the sessions, **only on the owner's authorisation** | whether the keyboard drives the game once the emulation is on, and whether each key does its own action |
| **S3** | **gamepad**, keyboard present but unused | as S1 — untouched | the **comparative** working of the pad, control by control, in the menus and in a match |

The order is fixed: **S1 before any edit**. If the owner declines the edit, S2 does not happen and the
trial says so; S1 and S3 still stand on their own.

**The initial configuration is backed up, and its exact restoration is verified** (the owner,
2026-12-11): *"Sauvegarder la configuration initiale et vérifier sa restauration exacte avant la
session 3."*

| | |
|---|---|
| when it is taken | **in session 1 only**, the one session whose configuration is the initial one by definition. A backup taken later would record an already-changed file as *initial*, so sessions 2 and 3 **refuse to run** if none exists |
| where it lives | `trials-lot05b/config-initial-trial6/`, **outside the run folders**, with its `sha256` and a `README` saying that restoring it is the owner's act and never the instrument's |
| what session 3 requires | the configuration in place must be **byte for byte** the backup — identical hash **and** `cmp` clean. Not *equivalent*: identical. Session 3 **refuses otherwise**, names both hashes, keeps the difference in `config-diff.txt`, and says where to restore from |
| who restores it | **the owner.** The instrument reads the configuration and never writes it, with or without its seams |
| the backup itself | re-checked against its own hash at every session, so a backup that changed under us is **reported**, not trusted |

> **And the owner's distinction, which the comparative summary has to make** (2026-12-11): *"Si
> l'activation du clavier suffit à le rendre fonctionnel, distinguer un problème de configuration par
> défaut d'un défaut d'implémentation."* So if S2's keyboard works where S1's did not, the record says
> which of the two it is:
>
> | | |
> |---|---|
> | **a default-configuration matter** | the implementation works; `mnk_mode` is simply off by default and this port ships no configuration that turns it on. What is at fault is a **default**, and the remedy is a line in a configuration file — a decision for the owner, not a defect of the code |
> | **an implementation defect** | something answers but wrongly: a key swapped, stuck, needing a second press, a bind that never fires, the D-pad and the stick confusing each other. **Each one is listed on its own**, and these survive S2 regardless of what the default was |
>
> The two are not exclusive — a default matter **and** a defect of some controls can both be true, and
> then both are recorded.

> **`BUG-006` stays open until the comparative summary of the three sessions** (the owner,
> 2026-12-11): *"Maintenir BUG-006 ouvert jusqu'au bilan comparatif des trois sessions."* So S1's
> three-way reading does not close it on its own; the entry is settled once the keyboard's two
> sessions and the gamepad's can be read side by side.

### 8.3 Session 1 and session 2 — the keyboard

**Pad physically unplugged before the game starts**, and the trial records that it is absent.

**In the menus first**, then in a match. For each, pressed one at a time and said out loud:

| What the owner presses | What is expected to happen in S1 (emulation off) | In S2 (emulation on) |
|---|---|---|
| `W` `A` `S` `D` | **nothing** | menu selection / the player moves |
| `Space` then `;` | **nothing** | A — confirm, short pass |
| `Backspace` then `'` | **nothing** | B — back, shoot |
| `L`, `P` | **nothing** | X, Y |
| `Q`/`I`, `E`/`O` | **nothing** | left, right trigger |
| `1`, `3` | **nothing** | left, right shoulder |
| arrow keys, then `Shift`+arrows | **nothing** | right stick, then D-pad |
| `Return` then `X` | **nothing** | Start — pause |
| `Tab` then `Z` | **nothing** | Back |
| `F`, `K` | **nothing** | stick presses |
| **`F4`** | **the settings overlay opens** | the same |
| **`F2`** | **the frame counter appears** | the same |

**That last pair is the point of session 1.** The two readings it separates:

| If, in S1 | Then | `BUG-006` |
|---|---|---|
| `F4` and `F2` **answer** while `W` `A` `S` `D` do nothing | the keyboard **reaches the process**, the window **has focus**, and the keys are simply **not mapped to a pad** — the emulation being off in the configuration | **precised, not a defect**: the observation of Trial 0 is explained by the configuration. The entry is rewritten to say exactly that, and S2 tests the other half |
| **nothing at all** answers, `F4` and `F2` included | the keystrokes are not reaching the title, or not reaching the window | **confirmed**, and it is a defect of the port or of this machine's setup. The entry stays open and LOT-05C takes it |
| `W` `A` `S` `D` **do** drive the game with the emulation off | the reading of §8.1 is wrong and the record says so plainly | **dismissed**, and §8.1 is corrected |

**Session 2** is the same walk with `mnk_mode = true`, and it adds: does **each** key do **its own**
action, is anything **swapped**, **stuck**, or in need of a **second press**, and do the two
alternatives of a bind both work. Only the owner can say any of that.

### 8.4 The configuration of the commands — read before it is changed

`F4` opens the settings overlay. **In session 1 it is opened and only read**, and what is read is
recorded:

* whether the controller keybinds are shown **greyed out** — the overlay greys them when MnK mode is
  disabled, so this is the configuration's state **visible on screen** and a second, independent
  reading of §8.1;
* the bind values the overlay shows beside each control, compared with §8.1's table;
* whether this overlay offers a device choice, and whether it writes to the config file.

**Nothing is rebound through it in session 1**, and nothing at all is rebound in this trial unless the
owner asks: *"Ne modifier aucun paramètre de commande avant d'avoir constaté le comportement
initial."* If the owner later wants a bind changed, it is done **between** sessions, recorded, and the
original value written down first.

### 8.5 The window focus — on both devices

Done **once per device session**, in a match, and announced before and after:

1. the owner clicks another window, or switches workspace, **while holding a direction**;
2. they say what the game did: did the player stop, did the held direction **stick**, did anything move;
3. they come back to the game's window and say whether control returns **at once**, or needs a press
   first.

What §8.1 predicts, and it is a prediction to be tested, not a result: **neither device drives the game
without focus** — the active callback gates them both — and the keyboard, unlike the pad, has its held
keys **cleared**, so nothing should stay stuck. **If something sticks, that is a finding**, and it is
recorded as its own observation whichever device it happens on.

The overlay case is checked too: with `F4`'s overlay **open**, does the game still take input? §8.1
says it does not while that overlay wants the pointer.

### 8.6 Session 3 — the gamepad, comparatively

The pad has answered since F-050; what this session adds is the **detail and the comparison**.

| Check | Note |
|---|---|
| connected **before** the game starts | upstream asks for this on Windows |
| every face button, both shoulders, both triggers, both sticks and their presses, the D-pad, start and back | **in the menus and in a match**, one at a time, said out loud |
| the triggers as **analogue** — sprint and pace by degree, not on/off | the owner's feel; no log can show it |
| **the same actions as the keyboard's**, control for control | this is the *comparative* part: for each action, does the pad do what the keyboard did (or did not) |
| the focus test of §8.5 | the same walk, on this device |
| unplugged and plugged back **during a match** | **exploratory**: upstream makes no promise here, so a failure is recorded and **not** counted against the port |
| which controller, and how it is connected | recorded; one model is one data point. Trial 4's log named an `Xbox Series X Controller`, `VendorID 0x045E`, `ProductID 0x0B12` |

### 8.7 What the log can establish, what only the owner can, and the verdicts

| The log can establish | Only the owner can say |
|---|---|
| which input devices were opened, and their identity as SDL names them | that each control does **its** action |
| errors on opening or losing a device | that nothing is swapped, stuck, or needs a second press |
| that the SDL input driver initialised, and whether a controller was connected to a slot | that the triggers are analogue to the feel |
| `GameControllerDB: file 'gamecontrollerdb.txt' does not exist` — a warning every session has shown | what happened on screen when focus left and came back |

**It cannot establish that a key did nothing.** A key that is not bound produces no line at all, so
silence in the log is not evidence either way — which is why §8.3 rests on `F2` and `F4` answering,
and on the owner's word.

**The verdicts, per session and per device**, never merged:

| | |
|---|---|
| **COMPLETE SUCCESS** | every control on that device did its own action, in the menus and in a match, and focus behaved as §8.5 predicts |
| **PARTIAL SUCCESS** | the device drives the game and some controls are wrong, missing, swapped or need a second press. Each one is listed |
| **DIVERGENCE** | the device does not drive the game at all, with the emulation on where it applies |
| **CANNOT CONCLUDE** | the session was interrupted, or a precondition failed, or the owner could not reach the state the check needed |

And `BUG-006` is **confirmed, precised or dismissed** by §8.3's three-way reading, in the owner's
words and with the configuration's state recorded beside them.

Budget: **20 minutes a session**, the owner's to shorten or extend out loud.

### 8.8 Session 1 — run 2026-12-11, and it decided what it was built to decide (F-073)

`trial6s1-20261211T212630Z`, 22:26:30 → 22:29:06 +0100, **156 s**, **deliberate close** at 22:29:04.869
by the title's own log. **15 preconditions and 27 end-of-session checks, 0 failures.** Pad unplugged,
configuration verified **untouched** (hash `f0e20f28…`, the milestone's), and the initial
configuration under guard.

| | |
|---|---|
| the owner's answer | **"F4/F2 répondent, les touches de jeu non"** — **outcome (i)** |
| what it establishes | the keystrokes **reach the process**, the window **has focus**, and the game keys are **not mapped to a pad** |
| `BUG-006` | **PRECISED, and not a defect of the port** — and **kept open** until the three sessions are read together |
| the owner's distinction | leans to a **default-configuration matter**, subject to session 2, which is the only thing that can say whether the implementation works *correctly* once enabled |
| technical | 0 access violations, 2 errors (both the known `ResolvePath(E:\dvdini)`), 34 warnings, **0 mounts of the save device**, **4 save files byte-for-byte identical**, no threshold approached (`VmRSS` 611 MiB peak) |
| the log on input | **nothing**: no input cvar applied, no driver line, no focus line — consistent with a driver never enabled, and **unable to say more**, since an unbound key produces no line |

**Not done, and recorded as not done:** the **contents** of the `F4` overlay — the owner: *"Je ne l'ai
pas regardé en détail"* — so that it **opens** is established and the greying, the bind values and any
device choice are **not**. Carried to session 2, where those lines must show **not** greyed. The
**focus walk** likewise, and it **could not be done**: holding a direction has no effect when no game
key answers.

**No match was reached**, an **expected consequence and not a defect**: without a pad and without the
emulation the menus cannot be navigated.

## 9. Trial 7 — performance and memory

**Question.** How fast, how steadily, and at what cost in memory — as figures fixed in advance.

**Amended 2026-12-11 by the owner** (F-064): *"Essai 7 : soumettre les critères de performance et de
mémoire avant exécution. Distinguer les demandes de présentation des images effectivement
affichées."*

* **the criteria go to the owner before the trial runs**, and are theirs to set: which figures count,
  which thresholds mean pass or fail, and over which segments. Nothing in this section is a threshold
  until they have said so. What exists here is a **proposal**;
* **and the figures must not be called what they are not.** `tools/summarise_present_log.py` counts
  the lines the renderer writes **when the title asks for a swap, before the presenter is asked to
  refresh the output** (read from the pinned SDK, F-075) — *presentation requests*.
  That is **not** the number of images the screen showed: a request may be dropped by the presenter,
  by the compositor or by the display, and the log of this port records none of that. The log also
  holds, in Trial 1 and in every session since, **one line where the renderer declined to present a
  frame** — proof that a request and an image are two different things. So every figure of this trial
  is reported as *frames requested*, never as *frames displayed*, and the one thing that would bridge
  the two — what the owner saw — stays the owner's column.

This trial adds no session of its own if Trials 1 and 4 ran with their instruments on. It is the
reduction of their records.

### Frame rate

**Amended 2026-12-09 (arbitrage 16, F-051).** This section named `FIFAWC10_PERF_LOG=1` and
`tools/summarise_perf_log.py`. That variable writes nothing on a Release build against the pinned
SDK, and the campaign's builds are Release builds. The frame rate is read instead from the game's
own log, which holds one timestamped line for every frame the renderer hands to the presenter:
`tools/summarise_present_log.py` counts them second by second, after the trial, with nothing
rebuilt. Upstream states the game's own pacing as **60 in matches, 30 in menus and cutscenes**, so
the two are never averaged together:

```bash
python3 tools/summarise_present_log.py "$TRIAL/game.log" \
        --segment firsthalf=<kickoff>..<halftime> --segment secondhalf=<secondhalf>..<fulltime>
```

The bounds are times of day on the log's clock; since F-050 they are the times at which the owner's
word for each phase was received.

| Figure, per match segment | Why this one |
|---|---|
| median fps | the rate that was typical |
| 5th and 1st percentile | the lows, which a mean hides |
| share of seconds under 55 fps, and the longest run of them | whether dips are scattered or a stall |
| seconds with no frame, and the longest interval between two frames | a stall is a second of zero, and the interval says how long the longest one was |
| ~~median and maximum draws per second~~ | **not available** (F-051): a rate is read here without its load, and that is said with every figure |

**No pass mark is set here.** Whether a given low is acceptable is the owner's judgement at the
screen, and the figures are there to make that judgement repeatable, not to replace it. What the
figures can do alone is compare: match 3 against match 1, and later any build against this one.

Three things to record with every figure, because each changes it: whether the shader cache was
**cold** (a new candidate starts with none, so the first match pays for compilation and the second
does not), the render resolution, and `vsync`.

### Memory

**Read with this distinction from 2026-12-11** (F-065). The figure this campaign has been recording is
the scope's `memory.current`, and **a control group's `memory.current` includes the page cache of the
files the process writes**. In Trial 3's second session the log grew at ~14 MiB/s and that figure rose
in step with it — 877 MiB at 30 s to 6 566 MiB at 420 s — while the process's own resident memory,
`VmRSS`, went 542 → 787 MiB. **The two must be reported apart**: `memory.current` is what the scope
held, cache included; `VmRSS` is what the game itself held. A claim about the game rests on the
second.

| Figure | Source |
|---|---|
| peak memory of the game's scope over the trial | the scope's control group (`memory.peak`) |
| memory of the scope at each phase file | `memory.current`, sampled |
| resident size of the process at the same moments | `/proc/<pid>/status` |

GPU memory is **not** measured: there is no vendor-neutral way to read it that has been tried here.

The instrument is the one thing in this section that has **not** been written and tested in this
repository — it depends on how the owner's machine runs the scope — so it is the first item of the
dry run P5, and until it has passed that dry run no memory figure is to be reported.

### 9.1 The criteria, submitted for approval 2026-12-11 (F-071)

**Nothing below is in force.** The owner's instruction is that the criteria reach them *before*
execution — *"Préparer ensuite l'essai 7, avec des critères de performance soumis à mon
approbation"* — so this is a submission, and each item is numbered to be approved, amended or
struck one by one.

**C1 — what is reduced, and no new session is asked for.** Trial 7 is the reduction of records that
already exist, with their instruments on:

| Record | What it offers | What it lacks |
|---|---|---|
| Trial 1 (F-052) | one full match, bounded | — |
| Trial 3, session 1 | one full match inside the competition | — |
| Trial 3, session 2 | the `BUG-007` storm: ~95 000 violations a second, the game *"très très lent"* | it is an **outlier** and is reported **apart**, never merged into a figure |
| Trial 4 (F-069) | **matches 2 and 3**, bounded | **match 1 has no bounds** and is not reconstructed |
| the ten-patch control (F-055) | the first minutes of play without patch 0011 | not a full match; comparable on nothing but itself |
| Trial 6, sessions 1–3 | **menu** segments, once it has run | matches only if the owner plays one |

**C2 — segmentation.** Only bounds the owner announced, their times being those at which their word
arrived. **No bound is invented or back-dated**, and a segment that has none is reported as having
none. Menus and matches are **never averaged together**: upstream states 60 in matches and 30 in
menus and cutscenes, so a menu figure and a match figure are two columns.

**C3 — the figures, per segment.** Median, 5th and 1st percentile, share of seconds below 55 and
below 28, the longest unbroken run below 28, seconds with **no** frame, the longest interval between
two frames, and the count of requests. Each labelled **frames requested, not frames displayed**.

**C4 — SETTLED by the owner, 2026-12-11: option (c)** — *"Je retiens l'option C pour le critère C4"*,
with five precisions, each of which is now a rule of this trial.

The choice mattered because Trial 4 measured, on its two bounded matches:

| | match 2 | match 3 |
|---|---|---|
| median | 56.0 | **58.0** |
| share below 28 fps | 22.5 % | **36.8 %** |
| longest run below 28 fps | 61 s | **214 s** |
| frameless seconds | 0 | 0 |

while the owner, who watched all three, answered *"les graphismes étaient strictement identiques sans
ralentissement ou autre"*. A pass mark on those figures would have failed that session. **So the pass
marks are set only on what a request-counter can carry:**

| | |
|---|---|
| **descriptive, no pass mark** | median, the percentiles, and the **proportions below each fps threshold**. They compare runs with each other and rank nothing against a standard |
| **anomalies to qualify** | **a second with no presentation request**, and **an interval above 500 ms** between two of them — *"anomalies à qualifier pendant les phases de jeu actif"* |
| **where they count** | **during active play only.** An interval of a second while a match loads is not the same event as one with the ball in play, and the trial does not pretend otherwise |

**C4a — the three kinds of moment are told apart** (*"Distinguer les chargements, les transitions et
les phases de jeu"*). Every segment is labelled, and a figure is never carried across a boundary:

| | What it is | How it is bounded | What it is judged on |
|---|---|---|---|
| **loading** | the title working, not showing play: start-up, entering a competition, the walk into a match | the owner's word, and the log's own start-up lines where they exist | **nothing**. Figures are recorded and no anomaly is raised from them |
| **transition** | menus, replays, cutscenes, half-time, the end-of-match screens | the owner's word | **descriptive.** Upstream states 30 fps here, so these figures never mix with a match's |
| **active play** | the ball in play, between a kick-off and a whistle | the owner's word, and only theirs | **the two anomaly criteria above apply here, and only here** |

Where a boundary was never announced, the segment **has none** and its figures are reported as
unsegmented — as Trial 4's match 1 is, and stays.

**C4b — presentation requests are never called images displayed** (*"Ne pas assimiler les demandes de
présentation aux images effectivement affichées"*). Every figure of this trial carries the label.

**And the gap is now verified in the source, not merely asserted** (static reading of `bd833a2`,
2026-12-11, F-075). The line the tool counts —
`XELOG_GPU PRESENT: swap_texture_view=… packet_size=…`, matched by `tools/summarise_present_log.py` —
is emitted in `VulkanCommandProcessor::IssueSwap`
(`src/graphics/vulkan/command_processor.cpp:2398`), which is the **guest asking for a swap**:

| Established by reading | Consequence for the figures |
|---|---|
| it is logged **once per guest swap command** | the count is a count of **requests**, exactly as the label says |
| it is logged **before** `presenter->RefreshGuestOutput(…)` is called | a counted line does not even mean the guest output was refreshed |
| the refresh callback **can return `false`** — `if (!BeginSubmission(true)) return false;` | a request can be counted and then **abandoned inside the presenter**, with no second line to say so |
| the three failure variants — `NO PRESENTER`, `BeginSubmission FAILED`, `swap_texture_view=NULL` — are logged as **errors** and counted apart by the tool | those are requests that **certainly** showed nothing, and they are in no frame-rate figure |

So the distinction the owner required is **structural, not a caution**: between the counted line and
an image on the screen lie the presenter's own refresh, the compositor and the display, and the log of
this port records none of them. Trial 1's single *"declined to present"* line remains the standing
illustration; the reading above is the mechanism.

**C4c — the user's own judgement of smoothness is kept** (*"Conserver l'évaluation utilisateur de la
fluidité"*). It is a **column of the result, not a footnote**: for every segment the record carries the
owner's words beside the figures, and where the two disagree **both are reported and neither is
corrected by the other** — exactly as Trial 4's match 3 now stands.

**C5 — memory, and the two figures are never merged** (F-065):

| Figure | Source | Proposed criterion |
|---|---|---|
| the **game's own** resident memory | `/proc/<pid>/status` `VmRSS` | **descriptive**, with a reported ceiling of 2 500 MiB — the figure that already interrupts a trial |
| the step between two `fulltime`s | the same, at the owner's bounds | above **400 MiB**, a **warn asking for more measurement** and *not* a leak — the owner's own amendment (F-067), kept as it stands |
| the shape over a session | `watch.tsv` | **no monotonic rise** across three matches. Trial 4: 1 110 → 1 130 → 1 141 MiB, flat after an early climb |
| the **scope's** memory | the control group, `memory.peak` | reported **apart and labelled** *page cache included*. It is not a figure about the game |

**C6 — recorded beside every figure, because each changes it**: whether the shader cache was **cold**
or warm, the render resolution, `vsync`, that the build is the eleven-patch candidate, and that route
A was in force. A figure without these is not comparable with another.

**C7 — what Trial 7 does not measure, and will say so**: **GPU memory** (no vendor-neutral reading has
been tried here) and **images actually displayed** (no log of this port records them).

**C8 — no session of its own** unless the owner wants one. **Corrected 2026-12-11** (F-075): this
criterion said that *no record has bounded a menu segment*, and that was **wrong**. Trial 1 bounded
one — its `menu` phase at 11:55:59 to `stop-on-owner-word` at 11:58:07, **128 s** — and the inventory
of §9.2 lists it. So Trial 7 has a menu segment to put beside its match segments without any new
session, and what a new session would add is a **second** one, for comparison rather than for
existence.

**C9 — the memory measurements stay separate and the guard rails stay as they are** (the owner,
2026-12-11: *"Maintenir les mesures mémoire séparées et les garde-fous existants"*). `VmRSS` and the
scope's `memory.current` are never merged into one figure and never into one sentence; the six
thresholds, the grace, the identity check and the systemd-free fallback (F-068, F-070) are untouched
by this trial.

> **The full protocol of Trial 7 comes after Trial 6** (the owner, 2026-12-11: *"Soumettre le
> protocole complet de l'essai 7 après l'essai 6"*). What stands above is the **criteria**, C1 to C9,
> approved with C4 settled as option (c). §9.2 below is the protocol **prepared** on them during the
> night of 2026-12-11 and **not submitted**: it is complete except where it depends on Trial 6's
> sessions 2 and 3, and those places say so.

### 9.2 The protocol, prepared 2026-12-11 and NOT submitted (F-075)

**Trial 7 runs no game.** It is a reduction of records already kept, so it can be written and checked
in full before it is ever executed, and executed without the owner present.

#### 9.2.1 The inventory of segments that exist, read from the records

Every bound below is an owner-announced phase file, with the file's own time; **nothing is
reconstructed**, and a record with no bound appears here as having none.

| Record | Loading | Transition | Active play | Menu |
|---|---|---|---|---|
| **Trial 1** (F-052) | start 11:34:19 → `kickoff` 11:42:49, **510 s** — and **not separable** from the menus inside it, so it is one *loading-and-menus* segment | `fulltime` 11:54:48 → `menu` 11:55:59, **71 s** (the end-of-match screens) | **`kickoff` → `fulltime`, 719 s** | **`menu` 11:55:59 → `stop-on-owner-word` 11:58:07, 128 s** |
| **the ten-patch control** (F-055) | start 14:15:07 → `kickoff` 14:18:38, **211 s** | — | **unbounded**: no `fulltime` was announced, so the match has a start and no end | — |
| **Trial 3, session 1** (F-065) | — | — | **no bounds at all** | — |
| **Trial 3, session 2** (F-065) | — | — | **no bounds**, and it is the `BUG-007` **outlier**, reported apart by C1 | — |
| **Trial 4** (F-069) | — | `fulltime2` → `kickoff3`, **28 s** | **match 2, 810 s**; **match 3, 1 019 s**; **match 1 unbounded** and not reconstructed | — |
| **Trial 6, session 1** (F-073) | the whole 156 s is menus and start-up with **no internal bound** | — | **none**: no match was reached | **unbounded within the session** |
| Trial 6, sessions **2 and 3** | — | — | **to come**, if the owner authorises them | **to come** |

**So the figures Trial 7 can produce today**: four bounded active-play segments (Trial 1, Trial 4's
two, and the control's unbounded start), one bounded menu segment, two bounded transitions, and two
loading segments. **What waits for Trial 6**: a second menu segment and, if a match is played there,
a keyboard-and-pad comparison of the same figures.

#### 9.2.2 The commands, and they are the only ones

```bash
# one invocation per record, segments named and bounded by the phase files of that record
python3 tools/summarise_present_log.py "<run>/logs/<log>" \
        --segment loading=<start>..<kickoff> \
        --segment play=<kickoff>..<fulltime> \
        --segment transition=<fulltime>..<menu> \
        --segment menu=<menu>..<stop>
```

Trial 3's session 2 is read from its **verified `zstd` archive**, decompressed to a temporary file and
the temporary file removed afterwards; its 6.5 GiB are never unpacked into a trial folder, and its
hash is checked against the manifest before it is read (F-066).

Memory needs no tool: `watch.tsv`, `rss-at-fulltime.txt` and `memory.txt` already hold the figures,
and C5 and C9 forbid merging them.

#### 9.2.3 The tables the trial fills, and nothing else

| Table | Rows | Columns |
|---|---|---|
| **T1 — active play** | one per bounded play segment | median, p5, p1, share < 55, share < 28, longest run < 28, **frameless seconds**, **longest interval**, requests counted, and **the owner's words for that segment** |
| **T2 — transitions and menus** | one per bounded segment | the same figures, **descriptive only**, never averaged with T1 |
| **T3 — loading** | one per segment | duration and requests counted. **No anomaly is raised from it** (C4a) |
| **T4 — anomalies** | one per frameless second and per interval above 500 ms **in an active-play segment only** | the moment, the length, the segment, and what the owner said of that moment if anything |
| **T5 — memory** | one per record | `VmRSS` peak, the step between consecutive `fulltime`s, the shape (rising or flat), and **apart and labelled** the scope's `memory.peak` with *page cache included* |
| **T6 — conditions** | one per record | shader cache cold or warm, resolution, `vsync`, the eleven-patch candidate, route A (C6) |

**Every figure in T1 to T4 is labelled *frames requested*.** The verified reason is in C4b.

#### 9.2.4 What the trial will not do

No pass mark outside T4's two criteria; no averaging across segment kinds; no GPU memory; no claim
about images displayed; **no new session** unless the owner asks; and **no figure from an unbounded
segment presented as if it were bounded** — Trial 4's match 1 and Trial 3's two sessions are reported
as having no bounds, which is what C2 requires.

#### 9.2.5 What is still missing before it can be submitted

| | |
|---|---|
| **Trial 6's sessions 2 and 3** | the owner's two authorisations, and then the sessions themselves. §9.2.1's last row is empty until then |
| **the owner's words per segment** | T1's last column. For Trial 4 and Trial 1 they exist in the records; for the control session and Trial 3 they were not given per segment, and those cells will say so rather than be filled from a general impression |
| nothing else | the commands, the tables and the criteria are complete and need no further decision |

### 9.3 R-25 — whether the existing measurements cover Trial 7's requirements

**The reserve** (the owner, 2026-12-12): *"justifier la couverture des exigences de l'essai 7 par les
mesures existantes avant de renoncer à une nouvelle exécution."* So C8's *"no session of its own"* is
**not** taken for granted. Requirement by requirement, against what the records actually hold:

| Requirement | What exists | Covered? |
|---|---|---|
| **C3/C4 — frame figures for active play** | **three bounded match segments**: Trial 1 (719 s), Trial 4 match 2 (810 s) and match 3 (1 019 s), all with their per-second series readable from the logs kept | **yes** |
| **C4a — transitions** | two bounded: Trial 1's end-of-match screens (71 s), Trial 4's inter-match gap (28 s) | **yes** |
| **C4a — menus** | one bounded: Trial 1, 128 s. Trial 6 session 1 is 156 s of menus with **no internal bound** | **yes, by one segment.** A second would make it comparable rather than merely present |
| **C4a — loading** | two: Trial 1 (510 s, menus mixed in and not separable), the control session (211 s) | **yes, with the mixing stated** |
| **C4's anomaly criteria** | computable on every bounded segment, and already computed for Trial 4: **no frameless second, longest interval 80 ms and 53 ms** | **yes** |
| **C1's outlier** | Trial 3 session 2's storm, its log kept as a verified archive | **yes as an outlier** — but it has **no bounds**, so it yields no segmented figure, only totals |
| **C5/C9 — the game's own resident memory** | **`watch.tsv` with `VmRSS` exists for Trial 4 and Trial 6 session 1 only.** Trial 1, Trial 3's two sessions and the control session hold **`memory.txt` alone** — the scope's `peak_bytes`, which C5 states is **not a figure about the game** (page cache included) | **NO.** One full-gameplay record has it, and the others cannot be made to have it: nothing sampled `VmRSS` while they ran, and no log holds it |
| **C6 — the conditions beside every figure** | the shader cache was **not recorded per record**. **The reading first written here was wrong and is corrected** (F-079): it concluded from the files' mtimes that every earlier record ran with no cache file, and an **mtime is the last write, not the first**. What the logs actually show is that **every session restored pipelines from storage** — 140, 145×5, 152, 155×3 — so none was cold. Resolution and `vsync` are in no record either | **NO.** The cache state per record is **not recoverable** after the fact, and the figure that could stand in for it — the pipeline restore count — is in the logs and will be used instead |

**So the honest answer to R-25 is that coverage is partial, and a new execution is not renounced.**

| | |
|---|---|
| **what Trial 7 can produce today, soundly** | every frame-rate figure of C3 and C4, on three match segments, one menu, two transitions and two loading segments, with the anomaly criteria applied to active play only — and **Trial 4's memory**, which is the one record that has it |
| **what it cannot** | a memory figure for Trial 1, Trial 3 or the control session; a per-record statement of the shader-cache state; any comparison of two menu segments |
| **what a new session would add, and it is the only way to add it** | one session of about 25 minutes with the Trial 4/6 watch running and **bounds announced out loud** — start, a menu, a kick-off, a full-time, a second menu — which would give `VmRSS` at each bound, a second bounded menu segment, and a **recorded** cache state. It needs no new instrument: `trial4.sh`'s watch and `trial6.sh`'s preconditions already do it |
| **what the record will say if the owner declines it** | exactly the two "NO" rows above, in the result itself: the memory requirement is met for one record and **stated as unmet for the others**, and C6's conditions are **stated as not recorded** rather than inferred. No figure will be presented as covering what it does not |

**The decision is the owner's**, and Trial 7 can be run either way: with the gap stated, or with one
session that closes it.

### 9.4 The complementary session — prepared 2026-12-12, **not started**, awaiting authorisation

**Retained by the owner, 2026-12-12** (F-077): *"Je retiens la session complémentaire de 25 minutes
pour compléter les mesures de performance et de mémoire"*, and *"Préparer la session complémentaire
avec les bornes annoncées et la consignation des conditions d'exécution."*

**It exists to close the two gaps §9.3 names, and nothing else.** It adds no question about the game:
every judgement of the campaign is already made or already scheduled.

| What it closes | How |
|---|---|
| **the game's own memory across a full gameplay arc** | the watch samples `VmRSS` every 2 s and writes it at every announced bound, as it did for Trial 4. Trial 1, Trial 3 and the control session can never be given this |
| **a second bounded menu segment** | two menu bounds announced, so the one menu segment of Trial 1 becomes comparable instead of merely present |
| **the execution conditions, recorded rather than inferred** | a conditions block written at the start and again at the end: the shader cache's **file count and hashes**, the resolution the log itself reports, `vsync`, the candidate's identity, route A |

#### The bounds, announced out loud, and they are the point of the session

| Order | Phase file | What the owner says, and when |
|---|---|---|
| 1 | `menu1` | when the main menu is **up and idle** — not while it is still loading |
| 2 | `kickoff` | at the kick-off of a match played normally |
| 3 | `fulltime` | at the final whistle |
| 4 | `menu2` | when they are **back in a menu**, after the end-of-match screens |
| 5 | — | they close the window, **and say that they closed it** (R-23) |

The four bounds give **five** segments, each labelled by C4a's three kinds: `start→menu1` **loading**,
`menu1→kickoff` **menu**, `kickoff→fulltime` **active play**, `fulltime→menu2` **transition**,
`menu2→close` **menu**. **A bound not announced is not invented** (rule 7), and the record will say
which of the five it therefore lacks.

#### The conditions recorded, and where each comes from

| Condition | Source, and it is read not assumed |
|---|---|
| shader cache **cold or warm** | the file count and `sha256` of `userdata/cache/shaders/` **before and after**. **Corrected 2026-12-12** (F-079): this row inferred *cold* versus *warm* from the files' **mtimes**, and that inference is **unsound** — an mtime is the last write, not the first. Every session on record restored pipelines from storage (140 to 155 of them), so **no session was cold** in that sense. The count and hashes are still recorded, and the cold/warm word is now derived from the **count at the start of the session**, not from a date |
| resolution | the log's own `guest_output_size=` and `packet_size=` — `1280x720` in every session read so far |
| `vsync` | declared **`true` by default** in the SDK (`src/graphics/command_processor.cpp:38`) and **not set** by the candidate's configuration, so it is on. Recorded with that provenance |
| the build | the eleven-patch candidate, route A in force, verified by the same preconditions as every trial |
| the configuration | **must be byte-identical to the backup** of §8.2 — this session is not a keyboard session and must not carry `mnk_mode` |

#### What it does not do

No save is written or asked for; no setting is changed; the configuration is **read**; `BUG-007`'s watch
and all six thresholds are in force in their corrected form; the guard rails are Trial 4's as corrected
by F-068, F-070 and F-074. **It answers no question of the campaign** — it supplies two measurements,
and the owner's judgement of smoothness is recorded beside them as C4c requires.

Budget **25 minutes**, the owner's to shorten or extend out loud. **The instrument is `trial7.sh`,
derived from `trial6.sh`, and it is validated against dummies before it is used** — rule 9, and the
validation is submitted with the launch request.

### What this trial cannot say

The frame counter counts frames the application presented. It does not know what was in them.
*Sixty frames a second of a black screen* summarises as a perfect result, which is why this trial is
last and never stands without Trial 1.

## 10. The record of a trial

One private folder per trial, never reused:

| File | Holds |
|---|---|
| the preconditions as checked, with their outcomes | before the start |
| the game's own log, copied after the process has gone | |
| the phase files, with their times | |
| the reductions: perf summary, error and warning counts by message, memory figures | |
| **the owner's statement, verbatim and dated** | |
| the verdict: passed, failed at which phase, or **unjudged** | |

And one line per trial in `docs/DECISIONS.md` when the campaign is reported: the question, the
verdict, the owner's words, and the figures that are not private.

## 11. Order, and what would stop the campaign

**The order as the owner actually set it**, amended 2026-12-11 (F-064) and followed since. The
diagram this section carried until then put Trial 6 after Trial 2 and Trial 5 after Trial 4; neither
is what was run, and it is corrected here rather than left to be read as the plan:

```
P0 ─► P1 rebuild (ten) ─► P2 candidate (eleven) ─► P3–P5 ─► Trial 0 ─► Trial 1 ─► control (§13)
                                                               │                      │
                                                            (gate)                 Trial 2 (A, B, B-bis, C)
                                                                                      │
                                                                                   Trial 3 (2 sessions)
                                                                                      │
                                                                                   Trial 4 ─► Trial 6 (S1, S2, S3)
                                                                                                  │
                                                                                               Trial 7 (reduction)

Trial 5: its unfavourable result of Trial 1 is KEPT, and its revalidation waits for LOT-05C.
Operation 8: after the trials and their summary, with no open anomaly presented as resolved.
```

The order up to Trial 0 is the owner's, of 2026-12-07 (F-041, then F-044 in eight operations): the
ten-patch SDK protected and its hash compared, the confinement and the milestone's integrity
verified, the rebuild of the ten-patch milestone, the eleven-patch candidate, the module-load
trial, then the campaign. The order after Trial 1 is the owner's to change. Two things stop
everything:

- **Trial 0 fails** — the candidate is not usable as it stands (§2);
- **the milestone is found changed**, or no longer matching its own manifest, by any run of the
  rebuild tool — everything stops until it is understood, because the reference is what every
  result is compared with;
- **the machine freezes completely again** — the owner's rule of 2026-12-10, after the freeze that
  voided a session A (F-057): *"En cas de nouveau gel complet de la machine, suspendre la campagne de
  validation et ouvrir une investigation spécifique sur ce blocage."* The campaign is **suspended**,
  not continued with a session run again, and the blockage becomes its own piece of work. The session
  in progress is void by the rule above, and the first thing the investigation reads is what F-057
  read: the previous boot's journal, `/sys/fs/pstore` and the archive of `systemd-pstore`, the GPU,
  memory, storage, USB-C and power lines, and what the window of the freeze does or does not hold.

**If building the eleven-patch SDK fails on the owner's machine** (P2 builds it when it is not in
the store, and its build runs the SDK's tests): the log is read first. If it is the defect of F-042
in isolation — one unexpected failure, an `OpenExisting …` case, nothing else — the same command is
run again **once**, by hand, with the owner (arbitrage 13, F-044). If that fails too, or if the
failure is anything else, nothing is tried a third time and the owner decides.

## 12. What is ready, and what waits

| | State on **2026-12-11**, 23:00 |
|---|---|
| The rebuild tool, with the review's reserves R-12 to R-15 treated | **run on the real milestone four times**, three of them on 2026-12-10 (F-045, F-046, F-048, F-053). R-12 to R-15 were each exercised on real data; **their validation is still the owner's to pronounce, at operation 8** (F-044) |
| P0 to P2: the commands | **run**: operations 1 to 3 on 2026-12-08 and again on 2026-12-10, operation 4 twice, operation 5 once, its criterion met |
| P3 to P5: the candidate's folder, the trial script, the dry run | **done** on 2026-12-08 and extended on 2026-12-09: `portable.txt` and the runtime configuration out of the milestone, a trial script of its own, and the instruments tried against a dummy process before each trial |
| Trials 0 to 7 | **Trial 0 run twice** — not passed, then **passed** with the gamepad (F-049, F-050). **Trial 1 run**, the owner finding the sound and the image defective (F-052). **The control session of §13 run** before any other trial, as arbitrage 17 required (F-055). **Trial 2 run and closed** over four sessions — A, B, B-bis, C — one earlier session A voided by a machine freeze (F-057 to F-064). **Trial 3 run**, two sessions (F-065). **Trial 4 run and judged, COMPLETE SUCCESS on both its questions** (F-069). **Trial 6: session 1 run and judged** (F-073); **session 2 not started** and awaiting two distinct words of the owner's, **session 3 not started**. **Trial 5: not re-run** — its unfavourable result of Trial 1 stands, revalidation after LOT-05C. **Trial 7: criteria approved (C1 to C9, C4 as option (c)), full protocol after Trial 6, no session of its own asked for** |
| The owner's machine | everything above was run there, on the owner's confirmed availability each day, and nothing was ever started without it |
| Operation 8, the submission to the owner's final validation | waits for operations 1 to 7. What is submitted is their record: each verdict whatever it is, the milestone shown untouched, the owner's words for each trial |

**What may be said on 2026-12-11** — and in every case it is the owner who said it: the game starts on
the eleven-patch candidate with neither workaround; the menus respond to the gamepad (*"Oui tout
fonctionne parfaitement"*, F-050); a full match ran to the final whistle and back to the menu (F-052);
a profile and an explicit save are written and read back across a restart (F-061, F-065); the
**competition mode works** — a group match played in full, the result, the standings and the next
opponent all right, and the progression surviving a restart (F-065); **three matches ran back to back
in one process with nothing degrading**, by their own words *"les graphismes étaient strictement
identiques sans ralentissement ou autre"* (F-069); and the keyboard **reaches the title**, nothing
being mapped to it as the configuration ships (F-073).

**What may not be said**: that the candidate is good enough. The same owner found the sound and the
image defective in Trial 1, and §13 established that **all three defects are there without patch
0011** — they are limits of the port as it stands (F-055), which says the patch **did not introduce
them** and not that it leaves them unchanged (R-38). **Seven anomalies are open**, one of them
critical (`BUG-007`), a settings change made in session is still not persisted (`BUG-005`), and the
keyboard has not yet been tried with its emulation on. Operation 8 **will not present any of that as
resolved**.

## 13. The control session on the pristine ten-patch rebuild

**Decided by the owner on 2026-12-10**, answering arbitrage 17 (F-052, F-053). It is not a trial of
the campaign and it judges nothing of the candidate's own behaviour: it asks one question about the
three defects Trial 1 found.

**Question.** Does the pristine ten-patch rebuild of operation 4 show the crackle, the confetti in
front of everything, and the haze or the blur?

**Why this build.** It differs from the candidate **by patch 0011 and by nothing else**: the same
commit, the same two modules, the same configuration, and generated code measured `IDENTICAL` file
for file (F-048), one bookkeeping file apart. So the answer attributes the defects or clears patch
0011 of them, which no other available build can do on its own.

| | |
|---|---|
| What is run | a **copy** of the rebuild's three binaries and its configuration, in a new private folder of its own, with its own saves, cache and logs |
| What is not touched | **the control rebuild itself** and the tree the milestone was built in — both are read, neither is written. The milestone is not run at all (§0, rule 1). **Nothing of route A goes near the candidate** |
| How it starts | **with route A**, because the ten-patch SDK loads the module no other way: a link under the bare name beside the executable, and `LD_LIBRARY_PATH` set through `systemd-run --setenv`, for the game process only (F-029). This is how the milestone was started on 2026-12-07 |
| The owner | starts on their word, goes from the menu into a match, watches the scenes before the kick-off and the first minutes of play, says of each of the three defects whether it is there, and stops |
| Budget | 20 minutes, stop included |

| The log must show | The log must not show |
|---|---|
| the module registered — through route A here, so the line is expected and is not the point | `Failed to load shared library for module` |
| `unclipped draws on CPU=true, invalid fetch constants=true`, read from the app's own line | an access violation; an invalid indirect call |

**Only the owner can say** whether each defect is there. A log cannot see a grey haze, and no
screenshot is read (§0, rule 2).

**The three defects are judged one at a time** (reserve R-17, the owner, 2026-12-10). There is no
single verdict for the session: the record holds one line per defect, in the owner's own words,
and `verdict.txt` has a row for each. A mixed result is an ordinary outcome, not a surprise:

| Defect | On the candidate (Trial 1) | On the control | What may be said of that defect |
|---|---|---|---|
| the crackle as soon as 3D arrives | the owner's words | the owner's words | — |
| the confetti in front of everything | the owner's words | the owner's words | — |
| the haze or the blur on the coaches, the corners, some spectators and the replays | the owner's words | the owner's words | — |

and for each defect, on its own:

| | |
|---|---|
| there on the candidate **and** on the control | **it is not patch 0011's.** A limit of the Linux port as it stands. This one no longer bears on the campaign's continuation. *(R-38, at the end of this section, bounds what this pre-declared reading may be taken to mean)* |
| there on the candidate, **not** on the control | **a regression suspected of patch 0011** — suspected, not demonstrated (R-16, R-17). The two runs differ in more than 0011, and what those differences are is listed above. Demonstrating it would take a session that varies one of them at a time, and that is not opened here |
| there on neither | nothing to attribute. A defect the owner saw once and does not see again is recorded as that, with both observations |
| **mixed across the three** | the expected case as much as any other. Each defect carries its own line, and the campaign's continuation is put to the owner with the split in hand — it is not decided by a majority of the three |

**No defect is attributed to patch 0011 by this session alone** (R-16). What the session can give
is one of the four rows above, per defect; what it cannot give is a cause. A suspicion is written
as a suspicion, and the words *regression* and *caused by* are not used interchangeably in the
record.

**How the two runs differ, beyond patch 0011** — to be weighed before any difference is attributed
(reserve R-16, the owner, 2026-12-10):

| | Trial 1, the candidate | This session, the control |
|---|---|---|
| patch 0011 | in the SDK's runtime | **not in it** — the difference under test |
| how the module is found | from the folder of the executable, no workaround | **route A**: a bare-name link and `LD_LIBRARY_PATH` for the game process only. The same file, by the same inode, reached by another name |
| the shader cache | held two trials' worth of shaders | **empty** |
| saves and data folder | held the saves of two trials | its own, empty but for the configuration |
| what was played | a full match, 1 431 s, to the final whistle and the menu | the scenes before the kick-off and the first minutes, about 20 minutes at most |
| the generated code | the same, file for file (F-048) | the same, file for file |
| the game data, the modules, the configuration | the same | the same, each verified against the manifest |

A defect that shows only in the first minutes, or only after a cache is warm, is reported as that
and not as the same defect.

**And one thing this session says nothing about**: whether a defect seen on both builds is older
than the rebuilt distribution of the functions. That question belongs to a copy of the milestone,
and it is not opened here.

**No investigation of the audio or of the renderer is opened before this session's result** (the
owner, 2026-12-10), and nothing is modified while it runs — not the SDK, not the candidate, not the
control, not the milestone. Reading a log that already exists is not an investigation; changing a
setting to see what happens is, and none is changed.

**Before it runs**: the copy made, the instruments tried against a dummy process the same day
(rule 9), and the owner at the screen. Rule 6 is checked afterwards as amended, and the record of
§10 is kept as for a trial.

**Run on 2026-12-10, and its answer** (F-055). The owner, of the control: *"Tous les défauts sont
présnets"*. All three are there on a build that does not carry patch 0011, so **none of the three is
patch 0011's** and the candidate is not worse than its own control on them; they are limits of the
Linux port as it stands. The empty shader cache did not spare them, so that caution is lifted rather
than invoked. 287 s, stopped on the owner's word, 33 checks and 0 failures, the milestone and the
control rebuild untouched. **The campaign may resume at Trial 2**, and the three defects become a
piece of work for the owner to place — no investigation of the audio or of the renderer is opened by
this result.

**Nuanced on 2026-12-12 — R-38 of the owner's independent review (F-089).** The reading declared
before the session — *"there on the candidate and on the control: it is not patch 0011's"* — was
applied as written, and what the session supports is **narrower than the sentence sounds**:

| | |
|---|---|
| **supported** | the three defects **appear without patch 0011**, so the patch **did not introduce them** |
| **not supported** | that the patch has **no influence** on them. No intensity and no frequency was compared; the session lasted 287 s; the two runs **differ in more than patch 0011**, as this section itself lists; and *"the candidate is not worse than its own control on them"*, written above, rests on **one qualitative observation in one session** — it is **withdrawn as a comparison** and stands only as *no difference was noticed* |
| **not addressed at all** | `BUG-004` to `BUG-008`. This session was no test of them, and a 287-second run in which a defect seen in 2 sessions of 20 does not appear says nothing about it |

---

## 14. The minimal resumption apparatus — submitted 2026-12-12, nothing launched

**The owner's arbitrage of 2026-12-12** closed E1-bis as inconclusive for the localisation of
`BUG-007`, refused any further campaign *"exclusivement consacré à la reproduction de BUG-007"*, and
authorised instead the **preparation of a resumption of LOT-05B under reinforced diagnostic
surveillance**: *"Étudier la réutilisation du mécanisme de capture perf de diag007.sh pendant les
essais fonctionnels restants. Privilégier la réutilisation des instruments existants et limiter
strictement les modifications nécessaires. Conserver intégralement les garde-fous, les critères
fonctionnels et les exigences de mesure."*

### 14.1 What was built, and why it is the smallest thing that answers

| | |
|---|---|
| `capture.sh` | **a new file holding nothing new.** Its copied region is a **verbatim extract of `diag007.sh`** — the four capture functions, the profiler knobs and `TH_AV_CAPTURE` — and `validate_capture_reuse.sh` **extracts both copies and fails if they differ by one character**. 142 non-blank copied lines, all found verbatim in `diag007.sh`, and the four function bodies identical as whole blocks |
| `diag007.sh` | **not modified.** It ran E1 and the five starts of E1-bis and keeps its 65-check validation intact. The reuse was built *around* it rather than *into* it, precisely so that nothing already validated had to be revalidated |
| `trial6.sh`, `trial7.sh` | **additions only, in four places each, 55 lines each** — proved mechanically: the diff contains **no deletion and no replacement**, and **removing the additions gives back the previous file byte for byte**. Not one threshold definition changed, Trial 7's criteria `C1`…`C9` untouched, Trial 6's session machinery untouched |
| the four additions | (1) source `capture.sh` **before the preconditions**, so a missing instrument refuses the session before anything starts; (2) `capture_trigger "$av_rate"` in the watch loop, beside the existing rate threshold; (3) `end_capture` **first** inside `interrupt()`, with the campaign suspended on a violation interruption; (4) after the scope is stopped, `reap_capture`, `classify_capture`, `capture_report` |

**No threshold is added or changed.** `TH_AV_CAPTURE` **defaults to `TH_AV_RATE`**, the threshold
that already existed, and the interruption still needs that rate **sustained** — so the capture
fires first and never interacts with a guard rail. **No log level is touched.** `CAPTURE=0` runs
either trial exactly as it ran before, which keeps the pre-surveillance behaviour reachable and
testable.

### 14.2 What happens on a reproduction, in the owner's four steps

| The owner's step | What the apparatus does |
|---|---|
| *déclencher la capture diagnostique* | the capture fires on the **first sample** reaching the existing rate threshold — asynchronously, and the watch never waits on it |
| *appliquer les règles d'interruption existantes* | **unchanged**: the interruption at a sustained rate, the close grace, the automatic stop. The capture is **signalled and left** — *"not one second is spent here"* — and collected only after the scope is stopped |
| *suspendre immédiatement la campagne* | `suspend_campaign` writes `LOT05B-SUSPENDED.txt` **outside the run folder**, so it outlives the process. **The next launch of either trial is refused**, with the marker's text quoted back, and **only the owner lifts it** by removing that file after their arbitrage |
| *soumettre les résultats pour arbitrage* | `CAPTURE-READING.txt` gives the classification, the raw addresses, the samples by host thread, and the handling and logging symbols **counted apart under the heading that they are not the fault**. It states that **the sampled function is not the faulting instruction**, that **the assistant does not decide that line**, and that **no correction is proposed** |

### 14.3 The order, as the owner set it

1. **Trial 6 session 3** — the gamepad, under surveillance. Its preconditions are unchanged: the
   pad connected, the configuration **byte for byte the initial one**, and the comparative reading
   of the three sessions that `BUG-006` waits on.
2. **Trial 7's complementary session** — 25 minutes, under surveillance, with the announced bounds
   and the execution conditions recorded. `trial7.sh`'s own validation (45 checks) stands, and the
   surveillance added nothing to its measurement requirements.
3. **Operation 8 and LOT-05B's final summary** — after both, and it will present **no open anomaly
   as resolved**.

### 14.4 Validation, and the three defects it found

`validate_capture_reuse.sh`: **40 checks, 0 failures**, dummies only, no game run, the real
suspension marker behind a seam so a validation cannot block a real launch. It found three defects
before any launch:

1. **`capture.sh` was missing the line that initialises `capture_pid`** — the extract began one line
   too late — so the first functional session died under `set -u` **after the window had opened**.
2. **The library was resolved relative to the working directory**, which the trial has already
   changed to the build directory by then: the refusal for a missing instrument happened **after the
   scope was started**. Both fixed by resolving `$TRIALS/capture.sh` and moving the whole block
   **before the preconditions**.
3. **A 30-second profiler slowed the dummy enough to swallow the interruption**: at 1 500 log lines
   a second the measured rate fell under the 1 000/s threshold and the sustain counter decayed. The
   dummy now writes 4 000/s. **This is a property of the dummy, not of the title** — a real storm
   logs ~113 000/s — and it is recorded rather than quietly worked around.

**Nothing is launched. The owner's explicit authorisation is awaited for step 1.**

---

## 15. Trial 6's comparative summary — the three sessions read together, 2026-12-12

**Submitted before Trial 7, as the owner required.** Session 3 was authorised and run on 2026-12-12
under diagnostic surveillance, after the owner explicitly lifted LOT-05B's suspension.

### 15.1 The three sessions side by side

| | **session 1** | **session 2** | **session 3** |
|---|---|---|---|
| what was driven | the keyboard, configuration **untouched** | the keyboard, `mnk_mode = true` added at the **TOML root** | the **gamepad**, configuration restored |
| configuration hash | `f0e20f28…` — the milestone's | `b79744d7…` — one added root line | `f0e20f28…` — **byte for byte the backup**, verified before the launch |
| **the owner's answer** | *"F4/F2 répondent, les touches de jeu non"* | *"Toutes les touches fonctionnent"*, *"Le focus est ok et F4 non grisés"* | *"Tout est ok"* — the menus, a match, and the focus |
| watched duration | 152 s | 562 s | 366 s |
| access violations | **0** | **0** | **0** |
| `VmRSS` peak | 669 MiB | 1 051 MiB | 987 MiB |
| log written | 7 443 532 B | 25 412 884 B | 17 164 945 B |
| `PRESENT` lines | 8 403 | 23 314 | 17 277 |
| how it ended | `Result=success`, **close unattributed** | `Result=success`, **close CONFIRMED** by the owner (*"Je la ferme"*) | `Result=success`, **close CONFIRMED** by the owner (*"Oui j'ai fermé moi-même"*) |
| thresholds warned | none | none | none |
| checks | 0 failures | 0 failures | **29 passed, 0 failed** |

### 15.2 What the three sessions establish, and it is a decidable answer on `BUG-006`

**`BUG-006` is a DEFAULT-CONFIGURATION MATTER, not a defect of the keyboard emulation.** The three
sessions make that a measurement rather than an opinion, because they differ in **one line of
configuration** and in nothing else:

| | |
|---|---|
| session 1 | the host's own `F2` and `F4` respond — so the window, the focus and the host's input path all work — while **no game key does anything**. The read of the pinned SDK had predicted exactly this: `mnk_mode` is **false by default** and the candidate sets it **nowhere** (F-071) |
| session 2 | **one line**, `mnk_mode = true` at the root, and *"toutes les touches fonctionnent"* with the focus correct. Nothing else changed: same binary, same milestone, same saves |
| session 3 | the **gamepad works with the configuration back at its initial bytes** — so the input stack is not the problem, and session 1's silence was not a broken emulation |

**So the distinction the owner asked for (F-077) is answered**: the keyboard emulation **functions**;
what fails out of the box is that the default configuration leaves `mnk_mode` false and the
candidate ships no value for it.

**And the owner's own limit stands, unweakened**: *"distinguer le fonctionnement général de
l'émulation clavier, désormais observé, de la validation exhaustive des commandes, qui reste
incomplète."* The **general functioning** is observed; the **exhaustive per-key validation is not
done and cannot be read from any log of this port** — the SDK declares **25 keybinds**, and **a key
that is not bound produces no line**, so silence proves nothing either way. *"Toutes les touches
fonctionnent"* is the owner's observation and is recorded as such, not as a per-key verification.

**What is proposed, and it is the owner's to rule on**: `BUG-006` reclassified from an open defect
to a **default-configuration matter**, with the exhaustive command validation left **explicitly
incomplete**. It is **not closed here.**

### 15.3 What the diagnostic surveillance cost this session: nothing measurable

The capture was **armed throughout and never fired** — the violation rate never reached the
existing threshold, because there were **no violations at all**. `CAPTURE-READING.txt` says so, and
says what it means: *"THIS CONCLUDES NOTHING about BUG-007, which stays OPEN AND CRITICAL"*, the
quiet session being the majority case. **2 of 19 sessions have now stormed.**

The trigger is a comparison against a figure the watch **already computed** every two seconds, so a
session with no storm pays nothing for the surveillance beyond that comparison — and this session
bears it out: 29 checks and 0 failures, no threshold warned, the saves untouched, and the title
presenting frames to the end.

**R-34's file was written and is empty of a window, correctly**: no capture fired, so there is no
before/during/after to split, and `capture-rate-window.txt` says exactly that instead of inventing
three phases.

### 15.4 A false line in this session's own record, found by the owner's answer and corrected

`phases.txt` printed *"NO close was handled -- the process ended by itself"* for the very session
whose close **the owner confirmed making**. The compositor check behind that sentence can only say
**the window did not leave before the process ended**; whether the **title** handled a close request
is a different question, which `reductions.txt` answered correctly in the same run — *"A CLOSE
REQUEST WAS HANDLED, AND NO SIGTERM OF OURS PRODUCED IT"*, with R-23's reservation that only the
owner can attribute it.

The branch is corrected in `trial6.sh` and `trial7.sh`, as it was corrected in `diag007.sh` after E1
(F-081). The harness now checks that **the only replacement in either trial is this one, by name**,
beside the four additions of the surveillance — so no other change can hide behind it. **52 checks,
0 failures.**

**With the owner's confirmation, session 3's close is the campaign's second confirmed deliberate
close**, after session 2's. Session 1's stays **unattributed**, and R-23 forbids inventing it.

---

## 16. Trial 7 — the complementary session's complete summary, 2026-12-12

Authorised by the owner on 2026-12-12, under diagnostic surveillance, criteria **C1 to C9 kept
whole**. Run folder: `private/trials-lot05b/trial7perf-20261212T153814Z`.
**15 preconditions passed; 32 checks, 0 failures; 0 access violations; no threshold warned.**

### 16.1 The conditions, initial and final (C6)

| | before | after |
|---|---|---|
| shader cache | **WARM** — 2 files, hashed | the **same 2 files, same hashes**: nothing added, nothing lost |
| render resolution | — | `guest_output_size=1280x720`, `packet_size=1280x720`, **one value throughout** |
| `vsync` | **on** — the SDK's default, not set by the candidate's configuration. **Provenance stated; nothing measures it** | |
| the build | the **eleven-patch candidate**, route A absent (no bare-name link, no `LD_LIBRARY_PATH`) | |
| the configuration | **byte for byte the initial one**, `f0e20f28…` | not written by anything |
| the gamepad | `Microsoft Xbox Series S|X Controller` (USB) | |
| diagnostic surveillance | **armed** | **never fired** — see §16.6 |

### 16.2 The bounds, all four announced by the owner and none invented (C2)

| bound | the owner's word arrived at | elapsed |
|---|---|---|
| start | 16:38:14 | 0 s |
| `menu1` | 16:41:27 | 192 s |
| `kickoff` | 16:42:08 | 233 s |
| `fulltime` | 16:57:02 | 1 127 s |
| `menu2` | 16:57:21 | 1 146 s |
| end — **closed by the owner**: *"J'ai fermé"* | 16:57:38 | 1 164 s |

**Two limits of these bounds, stated rather than smoothed**: **half-time was not announced**, so the
`kickoff → fulltime` segment **contains it** and whatever replays and cutscenes the match showed;
and **`menu2` lasted 17 s** before the close, of which 15 whole seconds are measurable — a second
menu segment **exists**, which is what R-25 asked for, but it is **short** beside Trial 1's 128 s.

### 16.3 Presentation requests, per segment — **requests, never images displayed** (C3, C4, C4b)

Every figure below counts the line `XELOG_GPU PRESENT`, which is **the guest asking for a swap**
(§9.1, C4b). **No figure here says what reached the screen**, and no log of this port can.

| segment | kind (C4a) | seconds | requests | median /s | 5th / 1st pct | below 55 | below 28 | longest run < 28 | **seconds with no request** | **longest interval** |
|---|---|---|---|---|---|---|---|---|---|---|
| start → `menu1` | loading and menus, **not separable** | 192 | 10 175 | 54 | 27 / 26 | 52.6 % | 6.2 % | 12 s | 0 | 42 ms |
| `menu1` → `kickoff` | menu, then the walk into the match | 41 | 1 253 | 26 | 26 / 25 | 87.8 % | 80.5 % | 24 s | 0 | 59 ms |
| **`kickoff` → `fulltime`** | **the match** (half-time inside, unannounced) | **894** | **43 481** | **56** | 24 / 24 | 26.0 % | 21.9 % | 39 s | **0** | **44 ms** |
| `fulltime` → `menu2` | the end-of-match screens | 19 | 474 | 25 | 24 / 24 | 100 % | 100 % | 19 s | 0 | 43 ms |
| `menu2` → close | menu, at rest | 15 | 392 | 26 | 26 / 26 | 100 % | 100 % | 15 s | 0 | 40 ms |

55 800 requests in all. **The three lines by which the renderer says a request was certainly not
presented** — `NO PRESENTER`, `BeginSubmission FAILED`, `swap_texture_view=NULL` — **number zero.**

### 16.4 The two anomaly criteria, which apply to active play and only there (C4)

| criterion | in the match segment |
|---|---|
| **a second with no presentation request** | **none**, in 894 seconds |
| **an interval above 500 ms between two requests** | **none.** The longest is **44 ms** |

**No temporal anomaly in active play.** The same holds, as a description and without being a
criterion there, in every other segment: no second without a request anywhere in the session, and
no interval above 59 ms.

**The descriptive figures are NOT turned into pass marks** — the owner's instruction, and C4's rule.
The match spent **21.9 % of its seconds below 28 requests a second**, in runs of up to 39 s. That is
**reported and judged against nothing**: it sits beside Trial 4's two bounded matches (22.5 % and
36.8 %) and Trial 1's (20.0 %), all of which the owner judged smooth, and **with half-time
unannounced those seconds cannot be assigned** to active play, replays or the interval. The title's
menus and end screens present at ~25–27 a second here, as they did in Trial 1 (median 27).

### 16.5 The owner's judgement of smoothness — a column of the result (C4c)

> *"La fluidité est plutôt bonne"*

Recorded **in those words**. It is neither corrected by the figures nor used to correct them. It is
**a more reserved wording** than Trial 4's *"strictement identiques sans ralentissement ou autre"*,
and that difference is **reported, not interpreted**: one session, one sentence, and the figures of
this match are **within the range of the earlier matches** — median 56 here, 57 in Trial 1, 56 and
58 in Trial 4.

### 16.6 Memory — the two figures kept apart, never in one sentence (C5, C9)

**The game's own resident memory** (`VmRSS`, `/proc/<pid>/status`), at every announced bound —
**the first of R-25's two gaps, now closed**:

| bound | elapsed | `VmRSS` |
|---|---|---|
| `menu1` | 192 s | **692 MiB** |
| `kickoff` | 233 s | **925 MiB** |
| `fulltime` | 1 127 s | **1 024 MiB** |
| `menu2` | 1 146 s | **1 027 MiB** |

Peak over the session **1 029 MiB**, against the **2 500 MiB** ceiling that interrupts a trial.
Across the match it went **927 → 1 024 MiB**, a rise of **97 MiB in 894 s**; a single `fulltime`
gives **no step between two fulltimes** to compare with the 400 MiB warn, and none is invented.
Trial 4 is where the shape across three matches was read (1 110 → 1 130 → 1 141 MiB, flat after an
early climb); this session **adds the bounds Trial 4 lacked and does not replace it**.

**The scope's memory** (the control group, **page cache included — not a figure about the game**):

| bound | `memory.current` |
|---|---|
| `menu1` | 525 MiB |
| `kickoff` | 686 MiB |
| `fulltime` | 881 MiB |
| `menu2` | 894 MiB |

`memory.peak` **897 MiB** (940 859 392 B).

### 16.7 What the diagnostic surveillance saw: nothing, and that concludes nothing

The capture was **armed for 1 164 s and never fired**: **0 access violations**. `BUG-007` **was not
reproduced** — **2 of 20 sessions have stormed** — and it **stays open and critical**. The campaign
is **not** suspended, no marker was written, and the surveillance cost this session nothing
observable. R-34's window file correctly reports that there is no window to split.

### 16.8 Three things this session's log holds beyond its own questions — recorded, not judged

1. **The title rewrote its settings file although no save was asked for.** `WCSettings0` of
   2026-12-11 is **gone** and a new `WCSettings0` is **there**, written on a **second mount of the
   save device at 16:57:15** — 13 s after `fulltime`, during the end-of-match screens. **The
   instrument wrote nothing**; the title did. This is the **unprompted write already recorded under
   `BUG-005`** from Trial 4, seen a second time and at the same kind of moment, a match boundary.
   By the owner's ruling it is **recorded and not judged a malfunction** until the original's
   expected behaviour is established. The two competition-save files are **byte for byte
   identical**.
2. **`BUG-004` occurred in its usual ordering**: one `rmcsave:\` error at 16:41:12, **before** the
   device's first registration, followed 119 ms later by the mount. No consequence observed in this
   session — on the paths it took.
3. **`BaseHeap::Release failed because address is not a region start`**, twice, at 16:49:42 and
   16:53:58, **during the match**. It is **not new**: the same line is in the kept logs of
   Trial 3's session 1 (`trial21`, once) and of Trial 4 (`trial3s4`, twice), and in **no
   other** kept log — not Trial 1's, not Trial 6's, not E1's nor E1-bis's, not the two storm
   archives. It had **never been named** in the register. It coincided with **no** temporal anomaly
   and no memory step here. **Put before the owner, who created `BUG-008` for it on 2026-12-12**
   (F-086); it is not interpreted here.

### 16.9 What Trial 7 does not measure (C7)

**GPU memory** — no vendor-neutral reading was tried — and **images actually displayed**, which no
log of this port records.

### 16.10 Against the criteria

| | |
|---|---|
| **C1** | the existing records stay the basis; this session **adds** to them and replaces none |
| **C2** | four bounds, all the owner's, none invented or back-dated; half-time's absence stated |
| **C3** | the figures per segment, each labelled *requests* |
| **C4** | **no anomaly in active play**; descriptive figures left descriptive |
| **C4a–c** | loading, transition and play kept apart; requests never called images; the owner's words kept as a column |
| **C5** | `VmRSS` at every bound, well under the ceiling; the scope's memory reported apart |
| **C6** | conditions recorded before and after |
| **C7** | the two unmeasured quantities named |
| **C8** | a **second** bounded menu segment exists — short, and said to be |
| **C9** | the two memory figures never merged; every guard rail untouched |

**R-25's two gaps are closed**: the game's own memory at every bound of a gameplay arc, and a second
menu segment. **The verdict on Trial 7 is the owner's.**


### 16.11 The owner's verdict on Trial 7 — validated with two reserves, 2026-12-12 (F-086)

*"Je valide l'essai 7 avec les réserves suivantes."*

| | The reserve | What it fixes in the reading of §16 |
|---|---|---|
| **R-35** | *"le segment kickoff → fulltime inclut la mi-temps et ne représente donc pas exclusivement le jeu actif"* | every figure of the match segment — the median, the shares below 55 and 28, the runs — is a figure of **a match with its half-time inside**, not of active play alone. The **two anomaly criteria were met over the whole segment** (no second without a request, 44 ms at most), which holds *a fortiori* for the active play inside it; **the descriptive figures cannot be narrowed to active play** and are not |
| **R-36** | *"maintenir la distinction entre VmRSS et la mémoire du groupe de contrôle. Ne pas conclure à l'absence de fuite mémoire à long terme"* | the two figures stay in two tables and are never merged. **And nothing in this campaign establishes the absence of a long-term leak**: the longest single process ran 79 minutes (Trial 4), `VmRSS` rose 97 MiB across this session's one match, and neither figure is a statement about hours of play. §16.6 describes what was measured; it **does not conclude** |

**On R-25**: *"La session complémentaire répond à R-25 pour les nouvelles mesures, sans reconstituer
celles des anciennes sessions."* The memory at every bound and the second menu segment exist **for
this session**. Trial 1, Trial 3 and the control session keep the gaps they had: nothing sampled
their `VmRSS` at the time, and **no figure is reconstructed for them**.

**No new functional trial is asked for.** *"Je valide la fin de la campagne fonctionnelle de
LOT-05B."* The campaign's trials are: 0, 0b, 1, the ten-patch control, 2 (four sessions), 3 (two
sessions), 4, 6 (three sessions, the third run twice — once interrupted by `BUG-007`), and 7's
complementary session; Trial 5 keeps its unfavourable result for LOT-05C. Beside them, and not
functional trials: E1 and the five starts of E1-bis.
