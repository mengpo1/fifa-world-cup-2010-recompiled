# Anomalies of the Linux port

Opened on the owner's instruction of 2026-12-10, after the control session of `docs/DECISIONS.md`
F-055: *"Recenser séparément les quatre anomalies suivantes."* Each gets its own entry, its own
identifier and its own state. **None is under investigation**: the owner has placed their correction
in LOT-05C (`docs/ROADMAP.md`), after LOT-05B, and nothing of that lot is started.

**What this register is for.** An anomaly here is something observed, by whom and on what, with what
is established kept apart from what is not. A cause is written only when it has been shown — a
suspicion is written as a suspicion (reserve R-16, F-054), and three of the four below have no cause
named at all.

| | What it is | Where it stands | Owner |
|---|---|---|---|
| **BUG-001** | audio crackle during the 3D scenes | open, **not patch 0011's** | LOT-05C |
| **BUG-002** | particles drawn in the wrong order | open, **not patch 0011's** | LOT-05C |
| **BUG-003** | grey haze and abnormal blur | open, **not patch 0011's** | LOT-05C |
| **BUG-004** | the `rmcsave:` error | open, **to be qualified** — Trial 2 is where | LOT-05B qualifies it, LOT-05C corrects it if it needs correcting |

---

## BUG-001 — Audio crackle during the 3D scenes

**Observed by the owner**, 2026-12-09, during Trial 1 on the eleven-patch candidate, in their own
words: *"Le son grésille dès que la 3D arrive"*; and of the commentary, *"Présent, intelligible dans
la bonne langgue mais grésillements"*. The menus' music they judged *"Présente et correcte"*; the
crowd, the reactions, the ball and the whistle *"Présents, défectueux"*; the synchronisation *"En
phase, sans coupure"*.

**Also present without patch 0011.** On 2026-12-10 the owner saw it on the pristine ten-patch
rebuild as well (F-055): *"Tous les défauts sont présnets"*.

| Established | Not established |
|---|---|
| it is there on the candidate and on the control, so **patch 0011 is not its cause** | **what its cause is.** Nothing has been looked into |
| the menus' music is judged correct and the crackle begins with the 3D scenes — the owner's own distinction | whether the two are the same sound path |
| it does not depend on a warm shader cache: the control's was empty | whether it depends on the audio hardware, the driver, the sample rate or the title's own data |

**It varies from run to run** (F-061, 2026-12-11). On the same binary as Trial 1, byte for byte, the
owner found that *"le son a l'air de moins grésiller"* — their own hedge. **This is recorded before any
correction is attempted**, so that a later *"it crackles less"* is not mistaken for proof of a fix.

> **Corrected on 2026-12-11 by the owner (F-062).** F-061 said that a difference between two runs of
> identical bytes *"cannot come from patch 0011 or from any code"*. **That is wrong**, and the owner
> said so: *"ne pas exclure une cause logicielle non déterministe au motif que les binaires sont
> identiques."* Identical binaries exclude a **deterministic** difference attributable to the code or
> to patch 0011. They exclude **nothing** about a race between threads, a dependence on timing,
> uninitialised memory or scheduling — every one of them a software cause, and every one of them able
> to vary at constant bytes. So the variation narrows nothing: a non-deterministic defect of this port
> or of the SDK remains open as a possible cause, beside the conditions and perception.

**Counted in the logs, and diagnosed from nothing** (F-054, F-055): the audio endpoint is named once
per run, *6 ch, 48000 Hz, format 0x8120; submitting 6 ch*; `[apu] XMA: Write to unknown register`
accounts for **89 % of the log on both runs**; the submission cycle, with its silence callbacks,
appears **ten times inside the first tens of milliseconds and never again**. These are counts. What
they bear on the crackle **has not been examined**, and examining it is LOT-05C's.

---

## BUG-002 — Particles drawn in the wrong order

**Observed by the owner**, 2026-12-09, Trial 1: *"Les paillettes qui tombent sont devant tous les
objets"*, and of the replays, *"Idem pour les ralentis"*.

**Also present without patch 0011** (F-055).

| Established | Not established |
|---|---|
| there on both builds: **not patch 0011's** | its cause. Nothing has been looked into |
| the falling confetti is drawn in front of everything, replays included | whether it is a depth test, a draw order, a blend state or a missing pass |

Upstream's own Vulkan work is where a comparison would start — the project already carries two
Vulkan fixes of its own, patch `0009` and patch `0010` (F-015, F-018, F-021) — and that comparison
is LOT-05C's, not this register's.

---

## BUG-003 — Grey haze and abnormal blur

**Observed by the owner**, 2026-12-09, Trial 1: *"il y a une brume grise lorsque les entraineurs
sont vus. Lorsqu'il n'y pas cette brume, la vue est floue et on distingue à peine les entraineurs.
La brume grise est présente dans les corners et lorsque l'on voit certains spectateurs"*, and
*"Idem pour les ralentis"*.

**Also present without patch 0011** (F-055).

| Established | Not established |
|---|---|
| there on both builds: **not patch 0011's** | its cause. Nothing has been looked into |
| the haze and the blur are **alternatives** on the same scenes, by the owner's description: where the haze is absent the view is blurred | whether they are one defect or two. **The register keeps them as one entry because the owner named them as one**, and splitting them is a finding LOT-05C may make |
| the scenes named: the coaches, the corners, some spectators, the replays | whether anything else is affected |

