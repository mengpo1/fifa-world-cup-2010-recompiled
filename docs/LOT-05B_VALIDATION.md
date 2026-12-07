# LOT-05B — The functional validation campaign

Prepared 2026-12-07 (`docs/DECISIONS.md` F-037). **Nothing here has been run.** Every trial needs the
owner at the machine, and the mandate is explicit: *"Attends ma disponibilité pour les essais
nécessitant une intervention humaine."*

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
| 6 | After every trial: no process, no scope, nothing left in shared memory. Checked, not assumed, and checked on the control group, not on the unit's record | F-028, first imprecision |
| 7 | **A phase boundary is a file, not a sentence.** `touch <trial folder>/<phase>` is what the instruments watch. If the owner says it in conversation instead, the assistant touches the file itself and records that the timestamp is its own, and late | F-028, second imprecision |
| 8 | A log can count; it cannot see. Every trial below separates what the log establishes from what only the owner can say, and the second column is never filled in from the first | F-028 |
| 9 | Each instrument is first run against a dummy process, the same day, before it is trusted on the game | the two imprecisions of F-028 were both instruments |
| 10 | What is published is verdicts and aggregate figures. Trial folders, logs, save listings and anything naming a private path stay private | governance |

### What "the owner's words" means

For every trial the record holds the owner's judgement **verbatim**, in their language, dated. A
trial with clean logs and no statement from the owner is **not passed**: it is unjudged.

## 1. Preparation — what can be made ready before the owner sits down

None of this needs the owner at the screen, but all of it happens on the owner's machine and
**step P2 generates and builds**, so it needs the owner's go-ahead like any generation.

| | Step | Done when |
|---|---|---|
| P1 | The complete rebuild of `docs/REPRODUCIBILITY.md` §4, first | it has a verdict, whatever it is. It is first because it proves the instrument on real data before the campaign depends on it |
| P2 | The candidate build | see below |
| P3 | The candidate's folder is made self-contained | an empty `portable.txt` beside the executable, and the runtime configuration copied **from** the milestone into `userdata/fifawc10.toml`. Saves, cache and logs then live under `userdata/` there and nowhere else |
| P4 | A copy of the trial script adapted to the candidate | the copy, not the milestone's: budget per trial, **no `LD_LIBRARY_PATH`**, the phase files of rule 7, memory accounting on the scope |
| P5 | Dry run of every instrument against a dummy process | the deadline fires and is reported as a deadline; the memory figures are read from the scope's control group; a touched phase file is seen |

### P2 — the candidate

The same commit, the same two modules and the same configuration as the milestone, built against
the **eleven-patch SDK** in a pristine tree. One variable changes: the SDK's runtime, by patch 0011.

```bash
export M="$WC2010_PRIVATE_DIR/milestones-fifawc10/first-playable-match-linux-20261207"
export C="$WC2010_PRIVATE_DIR/candidate-$(date +%Y%m%d-%H%M)"
SDK=$(nix build .#rexglue-sdk --no-link --print-out-paths | tail -1)
```

```bash
python3 tools/check_sdk_variant.py --sdk "$SDK" --expect eleven
```

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$C" --candidate --sdk "$SDK" \
        --image "$WC2010_PRIVATE_DIR/iso/<your>.iso"
