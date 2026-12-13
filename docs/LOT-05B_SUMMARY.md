# LOT-05B — the final summary: **CLOSED on 2026-12-12** (F-090)

> **Status, 2026-12-12 (F-086).** The owner's words: *"Je valide la fin de la campagne fonctionnelle
> de LOT-05B."* Trial 7 is validated **with reserves R-35 and R-36**, the rebuild tool's reserves
> **R-12 to R-15 are validated operationally**, **`BUG-008` is created**, and **no new functional
> trial is asked for**.
>
> **Closed, 2026-12-12 (F-090).** The owner: *"Je valide la clôture technique et fonctionnelle de
> LOT-05B, avec toutes ses limites documentées. J'autorise explicitement la fusion de la PR nº 2."*
> The pull request is **merged into `lot-00-feasibility`** by the merge commit
> `16aa6a9e1f3b0d55b9ee18cbb024dfc6ab20b501`. **The closure closes no anomaly**: **`BUG-001` to
> `BUG-008` stay open** and pass into the scope of LOT-05C, `BUG-007` keeping its criticality.
> **The limits the closure is made with are §2 of this document**, unchanged by it. LOT-05C and
> LOT-06 are **not started**.
>
> **The standing instruction governs every line**: no open anomaly is presented as resolved. The
> eight are in §3 with their status, and §1 claims nothing they contradict.

---

## 1. What is established, and in whose words

Nothing here is an impression. Each line names the entry that records it, and where the owner judged
it, their words are quoted.

### 1.1 The port runs, and it is played

| Established | By |
|---|---|
| the recompiled module loads **with no `LD_LIBRARY_PATH` and no workaround link** | Trial 0b, F-050 — *"Oui tout fonctionne parfaitement"* |
| **a full match** runs from the kick-off to the final whistle and back to the menu | Trial 1, F-052; again in Trial 7, F-085 |
| **the World Cup mode works**: the competition starts, a group match is played in full, and the result, the points, the standings and the next opponent are right | Trial 3, session 1, F-065 |
| **three matches run back to back in one process with nothing degrading** | Trial 4, F-069 — *"Les 3 matches ont démarré et se sont finis sans aucun problème"*, *"strictement identiques sans ralentissement ou autre"* |
| **the gamepad drives the menus and a match, and the focus is handled** | Trial 6, session 3, F-084 — *"Tout est ok"* |
| **the keyboard emulation functions** once enabled | Trial 6, session 2, F-077 — *"Toutes les touches fonctionnent"*, *"Le focus est ok"* — **within the scope tested**, §3 |

### 1.2 What the title writes and finds again

| Established | By |
|---|---|
| a **profile** is created, written and **found again across a restart and a new day** — patch `0008`'s symptom **not** happening | F-059, F-061 |
| the game's **own save function writes, and the write is read back** across a restart | Trial 3, F-065 |
| the **competition progression survives a restart** | Trial 3, session 2, F-065 — *"Tout est pareil et je suis au même endroit que ma précédente sauvegarde"* |

### 1.3 Performance and memory, as far as a log can carry them

| Established | By |
|---|---|
| **no temporal anomaly in active play**: across the bounded matches, **no second without a presentation request** and **no interval above 500 ms** — the longest is 80 ms (Trial 1) and 44 ms (Trial 7) | Trials 1, 4, 7 — §16 of the validation document |
| the matches' medians sit together: **57** (Trial 1), **56** and **58** (Trial 4), **56** (Trial 7) presentation **requests** a second | the same |
| the owner's judgement of smoothness, **in their words and beside the figures**: *"sans ralentissement ou autre"* (Trial 4), *"La fluidité est plutôt bonne"* (Trial 7) | F-069, F-085 |
| the **game's own memory** stays far under the 2 500 MiB ceiling: **692 → 925 → 1 024 → 1 027 MiB** at the four bounds of a gameplay arc, peak 1 029; flat across three matches in Trial 4 (1 110 → 1 130 → 1 141) | Trial 7, Trial 4 |
| the scope's memory, **page cache included and not a figure about the game**, reported apart: peak 897 MiB in Trial 7 | Trial 7 |

**Every frame figure of this campaign is a count of presentation REQUESTS, not of images
displayed** — the gap is verified in the source (F-075), and no log of this port records the screen.