---

## BUG-004 — The `rmcsave:` error, to be qualified

**Read in the log**, not seen on screen. Trial 1, 2026-12-09, 62 s into the run — in the start-up
and the menus, **before the kick-off** (F-054):

```
[warning] [fs]   VFS: 'rmcsave:\' -> [no device]
[error]   [fs]   ResolvePath(rmcsave:\) failed - device not found
[warning] [krnl] [NtCreateFile] FAILED: path='rmcsave:\' -> 0xc000000f
```

and **117 ms later** the same log registers that very device:
`Registered symbolic link: rmcsave: => \Device\Content\1\`, unregistered 76 ms after that.

**It did not occur in the control session** (F-055). There the link is registered and unregistered
**twice** — at 14:16:28 and at 14:16:38 — with **no error at all**: the device existed before
anything asked for it.

**Across the four runs the port has had, read on 2026-12-10** on the logs already kept, with the
instrument of Trial 2 exercised on each (rule 9):

| Run | `rmcsave:` errors | registrations of the device |
|---|---|---|
| Trial 0, the keyboard run that reached only the menu (F-049) | **0** — the device is never named at all | 0 |
| Trial 0b, the gamepad run that went briefly into a match (F-050) | **0** | 2 |
| **Trial 1**, the full match (F-052) | **1**, on the **first** registration: the error at 11:35:21.106, the registration of `\Device\Content\1\` 117 ms later. The second pair, `\Device\Content\2\` at 11:54:35, drew **no error** | 2 |
| the control session, the first minutes of play (F-055) | **0** | 2 |

So the error struck **once, on one first registration, in one of the three runs that registered the
device at all** — and the run that never reached a match never named it. That is a count across four
runs, not a rate and not a cause.

**A fifth run, 2026-12-10: Trial 2's session A** (F-059). **0 errors, 2 registrations** — at 16:36:49
and at 16:36:58, the second being the moment the save was written, each registered then unregistered.
So **four of the five runs show no error**, and Trial 1 remains the only one that does.

**Kept open by the owner on 2026-12-10** (F-060): *"Maintenir BUG-004 ouvert jusqu'au verdict complet
de l'essai 2."* The qualification does not close on counts alone.

**A sixth run, 2026-12-11: Trial 2's session B — and the error is back** (F-061). One error, one
registration, and **the error falls 118 ms before the registration, the ordering of Trial 1 exactly**.
So **two occurrences in six runs**, both on a first registration, both before it.

**And this run gives the pairing that was missing**: the error fired **and the save written the day
before was found again** — no profile setup was asked for, and the file was read without being
rewritten. **In this session the error did not stop the title from reading back what it had saved.**

**A seventh run, the same day: session B-bis** (F-062). **One error, one registration, the error 119 ms
before it** — Trial 1's ordering a third time. So **three occurrences in seven runs**, each on a first
registration and each before it. In that session nothing was written to the saves at all, so the error
cannot be said to have prevented a write either. **The entry stays open**, as the owner ruled: Trial 2
has no complete verdict yet.

| Established | Not established |
|---|---|
| the error exists on the candidate, once, in one run | **whether it has any consequence.** Nothing is known of what the title wanted from `rmcsave:` |
| the control's run did not produce it, and registered the device twice instead | **why they differ.** The two runs are not comparable on this point: a full match and a return to the menu against the first minutes of play. **No cause is attributed, and it is not called a regression of patch 0011** (reserve R-16, F-054) |
| it is a class of error not seen in the first match, nor in either run of Trial 0 — none of which played a match to its end | whether it bears on saves at all |

**What qualifying it means**, and it is LOT-05B's work, not LOT-05C's: Trial 2 — save, close,
reload — is the trial about what the game writes and finds again. On the owner's instruction of
2026-12-10, each of its sessions records every `rmcsave:` line with its time **and whether an error
falls before the device is registered**, beside what the saves folder holds. Three outcomes are
provided for:

| | |
|---|---|
| the error appears and the saves persist | it is a probe before a mount, with no observed consequence. Qualified as noise, and closed as such unless something else shows |
| the error appears and a save is lost, late or duplicated | it is a defect of the save path. It stays open, with what Trial 2 saw, and LOT-05C takes it |
| the error does not appear at all | it is recorded as not reproduced in Trial 2's conditions, and stays open |

It is **not** qualified by this register, and no save path is read, changed or instrumented beyond
what Trial 2 already records.

**State on 2026-12-10, end of day: still unqualified.** Trial 2's session A was started and a machine
freeze interrupted it; the session is **void** and nothing of it is usable, `BUG-004` included
(F-057). The trial that qualifies this entry is the one that has to be run again, on the owner's
word.

---

## What is not in this register

The frame rate, the memory, the `E:\dvdini` errors of every run, the files the title probes for and
does not find — 62 of them in Trial 1, 35 under `d:\audiodata\` — and the one frame the renderer
declined to present. They are measurements and counts in the trials' records (F-054, F-055), and
none of them is an anomaly the owner has named. Trial 7 is where the frame rate and the memory are
judged.
