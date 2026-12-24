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
| **BUG-001** | audio crackle during the 3D scenes | open; present without patch 0011, so **not introduced by it**; the patch's influence on it was **not measured** (R-38) | LOT-05C |
| **BUG-002** | particles drawn in the wrong order | open; present without patch 0011, so **not introduced by it**; the patch's influence on it was **not measured** (R-38) | LOT-05C |
| **BUG-003** | grey haze and abnormal blur | open; present without patch 0011, so **not introduced by it**; the patch's influence on it was **not measured** (R-38) | LOT-05C |
| **BUG-003a** | excessive haze — a subdivision of `BUG-003` (F-102) | open; tracked and validated on its own | LOT-05C |
| **BUG-003b** | generalised blur and depth of field — a subdivision of `BUG-003` (F-102) | open; tracked and validated on its own | LOT-05C |
| **BUG-004** | the `rmcsave:` error | open; Trial 2 is complete and **no consequence of it has been observed**. Qualifying it is the owner's | LOT-05B qualified it, LOT-05C corrects it if it needs correcting |
| **BUG-005** | settings changed in session are not persisted | open, **established on both sides** — in the game and on disk | LOT-05C |
| **BUG-006** | the keyboard does not respond | **open — requalified by the owner on 2026-12-12 as a DEFAULT-CONFIGURATION DEFECT, *"dans le périmètre effectivement testé"*.** Kept open **until its definitive correction is validated**. The reserve on the **exhaustive command validation stands**, and LOT-05C is to verify **keyboard/gamepad coexistence** | LOT-05C |
| **BUG-007** | repetitive guest access violations at `0x00000004` on thread `0xF800002C` | **open**, and the owner has classed it **critical priority** | LOT-05C, **first in order of priority** |
| **BUG-008** | `BaseHeap::Release failed because address is not a region start` | **open** — created by the owner on 2026-12-12 (F-086): a **technical memory-management anomaly to investigate**, **no functional consequence observed**, **criticality not yet established**. **No link with `BUG-007` is presumed** | LOT-05C, and it joins the SDK comparative study as the **eighth** anomaly |

**All eight passed into the scope of LOT-05C on 2026-12-12, when LOT-05B was closed** (F-090) — the
owner: *"BUG-001 à BUG-008 restent ouvertes et sont transférées dans le périmètre de LOT-05C.
BUG-007 conserve sa criticité."* **The closure of the lot closed none of them**, and the last column
above, where it still names LOT-05B or a condition, is to be read with that transfer. LOT-05C is
**not started**.

**Update of 2026-12-13 — LOT-05C-B (F-093 to F-095). ALL EIGHT STAY OPEN.** LOT-05C has started:
its study was submitted (F-092) and the owner validated its arbitrages (F-093). What the lot adds is
**instruments and hypotheses, built as SDKs and not yet run with the game**; nothing below is a
finding about the game, and *"ne pas confondre la disparition d'un message d'erreur avec la
résolution de sa cause"* — the owner — applies to every row:

| | Added on 2026-12-13 | Status of the link | Tested by (`docs/LOT-05C-B_LOCAL_MANDATES.md`) |
|---|---|---|---|
| `BUG-001` | patch 0103 counts the silence spliced into playback | **hypothesis**: that the crackle is spliced silence | M4/M5, three sessions at least |
| `BUG-002` | — | — | M3 (a capture) |
| `BUG-003` | patch 0104 (`87bf97d2`); the settings `gamma_render_target_as_unorm16` and `render_target_path_vulkan` | **hypothesis**, for the **haze** only; the **blur** is judged apart | M2 **before** M5; M3 |
| `BUG-004` to `BUG-006` | nothing | — | — |
| `BUG-007` | patch 0101 records the first unclaimed fault with its host PC, module and file offset (from which the guest function is inferred offline), guest `lr`, registers and thread, once; the loop is unchanged | the PC is the discriminator; camillerobin's `sub_82050908` is a **lead**, not shown to be ours | M4/M5 (only a recurrence says anything), M1, M7 |
| `BUG-008` | patch 0102 adds the region, thread, `lr` and host callers to each refusal; patch 0105 (`4c26323f`) | **hypothesis**: title-owned APCs freed with the system heap | M4 (0102 alone), then M5 (with 0105) |