```

Run from a shell that has the compiler — `nix develop` on this branch is the right one here, since
its SDK is the eleven-patch build the candidate links.

What the run reports, and what each line is worth:

| Line | Meaning |
|---|---|
| *generated code … identical to the fingerprints recorded for the milestone* | the eleven-patch generator, in a new tree, produced the code the milestone was built from. Expected — 0011 does not touch the generator — and **worth having measured**: it is a second generation of the same inputs in a different tree. If it says DIFFERENT, stop: the candidate is not the milestone plus one variable |
| *binaries … not the milestone's, as expected* | not a verdict on anything |
| *the module is beside the executable* and *no bare-name link* | the two things patch 0011 needs and route A's leftovers would hide |
| *the milestone is untouched* | the seal before and after the run agree |

This is a generation and a full build. **It is the one new generation the campaign needs**, and it
is not avoidable without running the trials in the very tree the milestone describes, which rule 1
forbids.

## 2. Trial 0 — the candidate starts without route A

**The gate.** No other trial runs on the candidate until this one passes.

**Question.** Does a real `libfifawc10_fifadllzf.so` load from the folder of the executable, with no
link and no `LD_LIBRARY_PATH`? The SDK's tests and the consumer check say it should (F-032); nothing
has shown it with the game.

| | |
|---|---|
| Before | P1–P5 done. `LD_LIBRARY_PATH` is **absent** from the scope's environment, and that is read back from the running process's own environment, not from the command that started it |
| The owner | starts on their word; waits for the main menu; quits |
| Budget | 10 minutes, stop included |

| The log must show | The log must not show |
|---|---|
| `Registered recompiled module: pe='fifadllzf.xex' lib='fifawc10_fifadllzf'` | `Failed to load shared library for module` |
| `unclipped draws on CPU=true, invalid fetch constants=true` — the two settings, read from the app's own line | an access violation; an invalid indirect call |

**Only the owner can say**: that the menus appear and respond.

**If it fails.** The error line now says where the runtime looked (`looked for '…'`). Record that
path and stop. **Do not put route A's link or variable on the candidate to get past it**: that
would make every later trial a trial of route A again. The owner then decides between a corrected
0011 and running the campaign on a ten-patch rebuild.

## 3. Trial 1 — a full match

**Question.** Does a match run from kick-off to the final whistle and back to the menus? The first
match was validated on play, not on completion.

| | |
|---|---|
| Before | Trial 0 passed. `FIFAWC10_PERF_LOG=1` in the scope's environment |
| The owner | Kick Off, any two teams, the game's default half length; plays both halves; lets the post-match screens run; returns to the main menu; quits |
| Phase files | `kickoff`, `halftime`, `secondhalf`, `fulltime`, `menu` |
| Budget | proposed 40 minutes; the owner sets it from the half length they choose |

| The log can establish | Only the owner can say |
|---|---|
| the process lived from `kickoff` to `menu` with no access violation and no invalid indirect call | players, ball and referee are there and animate through **both** halves |
| errors and warnings, counted by message, and whether any class of them *starts* at a phase boundary | half-time and full-time happen as transitions, not as a cut or a hang |
| frame rate per phase (`tools/summarise_perf_log.py`, one segment per phase) | replays and goal sequences play; the score and the clock are right |
| draws submitted per second, per phase | the post-match screens appear and the game returns to the menu |

**Stop** on a black screen that lasts, a freeze, or controls that stop answering. The owner says
which, and the trial is recorded as failed **at that phase**.

## 4. Trial 2 — save, close, reload

**Question.** Does what the game saves survive a restart? This is the path upstream's patch `0008`
exists for: before it, the game *"found none, asked for the profile setup on every start and wrote a
new save file each time"*.

Two sessions, both ended **by the owner**, never by the deadline — a process killed by
`RuntimeMaxSec` has not been asked to save, so a deadline voids the trial.

| Session | The owner | Recorded |
|---|---|---|
| A | starts on an **empty** saves folder; goes through whatever profile setup the game asks for; changes one setting they will recognise, of their choosing; quits **through the game's own menu** | whether a profile setup was asked (expected: yes, once); the listing of `userdata/saves` — names, sizes, times — taken after the process has gone |
| B | starts again; looks for the setting; quits by **closing the window** | whether a profile setup was asked again (**expected: no**); whether the setting held; the listing again |
| C | starts a third time | whether the state written on a window close is found |

| The listings can establish | Only the owner can say |
|---|---|
| that session A wrote something, and what changed between A, B and C | that the game did not ask for a profile again |
| that B and C did **not** each add a new profile's worth of files — `0008`'s symptom | that the setting they changed is the one they find |

The listings are private. What is reported is counts and the three answers.

**Not covered here**, deliberately: a save made *inside* a competition is Trial 3; what a forced stop
leaves behind is not tested at all.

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

## 8. Trial 6 — keyboard and gamepad

**Question.** Does every control do what the table says, on both devices?

Two sessions, because the device is chosen in the configuration, not in the game: `mnk_mode = true`
is the keyboard, `false` the controller (the key upstream's launcher writes; there is no launcher on
Linux). The file is edited **between** the sessions, never during one.

**Keyboard**, against upstream's own table:

| Action | Key | Action | Key |
|---|---|---|---|
| Move | `W` `A` `S` `D` | Pace control | `Q` |
| Short pass | `Space` | Sprint | `E` |
| Shoot | `Backspace` | Player run / finesse | `1` / `3` |
| Lob / cross | `L` | Skill moves | arrow keys |
| Through ball | `P` | D-pad | `Shift` + arrows |
| Pause / Back | `Enter` / `Tab` | FPS counter | `F2` |

**Gamepad**:

| Check | Note |
|---|---|
| connected **before** the game starts | upstream asks for this on Windows |
| every face button, both shoulders, both triggers, both sticks, the D-pad, start and back | in the menus and in a match |
| the triggers as **analogue** — sprint and pace by degree | the owner's feel |
| unplugged and plugged back during a match | **exploratory**: upstream makes no promise here, so a failure is recorded, not counted against the port |
| which controller, and how it is connected | recorded; one model is one data point |

| The log can establish | Only the owner can say |
|---|---|
| which input devices were opened, if the log names them | that each control does its action |
| errors on opening or losing a device | that nothing is swapped, stuck, or needs a second press |

Budget: 20 minutes a session.

## 9. Trial 7 — performance and memory

**Question.** How fast, how steadily, and at what cost in memory — as figures fixed in advance.

This trial adds no session of its own if Trials 1 and 4 ran with their instruments on. It is the
reduction of their records.

### Frame rate

`FIFAWC10_PERF_LOG=1` makes the application log one line a second; `tools/summarise_perf_log.py`
reduces them. Upstream states the game's own pacing as **60 in matches, 30 in menus and cutscenes**,
so the two are never averaged together:

```bash
python3 tools/summarise_perf_log.py "$TRIAL/game.log" \
        --segment firsthalf=<kickoff>:<halftime> --segment secondhalf=<secondhalf>:<fulltime>
