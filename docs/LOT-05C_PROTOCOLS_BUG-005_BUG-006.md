# LOT-05C — Local protocols for `BUG-005` (settings) and `BUG-006` (keyboard and gamepad)

**Prepared 2026-12-24, in the cloud, on the owner's authorisation of that day (F-109, point 4). Nothing here has
been run.** They run on the **owner's machine**, by the owner, and **every launch rests on the owner's word at
the time**. In the validated order they come after M3-D, M4, AUDIO-01 and the sessions of M5 and M6. No SDK change is
made or proposed for adoption here, and no outcome below closes an anomaly by itself.

Each statement is marked: **ESTABLISHED** (read in the sources, or recorded in the registers), **REPORTED** (the
owner's, not verified in the cloud), **HYPOTHESIS**, or **NOT KNOWN**. Source lines are those of the
SDK at the pin (`bd833a2`, v0.10.1); the eleven patches touch nothing under `src/input`.

**Two points of naming.**

* The project's follow-up notes had joined *"Trial 5's revalidation"* to `BUG-005`. In the registers **Trial 5 is
  "sound and commentary"** (`docs/LOT-05B_VALIDATION.md` §7), which bears on `BUG-001`. This document covers
  `BUG-005` as `docs/ANOMALIES.md` defines it: settings changed in session and not persisted. **Trial 5's
  revalidation is not covered here** and stays owed.
* LOT-05C-A's study (§7.7) had called the keyboard and gamepad run "LOT-05C-E". No such sub-lot is opened by
  this document.

---

## 1. What both protocols share

The *Rules common to all of them* of `docs/LOT-05C-B_LOCAL_MANDATES.md` apply. `$CAND` is the current Linux
candidate's folder; `$EXP` is a **new** private folder, one per protocol. No path is to be sent.

| | |
|---|---|
| **Build** | the **current Linux candidate, unchanged**, in every session: it is the build on which both anomalies were recorded. Its identity is written down once (hash of `fifawc10` and of the `.so` files, before and after). A session on another build is another experiment and is never mixed with these |
| **Saves** | never the originals. The game is given a copy through `--user_data_root` |
| **Which folder to copy** | **`userdata/saves`, not `userdata`** (ESTABLISHED: the root passed is itself the content root, and the port's default is `<data folder>/saves`, `pc/src/fifawc10_app.h:45`). With a copy of the whole `userdata`, the saves would sit one level too deep and the game would start without them |
| **Configuration file** | never edited. `userdata/fifawc10.toml` is read whatever `--user_data_root` says, so it is hashed before and after. The **F4** overlay's *Save to config* button writes that file: **never press it** |
| **Caches** | a copy of the existing SDK cache, through `--cache_root`; a driver cache folder of its own |
| **Depth setting** | imposed off in every session, as in M3-D's configuration R, so that the local launcher's default does not vary it |
| **Surveillance** | the existing `BUG-007` watch and its thresholds. A storm, a freeze or an unexpected stop makes the session **void**; nothing is relaunched without the owner's word |
| **Closing** | by the window. The session's close is attributed only by the owner's words (rule 13bis, R-23) |
| **What comes back** | verdicts, counts, times and the owner's words. Saves, logs, listings and paths stay on the machine |

**To check before the first launch.** `diag007.sh` and the launcher are not in this repository and the cloud has
not read them. Confirm that they start `$CAND`, pass the arguments below through, allow a session long enough for
the run, and keep stderr in a file (R-42). If `diag007.sh`'s own check of the saves looks at the originals, it must
find them unchanged. It comes from Trial 6's script, whose keyboard sessions **refused to start with a gamepad
connected**, and experiment E1 was ended by its deadline at 1 502 s: check that it accepts `--mnk_mode` with a pad, and
for how long. `BUG-006`'s sessions may be split into parts, each a launch of its own. A changed instrument is tried on a dummy process first (rule 9).

### 1.1 Preparation (no launch)

Use `bash` in every terminal. Save the functions below in a file **outside `$CAND`**, for example `fn.sh`, and load
them in **each** terminal used: `export CAND=… EXP=… && . fn.sh`. Both paths must be absolute: the game changes its
working folder, so a relative one would land in the candidate's own folder. The functions were tried in the
cloud on made-up folders only.

```bash
listing() (  # listing <folder>: path, size, write time, sha256 of every file; also the empty folders
  cd -- "$1" || exit 1
  find . -type d -empty -printf '%P/\tempty folder\n' | sort
  find . -type f -print0 | sort -z | while IFS= read -r -d '' f; do
    printf '%s\t%s\t%s\n' "${f#./}" "$(stat -c '%s	%y' "$f")" "$(sha256sum < "$f" | cut -c1-64)"
  done
)
prepare() (  # new $EXP, real copies, the saves checked against the originals; stops at the first thing out of place
  case "$EXP" in /*) ;; *) echo "STOP: EXP is not an absolute path"; exit 1;; esac
  case "$CAND" in /*) ;; *) echo "STOP: CAND is not an absolute path"; exit 1;; esac
  test ! -e "$EXP" || { echo "STOP: $EXP exists already"; exit 1; }
  for d in saves cache; do
    test -d "$CAND/userdata/$d" || { echo "STOP: no $d folder"; exit 1; }
    test -z "$(find "$CAND/userdata/$d" -type l | head -1)" || { echo "STOP: $d is or holds a link"; exit 1; }
  done
  mkdir "$EXP" && mkdir "$EXP/log" "$EXP/drv" "$EXP/snap" &&
  cp -a "$CAND/userdata/cache" "$EXP/cache" && fresh_saves && echo "ready"
)
fresh_saves() {  # a new copy of the original saves; the one in use, if any, is moved aside
  if [ -e "$EXP/saves" ]; then mv "$EXP/saves" "$EXP/saves-$(date +%Y%m%d-%H%M%S)" || return 1; fi
  cp -a "$CAND/userdata/saves" "$EXP/saves" &&
  listing "$CAND/userdata/saves" | cmp - <(listing "$EXP/saves") && echo "saves copied"
}
shot() {     # shot <label>: a private copy and its listing, refused if the label exists or the copy differs
  test ! -e "$EXP/snap/$1" || { echo "STOP: $1 exists already"; return 1; }
  mkdir -p "$EXP/snap" && listing "$EXP/saves" > "$EXP/snap/$1.tsv" &&
  cp -a "$EXP/saves" "$EXP/snap/$1" &&
  listing "$EXP/snap/$1" | cmp - "$EXP/snap/$1.tsv" && echo "$1: $(grep -vc 'empty folder$' "$EXP/snap/$1.tsv") files"
}
watch_saves() {  # watch_saves <run>: one line per change seen, polled every second, until Ctrl+C
  local old new
  old=$(cd "$EXP/saves" && find . -type f -printf '%P\t%s\t%T+\n' | sort)
  echo "$(date +%T) watching" | tee -a "$EXP/log/$1.watch"
  while sleep 1; do
    new=$(cd "$EXP/saves" && find . -type f -printf '%P\t%s\t%T+\n' | sort)
    if [ "$new" != "$old" ]; then
      { date +%T; diff <(echo "$old") <(echo "$new") | grep '^[<>]'; } | tee -a "$EXP/log/$1.watch"
      old=$new
    fi
  done
}
```

Then, once: `prepare`. It must end with `ready`; on `STOP`, or anything else, no launch.

References that must not move, taken before the first session and again after the last:

```bash
listing "$CAND/userdata/saves" > "$EXP/orig-saves-before.tsv"
listing "$CAND/userdata/cache" > "$EXP/orig-cache-before.tsv"
(cd "$CAND" && sha256sum userdata/fifawc10.toml fifawc10 *.so) > "$EXP/orig-build-before.sha256"
# after the last session: the same three with "after", then cmp each pair; all three must be equal
```

### 1.2 The command line

```bash
env -u REX_MNK_MODE -u REX_MNK_PASSTHROUGH -u REX_MNK_MOUSE -u REX_USER_DATA_ROOT -u REX_CACHE_ROOT \
    -u REX_DEPTH_FLOAT24_CONVERT_IN_PIXEL_SHADER DEPTH_CONVERT=0 \
    MESA_SHADER_CACHE_DIR="$EXP/drv" __GL_SHADER_DISK_CACHE_PATH="$EXP/drv" \
    <launcher under surveillance, starting $CAND> \
    --no-depth_float24_convert_in_pixel_shader <MNK> \
    --user_data_root="$EXP/saves" --cache_root="$EXP/cache" \
    --log_level=debug --log_file="$EXP/log/<run>.log"   2> "$EXP/log/<run>.stderr"
```

`<MNK>` is `--no-mnk_mode` in all of `BUG-005`'s launches and as stated per session for `BUG-006`. A value on the
command line outranks the environment and the configuration file (ESTABLISHED, `src/core/cvar.cpp`). No log line
confirms `mnk_mode`, because the configuration is applied before logging starts (F-077).

The folder really in use **is** logged. After each start, on the machine only (the line holds a private path):
`grep -n 'User data:' "$EXP/log/<run>.log"` must end in the folder given above; otherwise stop.

---

## 2. Protocol `BUG-005` — a setting changed without an explicit save

### 2.1 What is known

| | |
|---|---|
| **ESTABLISHED** | the explicit save writes, and is read back (Trial 3, F-065) |
| **ESTABLISHED** | difficulty and match time changed, no save asked for, one match **left** and another entered, window closed: **nothing written**, change lost (B-bis and C, F-062, F-063) |
| **ESTABLISHED** | the title rewrote `WCSettings0` **unasked**, twice: in Trial 4, 6 s before the owner announced the end of the second match (F-069), and in Trial 7, 13 s after the final whistle. Whether those files held a *changed* setting is NOT KNOWN |
| **ESTABLISHED**, in the source | a write the title has completed is not lost by the hard exit: it goes straight to the file (`src/core/filesystem_posix.cpp`). Closing the window gives the title **no notice**: `TerminateTitle`, then `_Exit` |
| **ESTABLISHED**, in the source | a second route exists beside the save file: `XamUserWriteProfileSettings`. It stores binary title settings under `<root>/<title id>/profile/`, and refuses the other types with an error line (`src/kernel/xam/xam_user.cpp:333–361`). Whether this title uses it is NOT KNOWN |
| **HYPOTHESIS**, to test | the title writes its settings when a match is **completed**, not when it is left, so a change is lost only if the session ends before such a moment |
| **NOT KNOWN** | what the original does on a console. The owner's ruling holds: no malfunction is concluded until that is established (F-071) |

**What speaks against the hypothesis in its simple form** (ESTABLISHED, F-069): Trial 4 had **three** completed
matches and **one** settings write. The save device was also mounted at 19:08:23, about 50 s before the second
kick-off was announced, and that mount wrote nothing; it may follow the end of the first match, whose time was never
announced. The window was closed about ten seconds after the owner **announced** the end of the third match, with no
write; the second match's write had come 6 s *before* its announcement. That leans against, without settling it.
So a completed match **may not be sufficient**.

**The original's behaviour: what a public search gave.** Nothing on this title. The manual of a *later* game of the
series (2014 FIFA World Cup Brazil, Xbox 360) says that it *"uses an autosave feature to automatically save your
progress and settings changes throughout the game"* (public copy, manualsonline.com, read 2026-12-24). That is
another game and is **not** transposed. Three references are within the owner's reach and
settle more than any session here:

1. the title's **own words**: any notice about automatic saving shown at start-up or on leaving the settings screen;
2. the **booklet** of the owner's copy, or its in-game help;
3. if a console is available: change the two settings, do not save, return to the dashboard, start again and look;
   then the same after a completed match.

Point 3 is optional. Without one of the three, this protocol describes the port's behaviour but **cannot say
whether it is a defect**.

### 2.2 Step 0 — read what is already kept (no launch)

On the kept logs of B-bis, C, Trial 3, Trial 4 and Trial 7, read-only, results kept on the machine:

```bash
grep -c 'XamUserWriteProfileSettings: setting index' <log>
grep -c 'XamUserWriteProfileSettings: Unimplemented data type' <log>
grep -c 'requested unimplemented setting' <log>
grep    'Registered symbolic link: rmcsave' <log> | wc -l
```

Record the log's level beside each count: the first and last lines are written at **debug** level only, so a
zero in a less detailed log means nothing. A non-zero first or second count would show that the title also tries
the profile route, and that route is then followed in every listing below. A mount of `rmcsave:` is **not** a write.

Also ask the owner, once: **on which screen** were the two settings changed in B-bis (the general settings, or the
screen before a match)? The same screen is used throughout.

### 2.3 The launches

Two settings only, those of B-bis: **difficulty (D)** and **match time (T)**. Before L1, choose for each launch a
pair of values and write them down. **No value of D or T is used twice** in the four pairs, and none equals the
starting values, nor the title's defaults where they are known: otherwise an old or default value could pass for a
new one. If the game offers too few levels of D,
T alone must follow the rule, and D is then not used to conclude. For L3, T is the shortest value this rule still allows. If the title asks whether to save, note its **exact words** and answer *no*, except in L1.

For every launch: `shot <run>-before`; start the game; `watch_saves <run>` in another terminal; play; close;
**wait for the process to end**; stop the watch;
`shot <run>-after`. The first act in the game is always to **read D and T and write them
down before changing anything**.

| Run | Read first | Then | Close |
|---|---|---|---|
| **L1**, positive control | the starting values | set pair 1, use the game's **own save** | after the save is confirmed on screen |
| **L2**, no match | pair 1 expected | set pair 2, do not save, leave the settings screen, stay in the menus 2 minutes | from the main menu |
| **L3**, completed match | what L2 left | set pair 3, do not save, play one match **to the final whistle**, go through its screens to the menu, wait 2 minutes | from the main menu |
| **L4**, match left | what L3 left | set pair 4, do not save, start a match, **leave it** from the pause menu, wait 2 minutes at the menu | from the main menu |
| **L5**, read-back | what L4 left | change nothing | from the main menu |

The owner says aloud, or notes with the time: settings changed, match started, final whistle, back at the menu,
close. If L1's values are not found in L2, **stop**: the positive control has failed and the rest cannot be read.

**L6, only on the owner's word**: a completed match with **no** setting changed. It tells whether the title
rewrites the file anyway, which L3 alone cannot.

A void launch is resumed from its `<run>-before` copy, on the owner's word only, the void state being kept aside:

```bash
mv "$EXP/saves" "$EXP/void-<run>" && cp -a "$EXP/snap/<run>-before" "$EXP/saves"
```

The new attempt takes a **new name** (`L3b`) for its copies, log and stderr. Check the restored folder:
`listing "$EXP/saves" | cmp - "$EXP/snap/<run>-before.tsv"` prints nothing. If a `shot` itself stops half-way, take it
again under a new name and **restore nothing** from the incomplete one.

### 2.4 What to compare

```bash
diff "$EXP/snap/<run>-before.tsv" "$EXP/snap/<run>-after.tsv" && echo "nothing written"
```

Three outcomes are kept apart: **nothing written**; **written, and the next launch shows the new values**;
**written, and the next launch shows the old ones**. The listing covers the whole root, so a write outside
`WCSettings0` shows too; an achievement unlocked in a match, for one, writes under `achievements/`. Below, *writes*
means that **`WCSettings0` changed**; any other file is reported apart. The watch gives the write's time to about one second; two writes within one second show
as one. Where two settings files are compared, only the number of differing bytes is noted
(`cmp -l <a> <b> | wc -l`), never their content. A differing file does **not** prove that a setting changed in
it: the read-back does.

### 2.5 Reading it

| Outcome | Reading |
|---|---|
| L2 and L4 write nothing; **L3 writes and pair 3 is read in L4** | consistent with the hypothesis: on the paths tried, a change is lost when the session ends without a completed match. Whether that is the original's behaviour is decided by §2.1's references |
| L3 writes, but L4 shows the **old** values | the title's own write did not carry the change. Stop, keep the files, report. To be weighed against §2.1's references before the word defect is used |
| only **one** of the two settings is found again | the two are treated apart; each is reported on its own |
| L5 shows values other than those of the **last launch that wrote** `WCSettings0` (pair 1 at the least) | the values come from somewhere not foreseen here: the title's defaults, or another file. Stop, report |
| L3 writes **nothing** | a completed match is not sufficient, as Trial 4 already suggested. What else Trials 4 and 7 had is NOT KNOWN. Report; one repetition on the owner's word |
| L2 or L4 **writes** | not seen in B-bis, which differs from both (it left one match and entered another). Record the moment and the screen |
| a value is found again with **nothing** written under `$EXP/saves` | the value is kept elsewhere, or the copy was not the folder in use. Check that the originals are unchanged, then stop |
| the title itself announces an automatic save, and L2 or L3 does not persist | the port does not do what the title announces. The strongest case for a defect these launches can give; the ruling is the owner's |

**Limits.** One launch per case: an outcome is an observation, not a rate. Two settings are tested, not all.
Competition progress is not tested. The close path is not modified, so whether a notice given to the title at closing
would make it save stays a **HYPOTHESIS**.

### 2.6 The reception grid

| Run | Pair set | Pair read at start | Files written: when, relative to which event | Title's words about saving | Close confirmed | Void? |
|---|---|---|---|---|---|---|
| L1 | | | | | | |
| L2 | | | | | | |
| L3 | | | | | | |
| L4 | | | | | | |
| L5 | | | | | | |

And once: step 0's counts; the screen used; the references of §2.1; originals, configuration and build unchanged.

---

## 3. Protocol `BUG-006` — every key, then keyboard and gamepad together

### 3.1 What is known

| | |
|---|---|
| **ESTABLISHED** | keyboard emulation is off by default (`mnk_mode` false, `src/input/mnk/mnk_input_driver.cpp:26`). With it on, the owner: *"Toutes les touches fonctionnent"* (Trial 6 session 2, F-077). The register does not take that for a check key by key (F-078) |
| **Owed** | the check of every command, and the behaviour with both devices, which has never been observed |
| **ESTABLISHED**, in the source | both devices belong to player one and are **merged**: buttons are added, the stronger trigger wins, and each stick axis takes the larger deflection (`src/input/state_merge.cpp`) |
| **ESTABLISHED**, in the source | the keys are read by **physical position**, named as on a US keyboard (`src/ui/window_sdl.cpp`) |
| **ESTABLISHED**, in the source | a combination must match **exactly**: while Shift, Ctrl or Alt is held, every key bound without it goes silent. Holding `W` and pressing `Shift+Up` therefore releases the stick |
| **ESTABLISHED**, in the source | an idle device always holds player one's slot, whatever is plugged in (`src/input/nop/nop_input_driver.cpp`). So *"New controller connected to slot 0."* appears in every session, and unplugging player one's pad sends the title **no** disconnection notice, emulation on or off |
| **NOT KNOWN** | which of its two reading routes the title uses (state or key events), and so whether pressing the same command on both devices counts twice in a menu |

### 3.2 The commands to check

24 commands on 30 keys or combinations; a 25th bind, Guide, is empty by default. The last column is the key at
the same place on a **French AZERTY** keyboard: use it if that is the owner's layout.

| Command | Key (US name) | On AZERTY |
|---|---|---|
| A | `;` or Space | M or Space |
| B | `'` or Backspace | ù or Backspace |
| X / Y | `L` / `P` | the same |
| Left trigger | `Q` or `I` | A or I |
| Right trigger | `E` or `O` | the same |
| Left / right shoulder | `1` / `3` (top row) | & / " (the same keys) |
| Left stick up, left, down, right | `W` `A` `S` `D` | Z Q S D |
| Left stick press / right stick press | `F` / `K` | the same |
| Right stick | the four arrows | the same |
| D-pad | Shift + the four arrows | the same |
| Back | `Z` or Tab | W or Tab |
| Start | `X` or Return | the same |

### 3.3 The sessions

One change per session. Each starts from a fresh copy of the saves: run `fresh_saves` before it. **Nothing is saved in the game.** The game must be in the foreground, with F4 closed.

| Session | `<MNK>` | Gamepad | Purpose |
|---|---|---|---|
| **A** | `--no-mnk_mode` | connected throughout, then the unplug test last | the reference: what each command does |
| **B** | `--mnk_mode` | **absent**, then plugged in last | each key on its own |
| **C** | `--mnk_mode` | connected from the start | both together |

**Before session B**, check that the default keys are in force; both commands must print nothing:

```bash
grep -nE 'keybind_|mnk_|deadzone|vibration' "$CAND/userdata/fifawc10.toml"
env | grep -E '^REX_(KEYBIND|MNK)_'
```

**Session A.** In each of these places: a menu, a long list, a match in attack, a match in defence, a set piece, the
pause menu. Press each command on the pad and write what it does, or *no visible effect*. This is the sheet B and C
are compared with. Last, in a menu: unplug the pad, wait 10 seconds, plug it in, try it.

**Session B.** With the same places and the sheet:

1. Every one of the 30 keys or combinations, one at a time: *same as the pad*, *another command*, *nothing*,
   *stuck*, or *needs a second press*. Both keys of a pair are tried.
2. Arrow alone, then Shift + the same arrow: right stick, then D-pad.
3. `W` held, then Shift + Up pressed, then released: the player should stop, then start again.
4. `W` and `D` together: a diagonal. `A` and `D` together: no sideways movement.
5. A direction **held** in a long list, on the left stick keys and on the D-pad keys: does it repeat, as on the pad?
6. `W` held while the window loses the focus; **release it while the window is away**, then come back: the player should
   be stopped. Press again: it should answer. (A key still held on return may start again through the system's own
   key repeat; that would not be a fault.)
7. Last, in a menu: plug the pad in. Do both answer, without a restart?

**Session C.** The expected column is a **reading of the source, not a result**. It holds **if the title reads the
state**; where key events would clearly give something else, the row says so:

| # | Action | Expected |
|---|---|---|
| 1 | each of the 24 commands, on the pad and then on the keyboard | the same effect |
| 2 | A held on the pad, then on the keyboard; release one | still held until both are released. *Key events*: a release is sent as soon as **one** is released |
| 3 | in a menu, A on both at the same moment, ten times; the same with Down | one step each time if the title reads the state; possibly two if it reads key events |
| 4 | movement on the pad, action on the keyboard; then the reverse | both take effect |
| 5 | left stick, same direction on both | full deflection |
| 6 | keyboard at full, pad **half** pushed the opposite way | the keyboard wins |
| 7 | both at full, opposite ways | **not predictable** in practice; write what is seen |
| 8 | `W` on the keyboard, pad to the right | a diagonal. *Key events*: two separate directions, up and right, as for `W` with `D` in B |
| 9 | trigger half pressed on the pad, then the same trigger on the keyboard | full, back to half when the key is released. *Key events*: a release is sent although the pad's trigger is still half pressed |
| 10 | pad untouched on the table, keyboard alone, one minute | the keyboard drives normally; a worn stick could add a drift, also present in A |
| 11 | a pad button **and** a key held, focus lost and regained | the pad's button is active again; the key, released while away, is not |
| 12 | F4 opened, pointer over it, both devices tried; F4 closed (never *Save to config*) | the game receives nothing while the overlay takes the mouse; both answer after. *Key events*: the **keyboard** still reaches the game with F4 open, the pad does not |
| 13 | an action that makes the pad vibrate, played on the keyboard | the pad vibrates |
| 14 | pad unplugged in the middle of a movement; keyboard; pad plugged in | the movement stops, the keyboard goes on, the pad answers again. *Key events*: no release is sent for the lost pad, so its direction may look **stuck** |

For the times of unplugging and plugging, on the machine:
`grep -nE 'SDL OnControllerDevice(Added|Removed)' "$EXP/log/<run>.log"`. The lines hold the pad's identifier: do not
send them as they are.

### 3.4 Reading it

| Outcome | Reading |
|---|---|
| in B, every key gives the pad's action | the check of the commands is **complete**, within the places visited |
| in B, a key gives another action, nothing, or sticks | first check the physical position (§3.2). If confirmed, an **implementation defect**, listed on its own beside the default-configuration one |
| a command with *no visible effect* on the pad too | **not verifiable** in this title at those places. Not counted as a success |
| in C, everything as expected | the coexistence is **observed to follow the source**, for one pad |
| in C, a difference from the expected column | recorded as seen. The same action is tried in A and B before anything is attributed to the merge |
| in B step 5, the pad repeats and the keyboard does not | expected **if** the title reads key events: the SDK repeats them for the pad only (`src/input/sdl/sdl_input_driver.cpp:447–466`, `src/input/mnk/mnk_input_driver.cpp:607–629`). A limit of the emulation, listed on its own |
| in C #3, two steps | the title reads key events. An effect of using both at once, to weigh in the choice below |
| after unplugging, the title shows nothing in A **and** C | expected from the idle device. Not caused by the keyboard emulation; reported to the owner as a separate observation |

**The definitive correction stays the owner's decision, after the sessions.** The options as they stand:

| Option | For | Against |
|---|---|---|
| the port turns `mnk_mode` on by default, a user's own setting still winning | the keyboard works at first start | both devices are always merged; any defect found in C reaches everyone |
| the launcher offers the choice and writes the configuration | explicit, reversible | nothing changes for someone who starts the game directly |
| the default stays off and is documented | no change | the anomaly's cause stays |

Moving to v0.15.0 does not decide it: the default is still off there and the merge is the same
(`docs/LOT-05C-A_SDK_STUDY.md` §7.7, `docs/LOT-05C-C_SDK_V0150_STUDY.md`). **`BUG-006` stays open until the chosen
correction is itself validated**, in a build started with no argument and no edited file, once with the keyboard
alone and once with both devices.

**Limits.** One pad model, one keyboard layout, player one only. A second pad, Windows and macOS are not covered. The
mouse stays off (`mnk_mouse` false).

### 3.5 The reception grid

| | A | B | C |
|---|---|---|---|
| commands: same / other / nothing / stuck / not verifiable (counts, and the list of all but *same*) | reference | | |
| repeat when held | | | |
| focus lost and regained | | | |
| pad unplugged / plugged in | | | |
| C's fourteen rows: as expected / different (what) | — | — | |
| close confirmed; void? | | | |

And once: the keyboard's layout; the pad's type; originals, configuration and build unchanged.

---

## 4. Independent counter-review

A separate agent, read-only, with no part in the writing, checked the first version (`12aee0b`) against the SDK's
source, the port and the registers, and ran the functions on made-up folders. **Verdict: favourable with reserves**;
nothing blocking for a document, four majors, two of them to fix before any launch. It confirmed the keys and positions, the merge,
the idle device, the vibration, the command line and R-139. All its reserves are treated; the second reading below
checked how.

| | Reserve | Treated |
|---|---|---|
| **R-140** (major) | the preparation could copy a link and expose the originals, nest a copy, or take a relative path | `prepare` and `fresh_saves`, §1.1 |
| **R-141** (major) | a value used twice could pass for a change that persisted | §2.3 |
| **R-142** (major) | Trial 4's evidence against the hypothesis was left out | §2.1, §2.5 |
| **R-143** (major) | session C's expectations assumed that the title reads the state | §3.3, §3.4 |
| **R-144** | the focus test depends on the system's key repeat | §3.3, B step 6 and C #11 |
| **R-145** | outcomes missing: one setting only, neither pair, another file written | §2.4, §2.5 |
| **R-146** | some readings were too strong for the owner's ruling (F-071) | §2.5 |
| **R-147** | steps missing for a run by hand | §1.1, §2.3, §3.3 |
| **R-148** | the surveillance script may refuse a pad with the keyboard, or stop at its deadline | §1 |
| **R-149** | the default keys were assumed | §3.3 |
| **R-150** | the 2014 manual's sentence was cut | §2.1, read again at the source |
| **R-151** | R-139 said "not affected" too firmly | F-109 §6 and M3-D's note; then replaced on the owner's correction of the same day: R-W2 already used the right folder |
| **R-152** | the roadmap still read "not started" without qualification | reworded |

### Second reading, ordered by the owner on 2026-12-24

Another agent, read-only, with no part in the writing or in the first review, checked the corrections on `fc08b2f`,
R-139 to R-143 first. **Verdict: favourable with reserves.** Confirmed: R-140, R-141, R-142. Confirmed in part: R-139
(faithful, but M3-D's copy accepted a link) and R-143 (two rows incomplete). R-144 to R-152: treated, R-145 in part. It
could not confirm the 2014 manual's sentence (R-150), read here from a public copy through an extraction tool. Its own
findings, treated after it and **not read again by a third party**:

| | Reserve | Treated |
|---|---|---|
| **R-153** (major) | M3-D's copy block, faced with a linked `userdata`, handed the game the original saves and still printed success | the block refuses links, M3-D §3.1; tried on made-up folders |
| **R-154** | the "neither pair" outcome was wrong when L3 and L4 write nothing | §2.5 |
| **R-155** | a pair could equal the title's defaults | §2.3 |
| **R-156** | Trial 4's third match leans against the hypothesis more than was said | §2.1 |
| **R-157** | two rows of session C lacked their key-event case | §3.3, #8 and #9 |
| **R-158** | leftovers in M3-D: "still to do for R", one copy per run, "configuration", the libraries of R, the count of saves | M3-D, header, §1.5, §3.1, §3.3, §3.4 |
| **R-159** | restoring after a half-made copy; `prepare`'s comment | §1.1, §2.3 |

**Not checked by anyone in the cloud**: `diag007.sh`, the launcher, the owner's folders and logs, the game.