**Two reserves of the owner's bound this section** (F-086). **R-35**: Trial 7's `kickoff → fulltime`
segment **includes half-time** and so is **not exclusively active play** — the two anomaly criteria
held over the whole segment, and the descriptive figures cannot be narrowed to play alone.
**R-36**: `VmRSS` and the control group's memory stay **distinct**, and **the absence of a long-term
memory leak is NOT concluded** — the longest single process of this campaign ran 79 minutes.
And on R-25: the complementary session answers it **for the new measurements only**; nothing is
reconstructed for the older sessions, which keep the gaps they had.

### 1.4 What the build and the reproducibility work established

| Established | By |
|---|---|
| the ten-patch SDK's content hash is **identical on four machines** | operation 2 |
| the confinement works and the milestone **matches its own manifest** | operation 3 |
| the complete rebuild's verdict is **`DIVERGENCE`**, recorded as such — the same functions with the same code, **distributed differently among the files**. **The milestone is not completely reproducible from its recorded inputs**; function by function its code is | **operation 4**, F-046 — an earlier version of this line attributed the verdict to operation 3, which was wrong |
| the rebuild tool's reserves **R-12, R-13, R-14 and R-15 are validated operationally** by the owner, *"sur la base des opérations documentées"* | F-086. **With the owner's two limits**: operation 4's `DIVERGENCE` and the milestone's limits of reproducibility are **kept**, and **the validation of the instrument is not a statement of complete reproducibility** |
| the eleven-patch candidate's generated code is **identical, file for file, to the pristine ten-patch rebuild's** | F-047, F-048 |
| the three defects of `BUG-001`…`BUG-003` **appear on a build without patch 0011**, so the patch **did not introduce them** | the ten-patch control, F-055 — **nuanced by R-38**: one session of 287 s; the patch's *influence* on them was not measured, and nothing is established about it for `BUG-004` to `BUG-008` (§2) |
| the SDK stays pinned at `bd833a2`, **eleven patches and no `0012`** | verified again 2026-12-12 |

### 1.5 The instruments, and what they cost to trust

| | |
|---|---|
| every instrument was exercised **against dummy processes before any use on the game** | rule 9, without exception |
| the validations in force at the end | `trial6.sh` 72 checks · `trial7.sh` 45 · `diag007.sh` 65 · `e1bis.sh` 31 · the capture's reuse in the trials 52 — **all at 0 failures** |
| **what those validations found in the instruments themselves** | every defect is recorded with what it would have done. The two that mattered most, both caught on dummies before a game ran: a **reproduction of `BUG-007` would have been reported as a suspension** (F-082), and the capture library was loaded **after the window had opened** (F-083) |
| **what the owner's own answers found** | two false lines in the instruments' reports, both about how a session ended: *"SESSION VOID"* on an experiment that asks for no save, and *"NO close was handled"* on a session the owner confirmed closing (F-081, F-084). Both corrected with the false text left visible |

---

## 2. What is not concluded, and is not presented as if it were

| | Why |
|---|---|
| **the absence of a long-term memory leak** | **not concluded** (R-36). The campaign measured sessions of minutes to 79 minutes, and says nothing about hours |
| **the frame figures of active play alone** | **not isolated** (R-35): the only fully bounded matches contain their half-time |
| **complete reproducibility of the milestone** | **not established**: the verdict is `DIVERGENCE`, and validating the rebuild *tool* is not validating the *reproducibility* (F-086) |
| **`BUG-008`'s nature, cause and criticality** | **not investigated**, by the owner's instruction; deferred to LOT-05C |
| **whether patch 0011 influences any anomaly** | **not measured** (R-38). The control shows three defects appear without it; it compares neither intensity nor frequency, and it was never a test of `BUG-004` to `BUG-008`. The generated code being identical on both builds bounds an effect to the SDK's runtime — a bound, not an exclusion |
| **the SSH directory's survival across a reboot** | *Verified since, by the owner after a restart on 2026-12-13 — R-39 validated (F-091); the text below is that of 2026-12-12.* **not yet verified** (R-39). It is mounted from persistent storage, which is established; no reboot has occurred since, so the verification itself has not happened |
| **`BUG-007`'s cause** | **unknown.** The repeat mechanism is established; the cause of the first violation is not. E1 and the five starts of E1-bis reproduced nothing, and the owner **closed that campaign as inconclusive** and refused a further one (F-082, F-083). H0 to H9 are **all open** |
| **Trial 5 — sound and commentary** | its unfavourable result of Trial 1 **stands**; its revalidation waits for LOT-05C (F-064) |
| **the exhaustive validation of the keyboard commands** | **not done**, and it cannot be read from a log: an unbound key writes nothing. Reserved by the owner (F-085) |
| **keyboard and gamepad together** | **never observed** by this campaign; entered in LOT-05C on the owner's instruction |
| **whether the candidate is good enough** | not a question this campaign answers. The owner found the sound and the image defective in Trial 1, and those defects are the port's as it stands |
| **images actually displayed, and GPU memory** | not measured by anything here (C7) |
| **the profiler's influence on a measured violation rate** | **a stated limit of the instrument** (R-34). No capture ever fired on the game, so the limit was never exercised — and it is not resolved |
| **the machine freeze of 2026-12-10** | investigated and **unexplained** (F-057, F-058). It did not recur |
| **Trial 6 session 1's close** | **unattributed.** R-23 forbids inventing a confirmation, and the session is not re-run for that alone |
| **whether the three upstream defects found in our tree bear on any anomaly** | **entirely unproven** (F-081). They are present; no link is established and no correction is applied |