**Addendum of 2026-12-13 evening (F-097). ALL EIGHT STAY OPEN.** After the review the owner had
an **experimental** patch prepared, `patches/rexglue-sdk-experimental/0201-…`: the EDRAM-wrap
setting camillerobin turns off on our edition. It is **outside the A-candidate, off by default
(the SDK's behaviour) and has not been tried**. It bears on `BUG-003` only as a **weak lead**:
camillerobin's symptom is a **black** screen (half-time, replays, training ground), not haze or
blur, and only the scenes overlap. Reserves R-41 and R-43 narrowed 0101 and 0106; R-42 and R-45
added the instruments M4 needs to read a `BUG-007` report and to know that a candidate is
comparable. Nothing here is a finding about the game.

**`BUG-004` and `BUG-005` are kept distinct, and no causal link between them is established** — the
owner, 2026-12-11. They touch the same area of the title, the save device, and that is not a reason
to join them: one is an error line whose consequence nobody has seen, the other a loss the owner saw
and the listings measured.

---

## BUG-001 — Audio crackle during the 3D scenes

> **2026-12-24 (F-110)**: a local protocol is written for the sound and the commentary,
> `docs/LOT-05C_PROTOCOL_TRIAL-5_SOUND.md`; the diagnosis of the cause stays AUDIO-01's. Neither is run. **Open.**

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
| there on both builds, so **patch 0011 did not introduce it**. Whether the patch changes its intensity or its frequency was **not measured** (R-38) | its cause. Nothing has been looked into |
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
| there on both builds, so **patch 0011 did not introduce it**. Whether the patch changes its intensity or its frequency was **not measured** (R-38) | its cause. Nothing has been looked into |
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
before it** — Trial 1's ordering a third time. In that session nothing was written to the saves at all,
so the error cannot be said to have prevented a write either.

**An eighth run: session C** (F-063). One error, one registration, **118 ms before it**. So **four
occurrences in eight runs**, every one of them on a first registration and before it.

**What the complete Trial 2 shows of it** (F-063), and it is the qualification the register was
waiting for:

| | |
|---|---|
| the error appeared in | **4 of the 8 runs** |
| the one write that happened | **session A — in a run without the error** |
| the profile read back successfully | in **two runs with the error**, sessions B and C |
| so | **no consequence of the error has been observed** on what the game saves or finds again. By the first branch above, that is *noise, with no observed consequence* |

**It is left open all the same**: closing an entry is the owner's act, as opening it was, and what is
recorded here is the evidence, not the closure.

> **And the owner's caution, 2026-12-11** (F-064): *"Ne pas assimiler l'absence de conséquence
> observée de BUG-004 à une absence générale de conséquence."* So the sentence above means what it
> says and no more: **in the eight runs watched, on the paths those runs took, no consequence was
> seen.** It is not a statement that the error is harmless. Nothing was observed of what it may do to
> a save made inside a competition, to a second profile, to a memory unit absent or full, or to any
> path no session has walked. Trial 3 is the first that writes inside a competition, and it watches
> this error too.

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

**A ninth run: Trial 4, 2026-12-11** (F-069). **One error at 18:42:33.809, the device registered
119 ms later**, and **three** registrations in the session — 18:42:33, 19:08:23, 19:22:39 — each
registered then unregistered within 80 ms. Trial 1's ordering a **fifth** time, so **five occurrences
in nine runs**, every one of them on a first registration and before it.

**And this run is the first in which the error is followed by a write the owner did not ask for**: the
third mount, at 19:22:39, replaced the settings container (see `BUG-005`). The error fell **40 minutes
earlier**, on the first mount, and nothing connects the two beyond their both being in one session.
**No consequence is attributed to the error here either** — and that still means *on the paths these
nine runs took*, the owner's caution of F-064 unchanged.

---

## BUG-005 — Settings changed in session are not persisted

> **2026-12-24 (F-109)**: a local protocol is written, `docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md` §2. Not run. **Open.**

**Created on the owner's instruction, 2026-12-11** (F-063): *"Créer BUG-005 : absence de persistance
des modifications de réglages effectuées en cours de session."*

> **Narrowed on the owner's instruction, 2026-12-11** (F-066): *"Maintenir BUG-005 ouvert en
> distinguant la sauvegarde explicite, désormais validée, des modifications de réglages non
> persistées lors de l'essai 2."* So the entry has **two halves, and only one of them is a defect**:
>
> | | |
> |---|---|
> | **the explicit save — VALIDATED, not a defect** | the game's own save function **writes and the write is read back**. Trial 3 used it: 4 files written, the settings file rewritten with new content, and after a restart the owner found the settings in place (F-065). This half is **closed as working**, and the register says so rather than leaving it implied |
> | **a setting changed without it — THE DEFECT, still open** | in session B-bis the owner changed the difficulty and the match time, no save function was invoked, and **nothing was written** — not during the session, not at the deliberate close — so the change was lost, confirmed in the game by session C (F-062, F-063) |
>
> **What is therefore still unknown**: whether the title is *supposed* to write a settings change by
> itself or at exit, and whether a console's own shutdown would have done it. No cause is attributed.

**Confirmed again during Trial 4, 2026-12-11** (F-069), by the owner, unprompted: *"la difficulté et
la durée des matchs correspondent bien aux paramètres que j'avais précédemment modifiés. Les deux
réglages ont donc été conservés après redémarrage."*

| | |
|---|---|
| What this adds | the **two settings named in this entry** — the difficulty and the match duration, the very ones session B-bis lost — are now **in effect across a further restart**, seen in the game by the owner |
| What wrote them | the **explicit save of Trial 3, session 1**, and nothing else. It is the only settings write on record since B-bis: the file on disk is `WCSettings0 20261211153152`, written at 16:34 on 11 December, and no other has appeared since (F-065) |
| **A reading, stated so it can be corrected** | since B-bis wrote **nothing** (F-062), the values now persisting **cannot** descend from that session's change. They must have been set again at some point before Trial 3's explicit save, and that save is what carried them. The owner's *"précédemment modifiés"* is taken to mean those settings as they stood when the save was made, not the lost B-bis write itself |
| What it does **not** change | the entry **stays open**. The half that is validated — the explicit save — is confirmed once more; the half that is the defect — a change made without invoking that save — is untouched by this observation, and nothing here reopens or closes it |

**Established on both sides, and they agree.** In session B-bis the owner changed **the difficulty and
the match time**, and in session C — a fresh start, nothing modified before the state was observed —
they reported: *"Le profil est conservé. Mais le reste est perdu (difficulté + durée)"*.

| Established | Not established |
|---|---|
| **on disk**: B-bis wrote **nothing**. 2 save files before and after, not one byte, size or mtime changed, and the settings blob still carries the hash and mtime session A gave it (F-062) | **why** the title does not write them. Nothing has been looked into |
| **in the game**: session C shows the two settings gone, by the owner's own observation (F-063) | whether the title would write them elsewhere — at a console dashboard shutdown, or at a moment no session reached |
| the changes **held in memory** within B-bis, across leaving one match and entering another | whether any other kind of setting, or any other saved state, is affected. Only these two were tried |
| **what does persist**: the profile, written by session A at its creation, and found again on 11 December across a restart and a new day (F-061, F-063) | — |
| the save device was mounted **once** in B-bis, where session A's **second** mount was the moment of its write | — |

**A candidate mechanism, named and not asserted**: the close path runs
*Window closing, shutting down… → TerminateTitle → Execution complete →* **hard exit**, 201 ms end to
end, with no save written in it (F-049, F-062). A title that meant to write its settings at shutdown
would not get the chance. **This is a hypothesis for LOT-05C to test, not a finding.**

### Trial 4, 2026-12-11: the title wrote a settings file that nobody asked it to (F-069)

The owner was asked directly, because the listings showed a write where none had been requested:
**"Non je n'ai pas sauvegardé."** No save function was invoked in the session at all.

| Established | |
|---|---|
| a settings container **was written mid-session** | `WCSettings0 20261211181605`, 494 349 B, **mtime 19:22:39**, with its 328-byte header — on the **third** mount of the save device, **6 seconds before the owner announced the end of the second match** |
| the previous one **was deleted** | `WCSettings0 20261211153152`, the one Trial 3's explicit save had written, is **gone** — container, blob and header |
| the content is **not** a copy of it | same size to the byte, **different sha256**: `bb77baad…` before, `7617b30d…` after |
| the first two mounts wrote nothing | 18:42:33 and 19:08:23 left every file's size, mtime and hash untouched |
| the **competition** save was not touched | `Tournament0 20261211153309` byte for byte identical, before and after |
| the name is **not** the write time | it reads 18:16:05 where the write is 19:22:39. Trial 3's two files read the same way — `15:31:52` written at 16:34, `15:33:09` at 16:35 — so **the name carries a UTC stamp minted minutes before the write**. A reading of three files, not a fact about the title's code |

> **The owner's ruling on it, 2026-12-11** (F-071): *"Consigner l'enregistrement automatique observé
> pendant l'essai 4 dans BUG-005, sans conclure à un dysfonctionnement tant que le comportement
> attendu du jeu original n'est pas établi."*
>
> So the write above is **recorded and not judged**. It is **not** called a malfunction, a defect, a
> regression or an anomaly of this port, and nothing here says the title should or should not have
> written it. **A console title that saves its settings at a match boundary may be doing exactly what
> it was built to do** — and what the original on its own hardware does at that moment is **not
> established**, by this campaign or by anything it has read. Until it is, the write is a **behaviour
> on record**, no more.
>
> **What would establish it** belongs to LOT-05C, which the owner has already widened to the save
> anomalies with a comparison *"du comportement des sauvegardes avec celui du jeu original et des
> autres portages, lorsque des références exploitables sont disponibles"* (F-063). This write is now
> one of the behaviours that comparison has to settle.

**What this changes in this entry, and it is one thing only.** The box above said in so many words
that it was **unknown** *"whether the title is supposed to write a settings change by itself or at
exit"*. That is no longer unknown in one direction: **the title does write a settings file by itself,
mid-session, at a match boundary.** The capability exists and has now been seen. Whether it *should*
is the separate question the owner has just reserved, above.

| Established | Not established |
|---|---|
| the title writes settings **unprompted**, and deletes the file it replaces | **what the new blob contains.** It was not read, and the old one no longer exists to compare against — so whether anything of the owner's settings changed in it cannot be said |
| it did so at a match boundary, on a mount of its own making | **why B-bis wrote nothing.** A change was made there, no save was invoked, and not one byte moved (F-062). The two sessions now differ on a behaviour known to exist, which is a sharper question than before and not an answer |
| the competition save was left alone while the settings one was replaced | whether the write is a save of the settings *as changed*, a rewrite of them *as they already were*, or something else entirely |
| the write fell **6 s before the owner announced the end of a played match** | **what the moment is.** In session B-bis the owner left one match and entered another — a boundary of a kind — and nothing was written. Whether a *completed* match differs from a *left* one for this write is a **question raised by the two sessions, not an answer**: nobody has tested it, and no cause is attributed |

**The entry is neither closed nor reopened by this.** The validated half — the explicit save — is
untouched; the defective half — a change made without invoking that save — is not explained, and
**no cause is attributed and no mechanism asserted**. The candidate mechanism named below (a close
path that writes nothing) is also untouched: a write at a match boundary is not a write at exit.

**Distinct from `BUG-004`** and with **no causal link established** — the owner's instruction. The
error of `BUG-004` fired in sessions B, B-bis and C alike, and the profile was read back fine in two
of them; the loss here is of writes that were never attempted on disk.

---

## BUG-006 — The keyboard does not respond  *(provisional)*

> **2026-12-24 (F-109)**: a local protocol is written, `docs/LOT-05C_PROTOCOLS_BUG-005_BUG-006.md` §3, for the check
> of every key and for the keyboard and gamepad together. Not run. **Open.**

**Created on the owner's instruction, 2026-12-11** (F-064): *"Créer BUG-006 : absence de réponse du
clavier observée lors de l'essai 0. Statut provisoire, à confirmer lors de l'essai 6."*

**Observed by the owner**, 2026-12-08, in the first run of Trial 0 (F-049), in their own words:
*"Cela fonctionne mais pas les touches"*, and, answering the question put to them: *"Le menu principal
s'affiche ; j'ai essayé le clavier et il ne répond pas. Pas de manette essayée."* That run was
therefore **not passed**, and arbitrage 15 moved the gate to the gamepad, which passed (F-050).

| Established | Not established |
|---|---|
| in **one** session, at the main menu, the keyboard did not answer | **anything about a match**: the owner never got past the menu with it |
| the gamepad answers, in that session's successor and in every session since | **why** the keyboard did not. Nothing has been looked into |
| the log of that run names the SDL input driver as initialised | whether the keyboard was reaching the title at all, or reaching it and being ignored |

**Its status is provisional, and deliberately so.** One observation, at one screen, on one evening,
with a configuration nobody has since re-read. **Trial 6 is what confirms or dismisses it**: that
trial takes the keyboard and the gamepad **separately**, and it must also establish **which mapping is
actually in effect** — `mnk_mode` is a configuration key, and what the candidate's own configuration
holds for it has not been read out in any record.

**A candidate explanation, read in the sources on 2026-12-11 and NOT a result** (F-071). Read-only,
on the SDK pinned at `bd833a2` and on the candidate's own `userdata/fifawc10.toml`:

| Read | Where |
|---|---|
| **`mnk_mode` is declared `false` by default** — *"Enable keyboard/mouse controller emulation"* | `src/input/mnk/mnk_input_driver.cpp:26` |
| `mnk_passthrough` likewise, and this title reads a pad, not a USB keyboard | the same file, line 61 |
| what enables the keyboard at all: `IsEnabled()` = `mnk_mode \|\| mnk_passthrough` | line 359 |
| **the candidate's configuration sets neither** | `userdata/fifawc10.toml` holds `game_data_root` and the log levels, nothing of input |

**So as the configuration stands, the keyboard drives no pad — and a keyboard that does nothing in the
menus is what that would look like.** That is a reading of source code and of a file. **It is not a
measurement, it does not close this entry, and it is not offered as the cause**: nothing has yet shown
that this is why the keys did not answer on 8 December.

**What makes the entry decidable, and it is why Trial 6 is built the way it is.** The host registers
**its own** keys — `F2` the frame counter (ours, F-028), `F3`, **`F4` the settings overlay**, `F7`,
`` ` `` — and they are dispatched by `ReXApp::OnKeyDown → rex::ui::ProcessKeyEvent`,
**independently of `mnk_mode` and of the keyboard driver**. They therefore answer whether the
emulation is on or off, which separates two things one observation could not:

| In Trial 6 session 1, configuration untouched | Reading | This entry |
|---|---|---|
| `F4` and `F2` **answer**, `W` `A` `S` `D` do nothing | the keys reach the process, the window has focus, and they are not mapped to a pad | **PRECISED, and not a defect of the port** |
| **nothing** answers, `F4` and `F2` included | the keystrokes are not reaching the title or the window | **CONFIRMED**, and LOT-05C takes it |
| the game keys **do** drive the game with the emulation off | the reading above is wrong, and is corrected as wrong | **DISMISSED** |

**And one more reading that bears on the original observation** (F-071): the input system's *active*
callback returns **false when the window has no focus**, and it gates **the whole input system** —
the gamepad included. The keyboard driver additionally **clears every held key** on focus loss. So a
window without focus is another thing that looks like a keyboard not answering, and Trial 6 tests the
focus explicitly, on both devices.

> **Kept open until the comparative summary of the three sessions** (the owner, 2026-12-11, F-072):
> *"Maintenir `BUG-006` ouvert jusqu'au bilan comparatif des trois sessions."* So session 1's
> three-way reading does **not** close this entry on its own.
>
> **And the distinction the summary must make**, in the owner's words: *"Si l'activation du clavier
> suffit à le rendre fonctionnel, distinguer un problème de configuration par défaut d'un défaut
> d'implémentation."*
>
> | | |
> |---|---|
> | **a default-configuration matter** | the implementation works, `mnk_mode` is merely off by default, and this port ships no configuration turning it on. What is at fault is a **default**; the remedy is a line in a file, and that is the owner's decision, not a defect of the code |
> | **an implementation defect** | something answers but wrongly — a key swapped, stuck, needing a second press, a bind that never fires, the stick and the D-pad confusing each other. **Each is listed on its own**, and these are defects whatever the default was |
>
> The two are **not exclusive**: a default matter and a defect of some controls can both hold, and then
> both are recorded.

### Trial 6, session 1, 2026-12-11: the keyboard reaches the title and is not mapped (F-073)

Run with the configuration **untouched** and the pad **unplugged**, 156 s, closed deliberately. The
owner's answer to the discriminating pair: **"F4/F2 répondent, les touches de jeu non."**

| Established | Not established |
|---|---|
| **the keystrokes reach the process**: two host keys answer, and they are dispatched by `OnKeyDown → ProcessKeyEvent`, **outside** the emulation | **whether the emulation works once enabled.** Nothing here tries it; that is session 2 |
| **the window has focus**: without it the input system's active callback would have silenced `F2` and `F4` as well | whether any particular control is correctly bound. No game key was mapped at all, so none could be tried |
| **the game keys are not mapped to a pad**: `mnk_mode` false, so `IsEnabled()` false, so the driver produces no pad state | **why the port ships no configuration enabling it.** That is a question about this port's defaults, not about the keyboard |
| the log says **nothing** of it: no input cvar applied, no driver line, no focus line — consistent with a driver that was never enabled | and the log **cannot** say more: an unbound key produces no line, so its silence is not evidence either way |

**So the observation of 8 December is explained, and not by a broken keyboard.** The entry is
**PRECISED**: the keys arrive, the emulation is off by default, and nothing was mapped for them to
drive. It is **not a defect of the port** on this evidence.

**On the owner's distinction, and stated with its reservation**: this leans to **a
default-configuration matter**, not an implementation defect — the implementation was never
switched on. Whether it works *correctly* once switched on is session 2's question, and **a defect
found there would be an implementation defect all the same**. The two are not exclusive.

**Two verifications were not done, and are recorded as not done rather than as failures.** The owner:
*"Je ne l'ai pas regardé en détail."* So `F4` **opens** something — that is established — but whether
the overlay **greys out** the controller keybinds, what bind values it shows, and whether it offers a
device choice are **unknown**, and carried to session 2, where those lines must appear **not** greyed:
a sharper comparison than the single reading would have been. The **focus walk** was not done either
and **could not be**: holding a direction has no effect when no game key answers. It is carried to
session 2 for the keyboard and session 3 for the pad.

**No match was reached**, and that is an **expected consequence, not a defect**: with no pad and no
keyboard emulation the menus cannot be navigated. The session is not voided by it — what it was built
to decide, it decided.

**And `BUG-006` stays open**, by the owner's instruction, until the three sessions can be read side by
side.

### Trial 6, session 2, 2026-12-12: one line of configuration, and the keyboard drives the game (F-077)

Run with `mnk_mode = true` added **in the root table** of the candidate's configuration — the owner's
explicit authorisation, one line added and nothing else — and the pad unplugged. 566 s, and **the
campaign's first close confirmed by the user**: *"Je la ferme"*.

> The owner: **"Toutes les touches fonctionnent."**

| Established | Not established |
|---|---|
| **the keyboard drives the game once the emulation is enabled.** Session 1 and session 2 differ by **one line of configuration** and by nothing else: the SDK, the binaries, the saves and the milestone are untouched between them | **whether each control does *its own* action.** Nothing swapped, nothing stuck, no second press, a bare arrow giving the stick and `Shift`+arrow the D-pad — the owner said the keys work and **did not walk the table control by control**, and this register does not pretend they did |
| the settings overlay shows the controller keybinds **not greyed** with `mnk_mode = true`, which is what the source predicts — a second reading of the configuration's state, independent of the code | **the contrast.** Session 1 did not record that display, so greyed-versus-not-greyed is **not observed**; only the not-greyed state under `mnk_mode = true` is |
| the owner reports **no anomaly** on the focus walk | **the one testable prediction about focus** — that the keyboard driver clears held keys, unlike the pad. The three sub-points were not detailed, so it is **neither confirmed nor denied** |

**So the owner's distinction of 2026-12-11 is answered**, and this is what `BUG-006` has been waiting
for:

| | |
|---|---|
| **a default-configuration matter** | **this.** The implementation works; `mnk_mode` is false by default and this port ships no configuration that turns it on. What is at fault is **a default**, and the remedy is one line in a file — the owner's decision, not a defect of the code |
| an implementation defect | **nothing supports it.** No control was reported wrong, and the per-control audit that could still find one was not performed |

**And the log confirms none of it, which is said rather than glossed.** The host applies the
configuration **before** logging starts, so **no `Config:` line has ever been written in any log of
this campaign** — the key's effect cannot be read there. One line that looked like evidence,
*"New controller connected to slot 0."*, appears in **session 1 as well**, where the emulation was
off, and in Trial 4 where a real pad was connected: it discriminates nothing and is not used.
**The owner's keys are the only evidence that `mnk_mode` took effect.**

> **The distinction the owner ordered, 2026-12-12** (F-078): *"Pour `BUG-006`, distinguer le
> fonctionnement général de l'émulation clavier, désormais observé, de la validation exhaustive des
> commandes, qui reste incomplète."* So this entry now carries two statements that must not be
> confused:
>
> | | |
> |---|---|
> | **the general working of the keyboard emulation** | **OBSERVED.** With `mnk_mode = true` the keyboard drives the game; with it absent, nothing of the game keys answers. One line of configuration separates the two sessions |
> | **the exhaustive validation of the controls** | **INCOMPLETE.** No control was walked individually: not one is recorded as doing its own action, nor as swapped, stuck or needing a second press, and the stick-versus-D-pad distinction on the arrow keys was not tried. The owner's *"toutes les touches fonctionnent"* is a statement about the device, **not** a per-control audit, and this register does not promote it into one |

**The entry stays open** until the comparative summary of the three sessions, as the owner required.
**Session 3 was run on 2026-12-12 and interrupted by `BUG-007` after 29 seconds, before the owner
could try the pad** (F-078) — so the comparative summary **cannot be completed**, and the gamepad half
of this entry is exactly where F-050 left it: the pad answers, without the control-by-control detail
this trial was to supply.

**No cause is attributed**, as the owner requires. If Trial 6 confirms the entry, LOT-05C covers it;
if Trial 6 finds the keyboard answering, the entry is closed as an observation that did not reproduce,
and the record says so plainly; and if Trial 6 shows the configuration explains it, the entry is
**precised** — the keyboard was never enabled — which is neither a confirmation nor a dismissal, and
the register will say which of the three happened in the owner's own words.

---

## BUG-007 — Repetitive guest access violations at `0x00000004` on thread `0xF800002C`

**Created on the owner's instruction, 2026-12-11** (F-066): *"Créer BUG-007 : violations d'accès
invité répétitives à l'adresse 0x00000004 sur le fil 0xF800002C"*, and **classed critical priority
for LOT-05C, without attributing a cause**.

**Found in Trial 3's second session** (F-065), in a log this register keeps as a verified archive:

```
[error] [sys] Unhandled guest access violation: read of guest 0x00000004
              (host 0x0000000100000004) on thread 0xF800002C
```

| Established | Not established |
|---|---|
| **41 976 940 occurrences** in 441 seconds | **why.** Nothing has been looked into, and nothing was changed to chase it |
| **one single distinct form** across all of them: the same guest address, the same host address, the same thread. Checked over the whole log, not sampled | whether the thread, the address or the moment is the significant part |
| the rate: **about 110 000 per second**, steady from the first second to the close | what the title was trying to read at `0x00000004` — four bytes above the null page |
| **when it begins: 256 ms after the log's first line — at start-up.** Right after *"Created 152 graphics pipelines from Vulkan storage"* and a `XamNotifyCreateListener` call | whether it would begin without a saved competition present. **Only one session has ever shown it** |
| **every other session of the campaign recorded zero.** It is one of the lines each trial checks for and never found | whether it is new to the eleven-patch candidate: no session of the ten-patch control ran with a `Tournament0` save present |
| what differs in that session, as a **correlation and nothing more**: it is the first to have **started with a `Tournament0` competition save in the saves folder** | any causal link to that save, to `BUG-004`, or to `BUG-005` |
| the cost: the log grew at **~14 MiB/s to 6.4 GiB**, and the game ran visibly slowly — *"le jeu est très très lent !"* | whether the slowness is the violations, the logging of them, or both |
| what it did **not** do | it stopped nothing: the profile, the settings and the competition progression were all found, and the window closed deliberately |

**The evidence is kept** in that session's folder, outside the log: the first occurrence with thirty
lines of context, every distinct form, the rate second by second, a verbatim sample of 2 000 lines,
every other line class of the log counted, and the close. **The log itself is kept as a lossless
`zstd` archive** — 6 558 990 562 bytes down to 3 190 477, verified by decompressing and comparing
SHA-256 with the original **before** any copy was deleted, and the manifest beside it names both
hashes.

**Not to be masked.** The owner's instruction: the violations are **not** to be hidden by changing
the log level. The level is the milestone's own and part of what the campaign measures; a quieter log
would make this entry unobservable rather than absent.

**Watched, and the watch ran.** Trial 4 carried a watch on this entry with interruption thresholds the
owner set, so that a recurrence would stop the trial and be documented rather than fill a disk.

**Trial 4, 2026-12-11: not one occurrence in 4 763 seconds** (F-069). Counted **incrementally**, on
every byte appended to the log over the whole session — 208 MiB of it — and not by a single grep at
the end. The log grew at **101 KiB/s at its peak** against the 14 MiB/s of the storm. Three matches
were played in that one process, with the same `Tournament0` competition save present in the saves
folder as in the session that stormed.

> **Kept open by the owner, before the session was even finished** (F-068): *"Maintenir BUG-007
> ouvert, même en l'absence de nouvelle occurrence."* So this run is recorded as **a session without
> the storm, and it closes nothing.** One session in which a thing does not happen says nothing about
> why it happened in another — and the correlation the entry names above, the presence of a
> competition save, is **weakened but not settled** by it: that save was present here too, and
> nothing happened.

| What Trial 4 adds | What it does not |
|---|---|
| the storm is **not systematic**: the candidate can play three matches with a competition save present and produce **zero** violations | it does not establish what made the difference. Nothing was changed between the two sessions by this campaign — no SDK, no binary, no save, no log level, no system setting |
| **every session of the campaign but one records zero**, as the table above already said, and this is the first of them to run three matches end to end with the competition save in place | it does not make the storm's session an outlier to be set aside. The evidence of it is kept whole, and the entry stays **critical** for LOT-05C |

### Second occurrence — Trial 6, session 3, 2026-12-12: and it interrupted the trial (F-078)

The session was launched on the owner's explicit authorisation, with the configuration **restored
byte for byte** to the initial one and the gamepad connected. It never reached the game.

| | |
|---|---|
| **the first second** | **194 941** violations. The storm is there **from start-up**, as in Trial 3 |
| at 12 s | the watch's interruption threshold fires — **115 427/s sustained 11 s** against 1 000/s over 10 s, **1 245 634** counted — and a deliberate close is **requested of the owner** |
| at 27 s | no close within the 15 s grace, so the scope is **stopped automatically** |
| in total | **2 745 725 errors in 29 s**, **all one form**: `read of guest 0x00000004` on thread `0xF800002C` — **identical** to Trial 3's session 2. 409 MB of log in 29 s, peak 194 941/s |
| the saves | **0 mounts of the save device**, 4 files byte for byte identical. It wrote nothing |
| the verdict | **`CANNOT CONCLUDE`**: every verification needing a normal run is void. The gamepad in the menus, the gamepad in a match, the focus walk, the comparison with the keyboard — **none was reached**, and the owner never got to play |

**What the two storms share**: the single form, the address, the thread, and the onset **at
start-up**.

**What now fails to distinguish them from the quiet sessions** — and this is the substantive change:

| Candidate | Verdict |
|---|---|
| **the competition save's presence**, which this entry recorded as a correlation | **not sufficient.** `Tournament0` was present in **both** storms **and** in three quiet sessions — Trial 4 and Trial 6's sessions 1 and 2. The correlation is **weakened further and is not dropped**, because nothing replaces it |
| `mnk_mode` | absent in both storms **and** in six quiet sessions. Not distinguishing |
| the gamepad's presence | present in both storms **and** in most quiet sessions. Not distinguishing |

**So nothing yet distinguishes a storm session from a quiet one**, and **no cause is attributed or
guessed**. ~~Twelve sessions, two storms.~~ ~~**Thirteen sessions, two storms**~~ ~~**Eighteen sessions, two
storms**~~ ~~**Nineteen sessions, two storms**~~ **Twenty sessions, two storms** (updated 2026-12-12 after
E1, the five starts of E1-bis, Trial 6's session 3 and Trial 7's session, the last two under
diagnostic surveillance).

### Experiment E1, 2026-12-12 — the storm was not reproduced, and that settles nothing

The owner authorised one run of the game with `diag007.sh`, under the conditions of Trial 6
session 3: gamepad connected, configuration **byte for byte the initial one**, every guard rail in
force, and **one** 3-second `perf` capture armed to fire on the first sample reaching the existing
violation-rate threshold.

| | |
|---|---|
| **access violations** | **0** in **1 499 s** of watched execution |
| **the capture** | **never triggered, and none was needed** — classed `none`, which is kept distinct from `unusable` (R-32) |
| **the session** | 1 502 s, ended by its **deadline**, **78 916 presents at 52.6/s to the last second**, RSS 517 → 692 MiB, saves **byte for byte untouched**, `BUG-004` **not reproduced**, 29 checks and 0 failures |
| **what it concludes** | **nothing.** `BUG-007` is **open and critical**, unchanged, and **nothing was relaunched** |

**`XamNotifyCreateListener` was called twelve times in this session without incident** — the call
that preceded the first violation by one millisecond in *both* storms. That weakens nothing and
establishes nothing: a quiet session is evidence about **frequency**, not about cause.

### E1-bis, 2026-12-12 — five independent starts, and the same negative result

The owner authorised **five** starts of **90 s** each, `diag007.sh` reused with **only the time
budget changed**, the campaign to stop for good at the first reproduction. **All five were quiet:
0 access violations, 35 checks and 0 failures, every start ended on its own deadline, the saves
byte for byte identical five times over, no shader-cache file lost.** The ledger is **consumed**
and the instrument now refuses a sixth start.

**Both storms began within the first ~30 s** — the rate threshold was crossed at **11 s** in Trial 6
session 3 — so five 90-second starts **covered the window in which both occurred, three times over
each**. The entry simply did not occur.

**And the five start-ups are near-identical**: `VmRSS` peak 648–651 MiB, logs 4.28–4.35 MB,
54–57 presents a second, **6 `dvdini` lines of which 2 errors in every one of them**, and **12
`XamNotifyCreateListener` calls in every one of them**. A correction belongs here: the earlier
remark that *"the count differed between quiet sessions"* was **wrong** — it compared 2 error-level
lines against 6 lines of any level. **Every session measured is identical on that count**, which
makes §3's *"nothing distinguishes a storm session from a quiet one"* **stronger**, not weaker.

**On the owner's crude-frequency terms**: 2 of 18, so **11 %** if the starts are independent draws
at a constant rate — an **assumption, not a finding**. About **6** further starts for an even
chance, **20** for nine in ten. **No further campaign is run or proposed**: the owner's arbitrage is
awaited.

**Three upstream defects are now known to be present in our pinned SDK** — a suspend token that is
never consumed, a critical-section release architecture that does not exist here, and
`XamTaskSchedule` still returning the constant `12345` — **and the connection of all three to
`BUG-007` is entirely unproven**. They are recorded in `docs/BUG-007_DIAGNOSIS.md` §3ter as
hypotheses H7, H8 and H9. **No correction of any of them is proposed or applied.**

**And the campaign is suspended**, by the owner's standing instruction: *"Si BUG-007 provoque une
interruption, suspendre la campagne et me soumettre un arbitrage sur son traitement anticipé."*
Nothing was relaunched.

---

## What is not in this register

The frame rate, the memory, the `E:\dvdini` errors of every run, the files the title probes for and
does not find — 62 of them in Trial 1, 35 under `d:\audiodata\` — and the one frame the renderer
declined to present. They are measurements and counts in the trials' records (F-054, F-055), and
none of them is an anomaly the owner has named. Trial 7 is where the frame rate and the memory are
judged — and **its criteria go to the owner before it runs**, including the distinction between a frame
the renderer *asked* to present and an image actually shown, which no log of this port can establish.


---

## BUG-006, read across the three sessions — 2026-12-12

Trial 6's three sessions are run, and the comparative summary the owner required before Trial 7 is
in `docs/LOT-05B_VALIDATION.md` §15. What they establish, in one table:

| | the configuration | the owner's answer |
|---|---|---|
| session 1 | the milestone's, `f0e20f28…` | *"F4/F2 répondent, les touches de jeu non"* |
| session 2 | **one added root line**, `b79744d7…` | *"Toutes les touches fonctionnent"*, *"Le focus est ok et F4 non grisés"* |
| session 3 | restored, `f0e20f28…`, **verified byte for byte** | *"Tout est ok"* — the menus, a match, the focus, **with the gamepad** |

**The sessions differ in one line of configuration and in nothing else** — same binary, same
milestone, same saves, no threshold touched. So:

- the host's own `F2`/`F4` responding in session 1 shows **the window, the focus and the host input
  path all work**, which is what makes session 1's silence informative instead of ambiguous;
- `mnk_mode = true` turning every key on shows **the keyboard emulation functions**;
- the gamepad working at the initial configuration shows **the input stack was never the problem**.

**`BUG-006` is therefore a default-configuration matter**: `mnk_mode` is false by default and the
candidate sets it nowhere (F-071, read from the pinned SDK before any session was run).

**It is NOT closed here, and two limits are kept explicit**: the **exhaustive command validation is
not done** — the SDK declares 25 keybinds and **a key that is not bound logs nothing**, so
*"toutes les touches fonctionnent"* is the owner's observation and not a per-key verification — and
**the reclassification is the owner's to rule**, not this register's.

**Trial 6 asked for no save and wrote none**, in all three sessions, by content and not only by size
and date.


---

## The owner's ruling on `BUG-006`, 2026-12-12 (F-085)

*"Je valide la requalification de BUG-006 en défaut de configuration par défaut, dans le périmètre
effectivement testé. Maintenir BUG-006 ouverte jusqu'à la validation de sa correction définitive.
Conserver la réserve concernant la validation exhaustive des commandes et prévoir dans LOT-05C la
vérification de la coexistence clavier/manette."*

| | |
|---|---|
| **what it is now** | a **default-configuration defect**: `mnk_mode` is false by default and the candidate sets it nowhere |
| **the scope of that statement** | **what was actually tested** — three sessions, one line of configuration apart. It is not a statement about every key, nor about the keyboard and a pad together |
| **status** | **open**, until a definitive correction is **validated** — none is proposed or applied here |
| **what stays reserved** | the **exhaustive command validation**: 25 declared keybinds, and an unbound key logs nothing |
| **what LOT-05C owes** | the **keyboard/gamepad coexistence** check. It has a known mechanism to start from: the keyboard's device is **synthetic and lands on player one, where a pad lands too, and the two states are merged** (read from the pinned SDK, F-071) — which is exactly why Trial 6's keyboard sessions refused to start with a pad connected, and why coexistence was **never observed** by this campaign |

---

## Trial 7's session, 2026-12-12 — what it adds to `BUG-004`, `BUG-005` and `BUG-007`

**`BUG-005` — the unprompted settings write, a second time.** The owner asked for no save; the
title mounted the save device a second time at **16:57:15**, 13 s after the final whistle, and
**replaced `WCSettings0`**: the file of 2026-12-11 is gone and a new one is there, by content and
not only by date. Trial 4 showed the same thing at the same kind of moment. **By the owner's ruling
this stays recorded and not judged a malfunction** until the original title's expected behaviour is
established — a console title writing its settings at a match boundary may be exactly what it is
meant to do. The two competition-save files are byte for byte identical.

**`BUG-004` — one more occurrence, in the usual ordering**: the `rmcsave:\` error at 16:41:12,
before the device's first registration, the mount following 119 ms later. No consequence observed
on the paths this session took.

**`BUG-007` — not reproduced**, with the diagnostic capture armed for 1 164 s. **2 of 20 sessions.**
It stays open and critical; H0 to H9 stay open.

**And one line that was in no entry of this register — it is `BUG-008` since 2026-12-12 (F-086)**: `BaseHeap::Release failed because address is
not a region start`, twice during the match (16:49:42, 16:53:58). It is **not new** — once in
Trial 3's session 1 and twice in Trial 4 — and it appears in **no other kept log**. It
coincided with no temporal anomaly and no memory step. **Whether it becomes an entry is the owner's
decision**; it is recorded here so that it is not lost, and it is **not interpreted**.


---

## BUG-008 — `BaseHeap::Release failed because address is not a region start`

**Created on the owner's instruction, 2026-12-12** (F-086): *"Créer une entrée BUG-008 pour :
`BaseHeap::Release failed because address is not a region start`. La qualifier comme anomalie
technique de gestion mémoire à investiguer, sans conséquence fonctionnelle observée et sans criticité
encore établie. Ne présumer d'aucun lien avec BUG-007. Reporter son investigation à LOT-05C et
intégrer cette huitième anomalie à l'étude comparative des SDK."*

### What it is, and the qualification is the owner's

| | |
|---|---|
| **the line** | `[error] [sys] BaseHeap::Release failed because address is not a region start` — the SDK's guest-memory heap declining to release an address that is not the start of a region it holds |
| **qualification** | a **technical memory-management anomaly, to investigate** |
| **functional consequence** | **none observed** — in no session that logged it did the owner report a defect at that moment, and Trial 7's occurrences coincide with no temporal anomaly and no memory step |
| **criticality** | **not yet established.** It is neither called minor nor critical here |
| **link with `BUG-007`** | **none presumed.** Both concern guest memory, and that is **not** evidence of a link: `BUG-007`'s two storm logs contain **no** occurrence of this line, and none of the three sessions that logged this line stormed |
| **status** | **open.** Its investigation is **deferred to LOT-05C**, and it is the **eighth** anomaly the SDK comparative study must weigh |

### Where it has been seen — every kept log was searched, the two archives included

| session | folder | occurrences | when |
|---|---|---|---|
| **Trial 3, session 1** — a competition match played in full (1 588 s, F-065) | `trial21-20261211T151132Z` | **1** | 16:33:46 |
| Trial 4, three matches | `trial3s4-20261211T172058Z` | **2** | 19:04:31 and 19:17:23 |
| Trial 7, one match | `trial7perf-20261212T153814Z` | **2** | 16:49:42 and 16:53:58, both between `kickoff` and `fulltime` |

**In no other kept log**: not Trial 1's — which also played a full match — not Trial 6's three
sessions, not E1's 25 minutes, not E1-bis's five starts, not the ten-patch control, and **not the
two `BUG-007` storm archives**. So: **three sessions of the 22 kept, five occurrences in all.**

### What is known, and what is not

| | |
|---|---|
| **established** | the line, the three sessions, the five timestamps; that all three sessions played at least one match; that Trial 1 played one and logged none |
| **not established** | which guest call asked for the release, with what address, and why it was not a region start — the line prints neither; whether memory is lost each time (R-36: **no conclusion on long-term leaks is drawn** from this campaign); whether it depends on what is played |
| **not done, by the owner's instruction** | any investigation. No source was read for it, no hypothesis is ranked, and **no correction is proposed** |


---

## Patch 0011 and the anomalies — the conclusion nuanced, 2026-12-12 (R-38, F-089)

**The owner's independent review asked that the conclusions about patch 0011 be nuanced.** Until
now this register said of `BUG-001`, `BUG-002` and `BUG-003` that each was *"not patch 0011's"*.
That sentence said more than the control session established, and it is replaced everywhere it
stood as a present-tense statement.

| | |
|---|---|
| **what the ten-patch control established** (F-055) | the three defects **appear on a build that does not carry patch 0011** — one session of 287 s on the pristine ten-patch rebuild, by the owner's own observation: *"Tous les défauts sont présnets"*. So the patch is **not needed for them to appear: it did not introduce them** |
| **what it did not establish** | that the patch is **without influence** on them. Their intensity and their frequency were **never compared** between the two builds; the control was **one short session**, with an **empty shader cache**; the two runs **differ in more than patch 0011** (`docs/LOT-05B_VALIDATION.md` §13); and `BUG-001` **varies from one run to the next** on the same build |
| **`BUG-004` to `BUG-008`** | **nothing is established about patch 0011 for any of them.** The control session was not a test of them. `BUG-007` and `BUG-008` have only ever been seen on the eleven-patch candidate — and **every session but that one ran on the candidate**, so their absence from a single 287-second control session is **no evidence either way** |
| **the one fact that bounds the question** | the candidate's generated code is **identical, file for file**, to the pristine ten-patch rebuild's (F-047, F-048). An effect of patch 0011 could therefore only come through **the SDK's runtime**, where the patch changes how a recompiled module is located and loaded. **That is a bound, not an exclusion** — the same caution the owner set with R-27 |

**Nothing here changes a status**: `BUG-001` to `BUG-008` are open, and whether patch 0011 bears on
any of them is a question for LOT-05C's comparison, **not started**.

---

## The owner's local results of 2026-12-14, reported 2026-12-21 — NOT verified in the cloud (F-098)

The owner reported the results of the local mandates M1, M7, M2 (sessions R and G) and M3 (RenderDoc,
and the capture analysis M3-B-R). They are recorded, in the owner's words and with what is missing,
in `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md`. **No status in this register changes: `BUG-001` to
`BUG-008` all stay open.** In short, and every line **as reported**:

| Anomaly | Reported on 2026-12-14 |
|---|---|
| `BUG-001` | reproduced during M2 session G |
| `BUG-002` | the confetti are 8 draws of 1 000 small quads after all post-processing; in the image examined their depth test cannot reject a fragment, the buffer holding the title's rewritten depth **undivided**. That this is the whole explanation: **hypothesis** |
| `BUG-003` | the haze appears at the output of a distance-fog pass, the blur at the output of a pass combining four reduced levels; **both read a depth the title rewrote and that is read back doubled** (all 15 captures). Causation: **hypothesis**. No gamma target in the captured scenes. Whether to split haze and blur is put to the owner |
| `BUG-007` | not reproduced in R or G; M1 found a **recursive mutex** in our generated code (H6 lowered, open; H3 open); M7 keeps `sub_82050908` a **priority hypothesis** |
| `BUG-008` | *"trois occurrences cumulées"* — not reconciled with the five occurrences above; put to the owner |

The one thing checked in the cloud is in the SDK's public source: on the **Vulkan** path the pinned
SDK does not halve float24 depth a shader writes, while the Direct3D 12 path does; upstream added
the halving on `development` after v0.15.0 (`aee7113c`). A mechanism, **not** a demonstrated cause
(`docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` §5).

## LOT-05C-D, 2026-12-21 — patch 0107 built and tested in the cloud; no status changes (F-100)

Patch 0107 (`patches/rexglue-sdk-candidate-a-depth/`) back-ports upstream `aee7113c`'s halving of
shader-written float24 depth on Vulkan, as a variant **A+0107** beside the unchanged A-candidate. It is
built and its translation tested in the cloud; **it has not run in the game**. What changes in this
register is the weight of the leads, not a status (`docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md` §12):

| Anomaly | Reading after LOT-05C-D |
|---|---|
| `BUG-003` | both halves of the doubling mechanism are now cited in the SDK's source (store unhalved, read back as halved); with the setting, haze and blur are **reported** gone (M3-C, M3-C2). The depth lead is the prime lead; causation stays a **hypothesis** until the local protocol M3-D compares the setting with 0107. **Open** |
| `BUG-002` | the same mechanism (M3-B-R); ~~M3-C's report does not mention the confetti — missing information~~ **corrected by the owner the same evening (F-101, below): M3-C's report does mention them**. **Open** |
| `BUG-003` and 0104 | 0104 (gamma) is **not shown to bear** on the captured scenes: no gamma target there (M3-B-R), no visual difference in M2. Its link to `BUG-003` is lowered, not refuted. 0104 stays in A |
| `BUG-001` | unaffected: 0107 is GPU only, and M3-C2 reports the crackle persists. **Open** |

### LOT-05C-D, 2026-12-21 evening — the owner's answers (F-101); no status changes

Reported measurements are the owner's, **not verified in the cloud**; cloud verifications are
readings of the SDK's source and of the translation (`docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md` §12).
M3-C and M3-C2 ran on `candidate-20261208-1715`, whose identity with the A-candidate is **not
established**.

| Anomaly | Reading |
|---|---|
| `BUG-003a` excessive haze (owner's subdivision of `BUG-003`) | REPORTED gone with the setting (M3-C, C2); mechanism ESTABLISHED in the source; causation HYPOTHESIS until M3-D. **Open** |
| `BUG-003b` general blur and depth of field (owner's subdivision) | the same, judged apart from `BUG-003a`. **Open** |
| `BUG-002` confetti | **REPORTED (M3-C, corrected by the owner)**: eight confetti draws; confetti maximum depth 0.5; depth buffer 0.987–0.995 in R, at most 0.4995 with the setting; the depth test can now reject fragments; **the number actually rejected was not measured**; visual result satisfactory. That the values fit the doubling mechanism is a **HYPOTHESIS**. M3-D measures the rejected fraction. Stays **distinct** from `BUG-003`. **Open** |
| 0104 | kept in the A-candidate (owner); its link to `BUG-003a`/`b` lowered, not refuted |

---

## The owner's rulings of 2026-12-21 evening (F-102)

**`BUG-003` is subdivided** — the owner: *"Conserver BUG-003 comme anomalie principale. Créer deux
subdivisions : BUG-003a — Brume excessive. BUG-003b — Flou généralisé et profondeur de champ. Suivi
et validation indépendants. Conserver BUG-002 distincte."*

| Entry | Title | Status | What is known (REPORTED, `docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` §2, §7) |
|---|---|---|---|
| **`BUG-003`** | grey haze and abnormal blur — the principal anomaly | **open** | — |
| **`BUG-003a`** | **excessive haze** | **open**, tracked and validated on its own | born at the output of a distance-fog pass reading the doubled depth (M3-B-R) |
| **`BUG-003b`** | **generalised blur and depth of field** | **open**, tracked and validated on its own | born at the output of the pass combining four reduced levels and the doubled depth (M3-B-R) |
| `BUG-002` | confetti | **open**, kept distinct | M3-C, with `--depth_float24_convert_in_pixel_shader` (REPORTED): **8 draws**, maximum depth **0.5**; depth buffer **0.987–0.995 in R**, **at most 0.4995 in C**, so the depth test can now reject fragments; the **number rejected was not measured**; visual result judged satisfactory. Run on the local candidate `candidate-20261208-1715`, whose **identity with the A-candidate is not established**. **Not closed** |

**`BUG-008`: three additional occurrences** on 2026-12-14, REPORTED — **M2-R, one, at 14:52:27**;
**M2-G, two**, their times to be recovered locally — scope: M2-R and M2-G only; nothing is stated for
the other sessions of 2026-12-14. **Kept apart**, as the owner asks (*"Ne pas confondre avec le
cumul historique"*): the **5 historical** occurrences in three sessions recorded above (scope: the 22
sessions kept up to 2026-12-12). No combined total is recorded. **Open.**

**`BUG-007`**: the hypotheses' ranks are the owner's — H0 the preferred reading of the address; H1
and H2 high, same rank; H3 medium, open; H4 low, open; H5 rejected within the scope analysed; H6
low, open, keeping the residual risk of concurrent ordinary writes; `sub_82050908` the priority
localisation lead, no causal attribution before M4/M5 (`docs/BUG-007_DIAGNOSIS.md`). **Open,
critical.**

**`BUG-001`**: a complementary audio diagnostic mandate, **AUDIO-01** (the owner's former "M8", not
LOT-06's M8), has its protocol and instrumentation prepared locally; **its session has not been run**
(REPORTED, 2026-12-21; F-102, C-5). Its results are to inform the choice between the local counter 0103
and upstream's at the migration. **Open.**

## M3-D, session R-W, 2026-12-23 — reported, NOT verified in the cloud; no status changes (F-107)

The reference configuration (the A-candidate, conversion off), nine private captures. One configuration of
four: it reproduces, it compares nothing.

| Anomaly | What R-W adds (REPORTED) |
|---|---|
| `BUG-003a`, `BUG-003b` | haze and blur **reproduced** on the A-candidate, with the depth storage defect (189 pixels out of 189 agreeing), conversion confirmed off in the nine captures. Causation stays a **HYPOTHESIS** until S, P and PS are compared. **Open** |
| `BUG-002` | nothing yet: the confetti are left to a further pass. **Open** |
| the others | not mentioned in the report. **Open** |

## 2026-12-24 — protocols and M3-D's further pass; no status changes (F-109)

*"Toutes les anomalies restent ouvertes."* (the owner)

| Anomaly | What is new |
|---|---|
| `BUG-002`, `BUG-003a`, `BUG-003b` | M3-D's further pass R-W2 is done (**REPORTED**): 989 s, 37 captures, 11 with the confetti, ten replays. It is R's reference; R-W, run without the intended saves, stays a historical observation (R-139). Interpretation and SPIR-V check to come; nothing is concluded before the owner's definitive report. **Open** |
| `BUG-005` | protocol written, not run. Read in the source: closing the window gives the title no notice, and a write the title has completed is not lost by the exit. That explains no loss by itself. **Open** |
| `BUG-006` | protocol written, not run. **Open** |
| the others | unchanged. **Open** |
