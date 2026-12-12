# LOT-05B — the summary, prepared and **not submitted**

> **Status.** This document was **prepared on 2026-12-11** during the autonomous night work the owner
> authorised, under *"Préparation du bilan final de LOT-05B"*. **It is not operation 8**, it has not
> been submitted, and nothing in it is validated by the owner. Operation 8 comes **after** the
> remaining trials and carries the owner's own validation; this is the draft it will be built from.
>
> **The owner's standing instruction governs every line below**: operation 8 *"interviendra après les
> essais restants et leur bilan, **sans présenter les anomalies ouvertes comme résolues**"*. So the
> anomalies are in §3 with their status, and §1 claims nothing they contradict.

---

## 1. What is established, and in whose words

Nothing here is an impression. Each line names the entry that records it, and where the owner judged
it, their words are quoted.

### 1.1 The port runs, and a match can be played to its end

| Established | By |
|---|---|
| the recompiled module loads **with no `LD_LIBRARY_PATH` and no workaround link** | Trial 0b, F-050 — the owner: *"Oui tout fonctionne parfaitement"* |
| **a full match** runs from the kick-off to the final whistle and back to the menu | Trial 1, F-052 |
| **the World Cup mode works**: the competition starts, a group match is played in full, the result, the points, the goals, the standings and the next opponent are all right | Trial 3, session 1, F-065 — Côte d'Ivoire 1–0 Portugal, next opponent Brazil |
| **three matches run back to back in one process with nothing degrading** | Trial 4, F-069 — the owner: *"Les 3 matches ont démarré et se sont finis sans aucun problème"*, *"Les graphismes étaient strictement identiques sans ralentissement ou autre"* |
| the gamepad answers in the menus and in play | Trial 0b, F-050; every session since |
| **the keyboard reaches the title** — its keys arrive and the window has focus | Trial 6, session 1, F-073 |

### 1.2 What the title writes and finds again

| Established | By |
|---|---|
| a **profile** is created, written and **found again across a restart and a new day**, with no profile setup asked for again — which is patch `0008`'s symptom **not** happening | F-059, F-061 |
| the game's **own save function writes, and the write is read back** across a restart: four files, confirmed by content | Trial 3, F-065 |
| the **competition progression survives a restart** — same team, same table, same place in the calendar | Trial 3, session 2, F-065 — the owner: *"Tout est pareil et je suis au même endroit que ma précédente sauvegarde"* |
| the two settings changed before Trial 3's explicit save are **still in effect** two restarts later | F-069, the owner unprompted |

### 1.3 What the build and the reproducibility work established

| Established | By |
|---|---|
| the ten-patch SDK's content hash is **identical on four machines** | operation 2, F-044's record |
| the confinement works, and the **milestone matches its own manifest** | operation 3 |
| the ten-patch milestone's rebuild verdict is **`DIVERGENCE`**, and it is recorded as such: a pristine tree gives the same functions with the same code, **distributed differently among the files**. The milestone is **not completely reproducible from its recorded inputs**; function by function its code is | F-046 |
| the eleven-patch candidate's generated code is **identical, file for file, to the pristine ten-patch rebuild's** — the criterion the owner set in arbitrage 14 | F-047, F-048 |
| the three defects of §3 are **present without patch 0011**, so **none of them is patch 0011's** | the ten-patch control session, F-055 |
| the SDK stays pinned at `bd833a2`, **eleven patches and no `0012`** | verified again 2026-12-11 (F-075): the eleven files are there and nothing else |

### 1.4 The instruments, and what they cost to trust

| | |
|---|---|
| every instrument was exercised **against dummy processes before any use on the game** | rule 9 |
| Trial 4's watch — six thresholds, a fifteen-second grace, the critical thresholds watched throughout it | **84 checks** across three harnesses, 0 failures (F-067, F-068, F-070) |
| Trial 6's instrument, which keeps those guard rails | **72 checks**, 0 failures (F-071, F-072) |
| the defects the validations found in the instruments themselves | **eight**, each recorded with what it would have done: the `EPOCHREALTIME` locale bug that killed the watch loop, the sustain counters that reset on a dip, `watch.tsv` counted as a phase, `times` in a subshell, the harness's env assignments, the grace loop reading a `systemctl` failure as a departure, the automatic stop being a no-op without systemd, and the close criterion of F-074 |

---

## 2. What is not concluded, and will not be presented as if it were