```

| Figure, per match segment | Why this one |
|---|---|
| median fps | the rate that was typical |
| 5th and 1st percentile | the lows, which a mean hides |
| share of seconds under 55 fps, and the longest run of them | whether dips are scattered or a stall |
| median and maximum draws per second | so a rate is never read without its load |

**No pass mark is set here.** Whether a given low is acceptable is the owner's judgement at the
screen, and the figures are there to make that judgement repeatable, not to replace it. What the
figures can do alone is compare: match 3 against match 1, and later any build against this one.

Three things to record with every figure, because each changes it: whether the shader cache was
**cold** (a new candidate starts with none, so the first match pays for compilation and the second
does not), the render resolution, and `vsync`.

### Memory

| Figure | Source |
|---|---|
| peak memory of the game's scope over the trial | the scope's control group (`memory.peak`) |
| memory of the scope at each phase file | `memory.current`, sampled |
| resident size of the process at the same moments | `/proc/<pid>/status` |

GPU memory is **not** measured: there is no vendor-neutral way to read it that has been tried here.

The instrument is the one thing in this section that has **not** been written and tested in this
repository — it depends on how the owner's machine runs the scope — so it is the first item of the
dry run P5, and until it has passed that dry run no memory figure is to be reported.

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

```
P1 rebuild ─► P2 candidate ─► P3–P5 ─► Trial 0 ─► Trial 1 ─► Trial 2 ─► Trial 6
                                          │                      │
                                       (gate)                 Trial 3 ─► Trial 4 ─► Trial 5
                                                                             │
                                                                          Trial 7 (reduction)
```

The order after Trial 1 is the owner's to change. Two things stop everything:

- **Trial 0 fails** — the candidate is not usable as it stands (§2);
- **the milestone is found changed** by any run of the rebuild tool — everything stops until it is
  understood, because the reference is what every result is compared with.