---

## 3. The eight anomalies — **all open**

Their evidence is in `docs/ANOMALIES.md`. **Closing an entry is the owner's act, and none is closed.**

| | What it is | Status on 2026-12-12 |
|---|---|---|
| `BUG-001` | audio crackle in the 3D scenes | **open.** Present without patch 0011; varies between runs |
| `BUG-002` | particles drawn in the wrong order | **open.** Present without patch 0011 |
| `BUG-003` | grey haze and abnormal blur | **open.** Present without patch 0011 |
| `BUG-004` | the `rmcsave:` error | **open.** In **10 of the 22 session logs kept**, every time on a first registration and before it — Trial 7's included. **No consequence observed**, on the paths those sessions took |
| `BUG-005` | settings and the save | **open**, in two halves: the **explicit save works**; a change made **without** it is **lost**. And the title **rewrites its settings file unprompted at a match boundary** — seen in Trial 4 and **again in Trial 7** — **recorded and not judged**, by the owner's ruling, until the original's expected behaviour is established |
| `BUG-006` | the keyboard does not respond | **open — requalified by the owner as a default-configuration defect, within the scope actually tested** (F-085): `mnk_mode` is false by default and the candidate sets it nowhere. Open **until its definitive correction is validated**; the exhaustive command validation is reserved, and LOT-05C owes the keyboard/gamepad coexistence check |
| `BUG-007` | an unbounded loop of guest access violations at `0x00000004` on thread `0xF800002C`, from start-up | **open and critical.** **2 sessions of 20.** Diagnosed read-only (`docs/BUG-007_DIAGNOSIS.md`): mechanism established, cause unknown, **ten hypotheses open**, three upstream defects found present in our SDK with **no link proven**. **No correction proposed or applied** |
| `BUG-008` | `BaseHeap::Release failed because address is not a region start` | **open — created by the owner on 2026-12-12** (F-086): a **technical memory-management anomaly to investigate**, **no functional consequence observed**, **criticality not yet established**, **no link with `BUG-007` presumed**. Five occurrences in three sessions that played matches (Trial 3 session 1, Trial 4, Trial 7); none in the two storm archives. Investigation **deferred to LOT-05C**; the **eighth** anomaly of the SDK comparative study |

---

## 4. Governance, as it stands