| | Why |
|---|---|
| **Trial 5 — sound and commentary** | its unfavourable result of Trial 1 **stands**, and its revalidation waits for LOT-05C (F-064) |
| **Trial 6, sessions 2 and 3** | **not run.** Session 2 waits on two distinct words of the owner's — the `mnk_mode` edit, then the launch — and session 3 on the configuration being restored byte for byte first |
| **Trial 7** | criteria approved (C1 to C9, C4 as option (c)), protocol **prepared** in §9.2 of the validation document, **not run** |
| **whether the candidate is good enough** | not a question this campaign answers. The owner found the sound and the image defective in Trial 1, and §13 showed those defects are the port's as it stands, not patch 0011's |
| **session A's own setting** | never named, so whether *that* setting held cannot be said (F-061) |
| **the frame-rate figures** | they are **presentation requests**, and the gap to an image on screen is verified in the source (F-075). No figure of this campaign says what was displayed |
| **the machine freeze of 2026-12-10** | investigated and **unexplained**: the journal stops 20 s before, `pstore` empty on all six boots, no GPU, memory or storage error. One `free_irq`/`pciehp` kernel warning at a resume, **not attributed** (F-057, F-058) |
| **whether patch `0010` was needed** | a clean Trial 4 does not show it, and a degraded one would not have shown it failed: no run without it exists to compare with (F-034) |

---

## 3. The seven anomalies, all open

Their evidence is in `docs/ANOMALIES.md`. **Closing an entry is the owner's act**, and none is closed.

| | What it is | Status on 2026-12-11 |
|---|---|---|
| `BUG-001` | audio crackle in the 3D scenes | **open.** Present **without** patch 0011; **varies between runs**, and a non-deterministic software cause is **not** excluded |
| `BUG-002` | particles drawn in the wrong order | **open.** Present without patch 0011 |
| `BUG-003` | grey haze and abnormal blur | **open.** Present without patch 0011 |
| `BUG-004` | the `rmcsave:` error | **open.** **Five occurrences in nine runs**, every one on a first registration and before it. **No consequence observed** — and that means *on the paths those runs took*, by the owner's explicit caution |
| `BUG-005` | a settings change made in session is not persisted | **open**, in two halves: the **explicit save is validated and works**; a change made **without** invoking it is **lost**. And Trial 4 showed the title **writes a settings file unprompted** at a match boundary — **recorded and not judged**, by the owner's ruling, until the original's expected behaviour is established |
| `BUG-006` | the keyboard does not respond | **open, and precised**: the keys **reach** the title, and nothing is mapped to them because `mnk_mode` is false by default and this port sets it nowhere. **Not a defect of the port on that evidence**, leaning to a **default-configuration matter** — subject to session 2, the only one that can say whether the implementation works *correctly* once enabled. Kept open **until the comparative summary of the three sessions** |
| `BUG-007` | 41 976 940 guest access violations at `0x00000004` on thread `0xF800002C`, from start-up, ~95 000 a second | **open, critical for LOT-05C.** One session in eleven. Trial 4 played three matches with the same competition save present and recorded **zero** — which **weakens** the correlation and settles nothing. No cause attributed |

---

## 4. Governance, as it stands

| | |
|---|---|
| the milestone `first-playable-match-linux-20261207` | **never run and never modified**; it matches its own manifest, and its folder is read-only |
| the old `fifa2010wc` port | **never touched** |
| the SDK | pinned at `bd833a2`, **eleven patches, no `0012`**, never modified |
| saves, shader cache, logging level, system settings | **never modified by any instrument**; Trial 6 writes nothing and asks the title for nothing |
| the candidate's configuration | **read** and never written. Its initial state is backed up with its hash, and **restoring it is the owner's act** |
| relaunches | **none automatic**, ever; the one manual re-run arbitrage 13 allows was used once, on 2026-12-08 |
| external communication | **none**, to anyone, at any point |
| LOT-05C | **planned and not begun** |
| LOT-06 (macOS) | not begun |
| **publication** | **blocked by SSH access alone, and not worked around.** `github-fifawc10` does not resolve **from this machine** — the alias is undefined, `~/.ssh` does not exist, and `.ssh` is **not in this machine's impermanence list**, so it is wiped at every boot (F-076). **The remote branch exists** and, by an independent verification of 2026-12-12, points to **`b9b490f`**. That commit **is an ancestor of HEAD**, so: **60 commits since `main`, of which 36 are already published and 24 are genuinely unpublished**, and **a publication would be a fast-forward — no force-push needed**. The annotated tag's commit is already published; whether the tag *ref* is on the remote cannot be read from here. **The ancestry check is satisfied against the stated tip and must be re-run against the live remote before any push.** No force-push, no protection bypassed |
| pull request nº 2 | **draft, not merged** |

---

## 5. What operation 8 still needs before it can be submitted

1. **Trial 6's sessions 2 and 3** — two authorisations, then the sessions, then the comparative summary that settles `BUG-006`;
2. **Trial 7** — the prepared protocol run over the records, which needs no session of its own;
3. **the owner's final validation** of the rebuild tool's reserves R-12 to R-15, which F-044 reserved for operation 8;
4. **SSH access restored** — the procedure is in F-076 §4 and is the owner's to carry out — then the ancestry check re-run against the live remote, then the **24** unpublished commits and the tag pushed as a fast-forward;
5. **nothing else.** Every other operation of F-044 is done and recorded, verdict by verdict.
