# LOT-05B — the summary: operation 8, **submitted for the owner's final review**

> **Status, 2026-12-12.** Every trial the owner ordered is run. This is **operation 8's material,
> submitted for final review** — *"Soumettre le bilan complet de l'essai 7, puis les éléments de
> l'opération 8 pour revue finale"*. **It closes nothing by itself**: closing LOT-05B is the owner's
> act, and LOT-05C and LOT-06 do not begin before that closure is validated.
>
> **The standing instruction governs every line**: operation 8 presents **no open anomaly as
> resolved**. The seven are in §3 with their status, **all open**, and §1 claims nothing they
> contradict.
>
> The draft of 2026-12-11 that this replaces was prepared during the night work and never
> submitted; what it listed as not run is now run, and §2 says what is still not concluded.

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

### 1.4 What the build and the reproducibility work established

| Established | By |
|---|---|
| the ten-patch SDK's content hash is **identical on four machines** | operation 2 |
| the milestone **matches its own manifest**; its rebuild verdict is **`DIVERGENCE`**, recorded as such — the same functions with the same code, **distributed differently among the files** | operation 3, F-046 |
| the eleven-patch candidate's generated code is **identical, file for file, to the pristine ten-patch rebuild's** | F-047, F-048 |
| the three defects of `BUG-001`…`BUG-003` are **present without patch 0011**, so none is that patch's | the ten-patch control, F-055 |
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

## 3. The seven anomalies — **all open**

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

**One line is in no entry**: `BaseHeap::Release failed because address is not a region start`, in
three sessions that played matches (once, twice, twice) and in no other kept log. It is recorded in
the register's notes and **put before the owner to place**.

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
| pull request nº 2 | **draft, not merged** |
| **publication** | **not done, and blocked by SSH access alone.** The remote branch points to `b9b490f`, which **is an ancestor of `HEAD`**: **69 commits since `main`, 36 published, 33 unpublished**, and a publication would be a **fast-forward**. `.ssh` is now **listed** in the impermanence file but is **not yet mounted** — `findmnt` shows no bind at `~/.ssh` and `/persist` holds no `.ssh` — so the rebuild or the reboot has not taken effect, and **no key is created before it has** |

---

## 5. What is still owed before LOT-05B can be closed

1. **the owner's verdict on Trial 7** — its summary is §16 of the validation document;
2. **the owner's final validation of the rebuild tool's reserves R-12 to R-15**, which F-044 reserved
   for operation 8;
3. **whether `BaseHeap::Release failed` becomes an entry** of the register;
4. **SSH access effective** — the persistence of `.ssh` verified across a reboot, then a key, the
   ancestry re-checked against the live remote, and the **33** unpublished commits and the tag pushed
   as a **fast-forward**, after the proprietary-data check. All of it on the owner's word;
5. **the owner's validation of the closure itself.** Until then LOT-05C and LOT-06 stay not started.