| | |
|---|---|
| the milestone `first-playable-match-linux-20261207` | **never run and never modified**; it matches its own manifest |
| the old `fifa2010wc` port | **never touched** |
| the SDK | pinned at `bd833a2`, **eleven patches, no `0012`**, never modified; **no upstream fix applied** |
| binaries, generated code | **never rebuilt or regenerated** during the campaign's trials |
| saves, shader cache, log level, thresholds | **never modified by any instrument.** What changed in the saves was written by the **title** and is in §3 |
| the candidate's configuration | written **once, by the owner's explicit authorisation**, for Trial 6's session 2 — one root line — and **restored byte for byte**, verified before every session since |
| relaunches | **none automatic**, ever. E1-bis's five starts were a collective authorisation, **consumed and closed** |
| external communication | **none.** Three public upstream pages were **read**, on the owner's explicit clarification that passive consultation is not communication (F-081) |
| system configuration | **nothing of NixOS, no sysctl, no privilege** was changed; the profiler was used from the store by absolute path |
| LOT-05C, LOT-06 | **not started.** Two studies are **entered** in LOT-05C's roadmap and not begun: the SDK strategy comparison and the keyboard/gamepad coexistence check |
| pull request nº 2 | **closed and merged** into `lot-00-feasibility` on 2026-12-12 by the merge commit `16aa6a9e1f3b0d55b9ee18cbb024dfc6ab20b501` (F-090). *This cell said "draft, not merged" until 2026-12-13, which had been true only before the merge; corrected without reopening the lot (F-091)* |
| **publication** | **done on 2026-12-12 as a fast-forward, without force** (F-088), after the unpublished history was rewritten to keep the owner's machine out of it. *What follows in this cell is the state before it, kept as written:* **prepared, not done.** The remote branch is known to point to `b9b490f`, which **is an ancestor of `HEAD`**, so the publication is a **fast-forward**; the unpublished commits were each checked against the repository's own data rule, tree by tree, with **no finding**; `git fsck --full --strict` reports nothing but unreferenced blobs. **It waits on SSH access being persistent and on the owner's decisions of §5.** *(An earlier version of this row said the persistent `.ssh` directory did not exist. That was a misreading of an empty listing: it exists and is empty, and the bind mount over it was active and then stopped by hand — see F-086.)* |

---

## 5. The technical closure — prepared, and what it still waits on

**Done, and recorded**: every trial judged by the owner; the register final at **eight entries, all
open**; the decisions up to F-086; the roadmap updated; R-12 to R-15 validated operationally; this
summary validated in its substance.

**Verified ahead of the publication, offline** (F-086):

| | |
|---|---|
| the repository's integrity | `git fsck --full --strict`: **no error**, only unreferenced blobs that no ref reaches and no push sends |
| the data rule, on **every** unpublished commit | `tools/check_no_game_data.py`'s own rule applied to the **full tree of each commit** in `b9b490f..HEAD`: **no finding** |
| ancestry, as far as it can be known offline | `b9b490f` **is an ancestor of `HEAD`**; the tag's commit `1f5f9fe` is an ancestor of `b9b490f`, so **already published** |

**Done since, on the owner's word** (F-087, F-088):

| | |
|---|---|
| SSH access | *R-39 validated by the owner on 2026-12-13, after a restart (F-091); the text below is that of 2026-12-12.* **restored.** Two things are kept apart (R-39): its directory is **mounted from persistent storage** — established, the same inode being seen from both sides — and its **survival across a reboot, which is NOT yet verified**, no reboot having occurred since. GitHub's host keys equal its published fingerprints; the key is registered on **this** project's repository |
| the machine-describing lines | **kept out of the published history**: the unpublished commits were rewritten after a verified backup — **seven** lines, not the five first counted — and an independent check found **no other modification** |
| the ancestry, against the live remote | `b9b490f` an ancestor of the rewritten tip, **0 behind**: a **fast-forward** |
| the tag | `first-playable-match-linux-20261207` unchanged, on `1f5f9fe` |
| **the publication** | the branch and the tag pushed **without force**. **Verified by the owner's independent review** (F-089): the branch at `0849f2cffe30c7c277f6d5672485fcae49187dca`, a fast-forward of 37 commits; the tag object `2bcc843ecb2911002e87113c67cbf5faa488ae95` on commit `1f5f9fe810fd8d832ef96204840311d2192e43c0`; **both CI runs of `0849f2c` succeeded** |

**Since then** (F-089): the four last reserves of the review are treated — **R-37** the
documentation of the presentation-log tool, **R-38** the conclusions about patch 0011, **R-39** the
SSH mount against its verification after a reboot, **R-40** the roadmap — and published as a
further fast-forward.

**And the last two, on 2026-12-12** (F-090): the owner's **final validation**, and the **merge** of
pull request nº 2 into `lot-00-feasibility` by a merge commit, `16aa6a9e1f3b0d55b9ee18cbb024dfc6ab20b501`,
verified on the remote. **Nothing of LOT-05B remains to be done.** What it hands on is §3: eight
anomalies, all open, in LOT-05C's scope. The pull request is **merged** (F-090) — *a sentence here said it stayed a draft, which had been
true only before the merge; corrected on 2026-12-13 (F-091)* — and LOT-05C and LOT-06 were not
started by this lot.
