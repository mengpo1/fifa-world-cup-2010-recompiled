# LOT-05C — Local protocol for Trial 5's revalidation: the sound and the commentary

**Prepared 2026-12-24, in the cloud, on the owner's authorisation of that day (F-110). Nothing here has been run.**
It runs on the **owner's machine**, by the owner, and **every launch rests on the owner's word at the time**. No SDK
change is made or proposed for adoption, no XMA fix is back-ported, and no outcome below closes `BUG-001`.

Each statement is marked: **ESTABLISHED** (read in the sources, or recorded in the registers), **REPORTED** (the
owner's, not verified in the cloud), **HYPOTHESIS**, or **NOT KNOWN**. Source lines are those of the SDK at the pin
(`bd833a2`, v0.10.1); none of the project's patches but 0103 touches `src/audio`.

---

## 1. Three questions, three verdicts

Trial 5 asked one question: *"Is everything that should be heard, heard, in time with what is seen?"*
(`docs/LOT-05B_VALIDATION.md` §7). It is split here, and **one verdict never stands for another**.

| | Question | Who or what answers | Where |
|---|---|---|---|
| **T**, technical diagnosis | where does the crackle come from? | instruments: **AUDIO-01**, and the counter of patch 0103 | AUDIO-01's own mandate. This document only says how to read 0103 beside the ear (§6) |
| **P**, perceptive validation | does it sound right? | the owner's ear | §4 |
| **C**, functional validation of the commentary | does the commentary say the right thing, at the right time, in the right language? | the owner, event by event | §5 |

* A cause found (T) does not make the sound good (P).
* A sound judged good (P) does not find the cause: *"ne pas confondre la disparition d'un message d'erreur avec la
  résolution de sa cause"* (the owner) holds for a noise as well.
* A commentary that crackles can still be functionally right, and a clean one can be wrong. Crackle on the
  commentary is noted under P only.

### What is known

| | |
|---|---|
| **ESTABLISHED**, the result that stands (F-052) | menu music *"Présente et correcte"*; crowd, reactions, ball and whistle *"Présents, défectueux"*; commentary *"Présent, intelligible dans la bonne langgue mais grésillements"*; *"En phase, sans coupure"*; the game's volume settings **not tried** |
| **ESTABLISHED** | the crackle varies between runs of the same binary (F-061). A non-deterministic software cause is not excluded (F-062). So one session proves nothing either way |
| **ESTABLISHED** | it is also there without patch 0011 (F-055), and was heard again in M2-G and M3-C2 (**REPORTED**) |
| **ESTABLISHED** | **no build made so far carries a sound correction.** 0103 counts and changes nothing that is played; 0104 to 0107 are not about sound |
| **ESTABLISHED** | the log named a **six-channel** output, and the port submits six channels to it (`docs/ANOMALIES.md`, `BUG-001`) |
| **NOT KNOWN** | what the owner listens on, and how those six channels reach it. The commentary's level against the crowd may depend on it (**HYPOTHESIS**) |
| **NOT KNOWN** | how the original sounds on a console at the same moments. A repeated phrase, for one, may be the title's own |

*"Présents, défectueux"* was an answer offered as *a defect besides the crackle*; what else was wrong with the crowd, the
ball or the whistle was never said (F-052). §4 asks.

Another port, of another edition (0.0.0.2), has a public report (`docs/lot-05c-a/ports.md` §2, issue #22): in matches the
commentary plays lower in pitch and slower, *"with some crackle"*, the menu music being normal; its author found no host
underrun, and voices that do not go through XMA. **It is not transposed.** It is why §4 asks about pitch and speed,
and a reminder that inserted silence is one lead among others.

---

## 2. Two stages

| | Stage 1 — the reference | Stage 2 — the revalidation |
|---|---|---|
| **When** | with M4's sessions | after the owner has chosen a sound correction, or on the migrated SDK |
| **Build** | M4's, the diagnostic A-candidate: the runtime of the current candidate plus the three diagnostics 0101 to 0103 | the one that carries the correction, identified then |
| **What it gives** | a dated, graded state of the sound; the first event-by-event check of the commentary; the counter read beside the ear | P and C pronounced: **Trial 5's new result** |
| **Launches of its own** | **none**: it sits in M4's three sessions, if the owner agrees (§9) | four, one of them on the uncorrected build (§7); shared with the sessions that validate the correction |
| **Authorised?** | writing only; each launch on the owner's word | **no**. Neither a correction nor the migration is authorised |

**Why not simply play the trial again now?** Nothing that is played has changed since Trial 1. A new unfavourable
result would teach nothing, and a favourable one could be the variation of F-061. Stage 1 therefore **does not
replace Trial 5's unfavourable result**. It builds the yardstick that result lacked: a grade per scene, over three
sessions, to compare stage 2 with.

### 2.1 With AUDIO-01, so that no session is played twice

AUDIO-01's mandate and instruments are on the owner's machine. **Its text is not in this repository and the cloud has
not read it.** What the register says of it (F-102, C-5): find the origin of the crackle, record only the game's
audio stream, measure underruns and overruns, examine the queues and the execution delays, study the six-channel to
stereo downmix, examine the XMA hypotheses, and later assess upstream's #737 and #738. State: prepared, not run
(**REPORTED**, 2026-12-21). So:

| Subject | Owner of the question | The other one |
|---|---|---|
| origin of the crackle, queues, delays, downmix, XMA | **AUDIO-01** | this protocol measures none of it |
| recording the game's audio | **AUDIO-01** | this protocol records nothing |
| the count of spliced silence (0103) | read in **M4**, as its mandate says | used here (§6); available to AUDIO-01 |
| the grade by ear, per scene | **this protocol** | AUDIO-01 can use the sheet and its times instead of asking for them again |
| the commentary, event by event | **this protocol** | not in AUDIO-01's listed aims |

**One session may serve M4, AUDIO-01 and this protocol**, if the owner can answer yes to all of these:

1. AUDIO-01 runs on M4's build, with M4's command line;
2. its instruments only **observe**: they change neither the game, nor its files, nor the output device, nor a
   setting of the sound system, and the owner hears the game **directly**, not through the recording chain;
3. its scenes contain §3.3's, or can.

If one answer is no, or unknown, the sessions stay apart and AUDIO-01's does **not** count for P or C. Whatever was
heard in it is still noted, as an occurrence. If AUDIO-01 is run before M4, as the validated order allows, its
findings are read before stage 1: they may make some of it needless. Parts 1 to 3 of §3.3 are kept in
the three sessions in any case: without them stage 2 has nothing to be compared with.

**M5's sessions** need no sheet: the full A-candidate adds no sound correction to M4's. One line is enough: crackle
heard or not, and in which scenes.

| Count of launches | Separately | As arranged here |
|---|---|---|
| M4's sessions (three at least) | 3 | 3 |
| the sound's reference, three sessions | 3 | in M4's |
| the commentary, one full match | 1 | in M4's first session |
| the game's volume settings | 1 | at the end of M4's last session |
| AUDIO-01 | its own number, **NOT KNOWN** here | in M4's, if the three answers are yes |

---

## 3. Stage 1 — the sessions

The *Rules common to all of them* of `docs/LOT-05C-B_LOCAL_MANDATES.md` and M4's conditions apply unchanged: the
build's conformity, the surveillance, the depth setting imposed off, stderr kept. **This protocol adds no argument to
M4's command line**, chosen by the owner within M4's mandate. M4 stays first: a storm, a freeze or an unexpected stop ends the session, and what is on the
sheet by then is kept and marked *incomplete*.

### 3.1 What must not vary between the three sessions

| | |
|---|---|
| **the output** | the same device, the same connection, the same volume in the system and on the device. Write down once: headphones or speakers, and how many real channels |
| **the log level** | the same in all three. The recorded logs were made mostly of XMA register lines (89 % of them, F-054), which exist at **debug** level only and are written on the title's own path. Whether that writing weighs on the sound is a **HYPOTHESIS**, for AUDIO-01 and not for here |
| **other programs** | none playing sound, none loading the machine; the same power profile |
| **the saves** | the same starting copy for each session, never the originals. If M4's folder already has saves of its own, nothing more is needed. If a copy is passed instead: `--user_data_root` takes the **saves folder itself** (`pc/src/fifawc10_app.h:45`): with a copy of the whole `userdata`, the argument ends in `/saves` (R-139); the copy must hold no symbolic link (`prepare`, `docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md` §1.1) |
| **the match** | the same teams, stadium, match time, weather and commentary language in the three |
| **the game's volume settings** | as they stand, written down, untouched until §5.3 |

**The output on its own, before and after each session**: play one minute of a recording known to be clean, through
the same output at the same volume, the game closed. If it crackles, the fault is not the game's alone: P is void
for that session, and that is reported. If it is clean, that clears little: a stereo recording does not use the output
as the game's six channels do.

### 3.2 Marks and sheet

No announcement is asked for during play: F-052 showed that it costs too much with a pad in the hands. Marks are made
on a screen that waits, or with the match paused. The match is paused once in each half and at half-time; there, grade
*everything together* first, then the other rows from memory. An empty box is better than a guess.

```bash
# bash, in a second terminal, once per session. LOGS: the private folder that keeps M4's logs. SES: S1, S2 or S3.
export LOGS=... SES=S1
mark() { [ -d "${LOGS:?}" ] && [ -n "${1:?a part}" ] && echo "$(date '+%F %T') $1" | tee -a "$LOGS/${SES:?}.marks"; }
```

Typing there takes the focus from the game. What the game then does is NOT KNOWN here: try it once in the menus of S1. If
it is a nuisance, write the times by hand and enter them in the file afterwards, one `YYYY-MM-DD HH:MM:SS part` a line.

**The counter of §6 is read only after the three sheets are finished**: S1's figures would influence the ear in S2.
M4's own surveillance is not concerned and is read when M4 needs it.

### 3.3 The scenes, in this order

| Part | Mark, and when | What is heard | S1 | S2 | S3 |
|---|---|---|---|---|---|
| 1 | `menus`, on the main menu | menu music, two minutes, moving through the menus | yes | yes | yes |
| 2 | `prematch`, on the last screen before the match | the teams' entrance, the anthems if any, the presentation | yes | yes | yes |
| 3 | `half1`, with the match paused just after the kick-off | the first half, with at least one replay | yes | yes | yes |
| 4 | `half2`, paused just after the restart | the second half | yes | — | — |
| 5 | `after`, on the first screen that waits after the final whistle | what follows, back to the menus; two minutes | yes | — | — |
| 6 | `settings`, in the settings screen | §5.3 | — | — | yes |
| — | `pause` at **every** stop to write; then the part's own mark again when play resumes | nothing is graded | | | |
| — | `close`, just before the window is closed | does any sound go on? | yes | yes | yes |

S1 plays a **full match**, for the commentary. S2 and S3 may be left at half-time as far as the sound is concerned;
if M4 needs them longer, they go on, and the rest is noted too. Parts 1 to 3 are what is compared between sessions.

**Time**: about the match's length plus fifteen minutes for S1, half of it plus fifteen for S2 and S3 (an estimate; the
original budget of Trial 5 was twenty minutes, with no full match). Check it against the surveillance's own deadline before starting.

---

## 4. P — the perceptive sheet

**Crackle**, one grade per box: **0** none heard; **1** a few, one must listen for them; **2** frequent, they do not
prevent following; **3** they spoil listening. Otherwise a letter: **A** the sound should be there and is **absent**; **N** there was no
occasion to hear it; **?** not sure, which is an answer. A number therefore also says that the sound is present.

| Sound | menus | prematch | half1 | a replay | half2 | after |
|---|---|---|---|---|---|---|
| music | | | | | | |
| crowd, and its reactions | | | | | | |
| ball, post, whistle | | | | | | |
| commentary | | | | | | |
| stadium announcer, if there is one | | | | | | |
| everything together | | | | | | |

Then, once per session, *yes / no / not sure*, with the part and the time if it is known:

| | |
|---|---|
| does the crowd **react** to play: a chance, a goal, a foul? | |
| anything **else** wrong with the crowd, the ball or the whistle, besides the crackle? In the owner's words | |
| a **dropout** (a hole in the sound), told apart from a crackle | |
| a voice or a music **slower, faster, lower or higher** than natural | |
| a **loop** that does not end, or a sound cut short | |
| a sound **early or late** on the image: the whistle, a shot, a goal | |
| the **balance**: is the commentary easily heard over the crowd? | |
| a sound that goes on **after** the window is closed | |
| the crackle's character, in the owner's words (clicks, tearing, regular or not) | |

**Comparing**: part by part, the three grades side by side, **never averaged**. The spread between S1, S2 and S3 is
itself the result: it says how large a change must be before stage 2 may call it an improvement.

---

## 5. C — the commentary, event by event

### 5.1 Conditions

Written down before S1: the commentary language shown by the game, and the one the owner expects. S1's full match
gives the sheet; an event it did not bring is looked for in S2 and S3, without being provoked at the cost of M4.

### 5.2 The sheet

For each event: **said** (yes / no), **right** (the right event, team, player, score), **in time**, **whole** (not
cut or overlapped), and the words if they are wrong. *Not met* is written as such and **is not a success**. The second column is a **HYPOTHESIS** drawn from football,
not from this title.

| Event | Expected in a full match | Said | Right | In time | Whole |
|---|---|---|---|---|---|
| introduction: teams, stadium | always | | | | |
| kick-off | always | | | | |
| a named player on the ball | always | | | | |
| a shot, a save | nearly always | | | | |
| a goal, then the score | not always | | | | |
| a foul, a card | not always | | | | |
| a corner, an offside | not always | | | | |
| a substitution | on the owner's action | | | | |
| half-time and the restart | always | | | | |
| the final whistle and the result | always | | | | |

And once: the language is the expected one, throughout; long silences while play goes on; the same phrase repeated,
with how many times. A repetition or a silence is **recorded, not called a defect**: the original's behaviour is
NOT KNOWN (the rule of F-071). An *always* event without a word about it is reported to the owner in the same way.

### 5.3 The game's volume settings (S3 only, last)

Trial 1 left them untried. Once the rest of S3's sheet is finished, write the starting values, then, for **each**
volume the game offers (which ones is NOT KNOWN here): set it to its lowest, return to where it can be heard, listen
for thirty seconds, set it back. Note whether that sound, and only that one, goes away:
**as it says / otherwise / not sure**, one answer per volume.

**And which sounds still crackle when the others are off.** That sorts the crackle by layer with the ear alone, and
is handed to AUDIO-01; it names no cause. The values are put back at the end and the game's save is not used. The
title may write its settings by itself (F-069), which is one more reason to work on a copy and to do this last.

---

## 6. Reading 0103's counter beside the ear

M4's build counts the chunks of silence that the audio callback inserts when the title has no frame ready. One chunk
is 256 samples at 48 kHz, 5.33 ms.

**What the count can and cannot say** (ESTABLISHED, in patch 0103 and the pin's sources):

| | |
|---|---|
| a line covers five seconds **or more** (a blocked audio worker lengthens it), and comes **only if** silence was inserted | a session without a line had none, in every window that ended |
| **the line of session totals is not written when the window is closed** (**R-170**) | it is written by the audio system's shutdown, and closing the window leaves through `TerminateTitle`, then `_Exit(0)`, without it (`src/ui/rex_app.cpp:525–538`). **Its absence means nothing.** Read the running totals at the end of the **last periodic line**; the last seconds before the close are not counted |
| it sees one mechanism | silence inserted **before** the sound leaves the game. It sees neither a decoding fault, nor the mix, nor what the sound system does afterwards |
| a line gives a window, not an instant | it can agree with a scene, not with one click |

After the three sheets are finished, on the machine, for each session (`LOG` is that session's game log):

```bash
splices() (  # splices <log> <marks>: inserted silence per part. Not for a session that crosses midnight.
  [ -s "$1" ] && [ -s "$2" ] || { echo "STOP: log or marks missing or empty"; exit 1; }
  awk 'function sec(h,  a) { split(h, a, /[:.]/); return a[1]*3600 + a[2]*60 + a[3] }
       function seen(p) { if (!(p in known)) { known[p] = 1; order[++k] = p } }
       NR == FNR { if (NF < 3) next; n++; at[n] = sec($2); name[n] = $3; seen($3)
                   if (n > 1) time[name[n-1]] += at[n] - at[n-1]; next }
       /\[audio-underrun\] last / {
         t = sec(substr($2, 1, 8)); match($0, /last [0-9.]+ s: [0-9]+/)
         split(substr($0, RSTART, RLENGTH), w, " "); from = t - w[2]; part = "(before the first mark)"
         for (i = 1; i <= n; i++) if (at[i] <= from) part = name[i]; else if (at[i] <= t) part = part " -> " name[i]
         seen(part); lines[part]++; chunks[part] += w[4]; total += w[4] }
       END { for (i = 1; i <= k; i++) { p = order[i]
               printf "%-28s %4d line(s) %6d chunk(s)", p, lines[p], chunks[p]
               if (time[p] > 0) printf "  in %5.1f min: %7.1f per min", time[p] / 60, chunks[p] * 60 / time[p]
               print "" }
             printf "%-28s %18d chunk(s)\n", "total of the lines", total }' "$2" "$1"
)
splices "$LOG" "$LOGS/$SES.marks"
grep -F '[audio-underrun] last' "$LOG" | tail -1 | grep -o 'totals:.*'          # the running totals
sed -n "s/.*audio endpoint '.*': \([0-9]* ch, .*\)/\1/p" "$LOG"                  # the output, without its name
grep -E '\[(warning|error)\]' "$LOG" | grep -iE 'xma|audio|ffmpeg|SDL_' | grep -vcF '[audio-underrun]'   # sound messages
```

A line whose window straddles a mark is shown as `prematch -> half1` and belongs to neither. The *total of the lines*
must equal the *silent after the start* of the running totals; if not, report it and use neither. **Compare the rates per
minute**, never the raw counts: the parts have different lengths. `pause` is left out.

The grade below is that of *everything together*. A replay has no mark, so it is not compared with the counter.

| The three sessions, part by part | Reading |
|---|---|
| crackle, and a **higher rate in the parts graded higher**, in all three | **consistent** with the hypothesis that the crackle is inserted silence; not a proof. Why the title was late stays AUDIO-01's question |
| the same, but in one or two sessions only, or without relation to the grades | nothing is concluded. Reported as it is |
| crackle in a part, and no silence inserted there | inserted silence does **not** explain the crackle of that part. The other leads stay: decoding, mix, downmix, sound system |
| no crackle in a part, and silence inserted there | silence can be inserted without being heard: a threshold, useful to AUDIO-01 |
| no crackle and no silence in a part, while others crackle | the expected contrast. It counts with the first two rows, not alone |
| no crackle anywhere, in the three sessions | **not a correction**: nothing was corrected. The variation of F-061, or the conditions. Reported to the owner |

---

## 7. Stage 2 — what would make a revalidation

Written now so that the criteria come before the result. It needs a chosen correction, its own authorisation, and a
build identified as conforming.

* **The same** output, volumes, match, scenes, log level and sheets as stage 1. If the output has changed, stage 1
  is no yardstick any more, and is redone or set aside.
* **Three sessions** on the corrected build, parts 1 to 3 each time, one full match among them, and §5.3 once.
* **A fourth, the return**: parts 1 to 3 on the uncorrected build, the same day, before or between the others. If it does
  not crackle that day either, three clean sessions show nothing.

The verdicts are read **from the top; the first that applies is the one**.

| P | Condition |
|---|---|
| **inconclusive** | the return does not crackle; or a session is void or incomplete; or a **?** on *everything together*. The session is played again only on the owner's word |
| **favourable** | *everything together* graded **0** in every part of the three sessions; music, crowd, ball and whistle, commentary present (no **A**); the crowd reacts; no dropout, wrong pitch or speed, endless loop, late sound, or sound after the close; each volume setting does as it says |
| **with a reserve** | no part worse than at stage 1, every part that crackled there graded lower, and no other fault than the crackle. **Improved is not corrected.** The owner decides |
| **unfavourable** | anything else |

| C | Condition |
|---|---|
| **favourable** | every *always* event said, right, in time and whole; the expected language throughout; the other events right each time they were met, those never met listed as **not verified** |
| **unfavourable** | the commentary absent, or in another language; or the same event wrong, late or cut in two sessions. For the end of a match that takes a second full match |
| **to be confirmed** | anything else: a fault met once, an *always* event passed over in silence. Reported to the owner, who decides whether it is played again |

**Trial 5 is revalidated only if P and C are both favourable, by the owner's word.** `BUG-001` is decided apart, with
T in hand: if P is favourable and the cause is not known, the crackle is *no longer heard*, not *explained*.
If C alone is favourable at stage 1, it is recorded as **observed**, and checked again at stage 2: a correction may
touch the voices too, and by which path they are decoded in this edition is NOT KNOWN.

---

## 8. What comes back, and what stays

**To send**: the sheets and grades (at stage 1 they are observations, not verdicts), what `splices` prints, the running
totals, the count of sound messages, the output's channels and rate, headphones or speakers, each session's duration and close, and the owner's words.

**To keep on the machine**: logs, marks, saves, any recording (**game data**), folder paths, and the **name of the
audio device**, which the raw log line contains.

| | S1 | S2 | S3 |
|---|---|---|---|
| clean recording, before / after | | | |
| grades, *everything together*: menus / prematch / half1 | | | |
| the *yes* and *not sure* of §4 | | | |
| sounds absent (**A**), crowd reacting | | | |
| commentary: right / wrong / not met (counts) | | | |
| volume settings | — | — | |
| chunks per minute in menus / prematch / half1; running total | | | |
| close confirmed; void or incomplete? | | | |

**Limits.** One machine, one output, one listener who knows which build is running. Grades by ear are not a
measurement. Linux only: Windows and macOS have other sound systems and are not covered.

---

## 9. To be settled by the owner before S1

| | Question | Proposed |
|---|---|---|
| **a** | AUDIO-01's three conditions (§2.1): can it share M4's sessions? | share them if the three answers are yes; otherwise keep them apart |
| **b** | the threshold of *P favourable* (§7) | no crackle heard in three sessions, the return session crackling |
| **c** | stage 1 in M4's sessions, rather than a new Trial 5 now | yes: no launch is added |

---

## 10. Independent counter-review

A separate agent, read-only, with no part in the writing, checked the first version against the SDK's source, the patches
and the registers, and ran the functions on made-up logs. **Verdict: favourable with reserves**, nothing blocking, ten
majors. It confirmed R-170, what 0103 counts and prints, the quotations and the separation of T, P and C. All its
reserves are treated in this version, **which it has not read again**.

| | Reserve | Treated |
|---|---|---|
| **R-171** (major) | *P with a reserve* could be out of reach | §7 |
| **R-172** (major) | a clean return session led to *unfavourable* | §7, *inconclusive* |
| **R-173** (major) | P did not check that the sounds are present | §4, §7 |
| **R-174** (major) | C had a gap, and labels without a source | §5.2, §7 |
| **R-175** (major) | the volume settings had no criterion | §5.3, §7 |
| **R-176** (major) | counts were compared between parts of different lengths | §6, rates; `pause` |
| **R-177** (major) | `splices` could answer zero on an empty marks file | §3.2, §6 |
| **R-178** (major) | names and saves at odds with M4's text | §3, §3.1, §3.2 |
| **R-179** (major) | stage 2 takes four launches, not three | §2, §7 |
| **R-180** (major) | the path of the voices was presumed | §1, §7 |
| **R-181** | a quotation, an omission of F-052, the build's description | §1, §2, §4 |
| **R-182** | marks at moments that cannot be paused; the sheet's weight; no time budget | §3.2, §3.3 |
| **R-183** | S1's counter could influence S2 | §3.2 |
| **R-184** | the reading table was incomplete, the window's length inexact | §6 |
| **R-185** | the clean recording proves little; stage 1 must not be shortened too far | §2.1, §3.1 |
| **R-186** | Trial 5's count of sound messages was missing; stage 1 has no verdict | §6, §8 |
| **R-187** | the registers presented a proposal as settled | roadmap, M4's note |

**Not checked by anyone in the cloud**: AUDIO-01's mandate, the launcher and the surveillance, the owner's logs, the game.
