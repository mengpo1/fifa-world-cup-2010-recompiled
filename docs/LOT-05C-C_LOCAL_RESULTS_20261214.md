# LOT-05C-C part 1 — The local results of 2026-12-14, consolidated as the owner reported them

> **Mandate.** The owner, 2026-12-21: *"LOT-05C-C — 1. CONSOLIDATION DOCUMENTAIRE. Préparer
> l'intégration des résultats locaux suivants […] Ne pas inventer les détails manquants. Distinguer
> les résultats rapportés par le propriétaire des résultats vérifiés directement dans le cloud."*
> Recorded in `docs/DECISIONS.md` **F-098**.
>
> **What this document is.** A record of results **reported by the owner** from the local sessions
> of **2026-12-14** (mandates M1, M7, M2 and M3 of `docs/LOT-05C-B_LOCAL_MANDATES.md`, authorised by
> F-097), sent to the project on 2026-12-21. **None of them was run, read or verified in the cloud**:
> the cloud has no copy of the game, no generated code, no capture and no access to the owner's
> machine, and this lot forbids all four. Where the owner's report gives no detail, **none is added
> here**: the gap is written down as missing. The one statement this document makes from the cloud
> (§5) is marked **VERIFIED IN THE CLOUD** and concerns the SDK's public source only.
>
> **Nothing is closed.** `BUG-001` to `BUG-008` all stay **open**. No hypothesis of
> `docs/BUG-007_DIAGNOSIS.md` is accepted or rejected by this document; the owner's re-weighing of
> H3 and H6 is recorded as theirs.

**Classes used below.**

| Class | Meaning |
|---|---|
| **REPORTED — ESTABLISHED** | the owner's report presents it as established on their machine. Not verified here |
| **REPORTED — HYPOTHESIS** | the owner's report presents it as a hypothesis. Not verified here |
| **REPORTED — NO DETAIL** | the owner's report states the result and gives nothing more; what is missing is listed |
| **VERIFIED IN THE CLOUD** | read here, in a public source named with its commit |
| **MISSING** | needed to integrate the result fully, and not in the report |

**What does not enter this repository**, as the mandates require: the captures (game data), the
private reports and protocols, their file names and folders, any absolute path, any machine or user
name. The owner's report names private files; they are **not** reproduced. Capture identifiers
(frame numbers) are not reproduced either: scenes are named by their kind.

---

## 1. The ten results of the owner's message, one by one

The owner's own words come first, then their class, then what is missing.

| # | The owner's words (2026-12-21) | Mandate | Class | What it changes in the record | MISSING |
|---|---|---|---|---|---|
| 1 | *"M1 terminé : mutex récursif confirmé."* | M1 | **REPORTED — NO DETAIL** | **consistent with** M1's outcome **(a)** — not shown to be it: outcome (a) asks for specific evidence in **both** trees, and the report does not say for which tree(s) the mutex was confirmed. As reported, the generated code takes a **recursive mutex** in `REX_ENTER_GLOBAL_LOCK`, as the pinned template says (`docs/LOT-05C-A_SDK_STUDY.md` §6); if that holds for both trees, the quotation of `docs/BUG-007_DIAGNOSIS.md` §3ter (an `msr` bit) does **not** describe our builds | the header names, the five lines, the two `REX_RAW_ADDR` counts, for **each** tree M1 asked about (the candidate's private tree, the milestone's) |
| 2 | *"R-30 et R-31 : provenance de l'ancien portage à corriger."* | M1 | **REPORTED — NO DETAIL** | the code quoted under **R-30** and **R-31** came, by the owner's report, from **the old port** — not from this port's candidate. The record of R-30 and R-31 is to be **corrected for provenance**; a notice is added to `docs/BUG-007_DIAGNOSIS.md` (§4 below), the text of R-30 and R-31 is **left visible** | which tree exactly ("the old port" is the owner's phrase; whether it is the earlier independent recompilation of `mengpo1/fifa2010wc` or another tree is **not stated**), which SDK generated it, and whether the **counts** quoted under R-30 (364 `.cpp`, zero traps) and under H3 (627 / 732) were made on that same tree |
| 3 | *"H6 abaissée mais ouverte."* | M1 | **REPORTED — NO DETAIL** (the owner's ruling) | **H6 is lowered and stays open**. Its premise, *"the global lock excludes nothing"*, does not hold for the tree(s) result 1 concerns (reported) | the new rank, and which of H6's consequences the owner keeps (M1 suggested *"consequences 1 and 3"*; the owner's report does not say) |
| 4 | *"H3 maintenue ouverte."* | M1 | **REPORTED — NO DETAIL** (the owner's ruling) | **H3 stays open**. The lowering of `lwarx` to a plain load and of `stwcx.` to a value-CAS is the generator's (`docs/LOT-05C-A_SDK_STUDY.md` §4) and is not affected by the mutex; what the mutex changes is whether those pairs are serialised across threads | the rank H3 now holds against H1 and H2 |
| 5 | *"M7 terminé : sub_82050908 reste une hypothèse prioritaire pour BUG-007."* | M7 | **REPORTED — HYPOTHESIS** | `sub_82050908` stays a **priority hypothesis** for `BUG-007`'s first violation. **Not** a cause: M7 itself says only a PC from M4 or M5 lands the question | M7's four answers: whether the function exists in our tree, what a load from `r3 + 76` / `r3 + 80` dereferences next, whether guest `0x4` is read when a field is still zero, which thread creates the worker |
| 6 | *"M2-R et M2-G terminés : aucune différence visuelle observable, application effective du gamma indéterminée."* | M2 | **REPORTED — ESTABLISHED** (no visible difference) and **REPORTED — NO DETAIL** (gamma) | session R and session G show **no visible difference** by the owner's eye; **whether `--no-gamma_render_target_as_unorm16` actually took effect is undetermined**. So M2 **does not** say the haze is outside the gamma path: a setting not shown to apply shows nothing. §2 adds M3-B-R's reading that no gamma target was seen in the frames captured | the preliminary `vulkaninfo` answer (interlock or not), so whether session F is possible; the shader-cache sizes before and after; per-scene haze and blur, judged separately |
| 7 | *"BUG-001 reproduite pendant G."* | M2 | **REPORTED — ESTABLISHED** | the crackle occurred during session G. One more occurrence on the eleven-patch candidate, unchanged; **nothing about its cause** (session G changes a graphics setting) | when in the session, which scene, whether during R too |
| 8 | *"BUG-007 non reproduite pendant R et G."* | M2 | **REPORTED — ESTABLISHED** | no storm in R or in G. As for E1 and E1-bis, **a negative result concludes nothing** about the cause (F-081) | the sessions' lengths, and whether the logs were searched for the line or the owner judged by eye |
| 9 | *"BUG-008 : trois occurrences cumulées."* | not stated | **REPORTED — NO DETAIL** | three occurrences **cumulated** — the owner's words. **Not reconciled**: `docs/ANOMALIES.md` already counts **five occurrences in three sessions** before 2026-12-14, so this is either three **new** occurrences over the sessions of 2026-12-14, or another count. **It is not interpreted here** and is put to the owner (§6, question Q-1) | which sessions, which timestamps, and whether between kickoff and fulltime as in Trial 7 |
| 10 | *"M3-A terminé : capture et relecture RenderDoc validées, extraction des textures et analyse automatisée possibles."* | M3 | **REPORTED — ESTABLISHED** | **RenderDoc attaches** to this executable and replays its frames — M3's first unknown, answered; textures can be extracted and the replays analysed automatically. **Captures are game data and stay on the owner's machine** (M3) | the RenderDoc version, the capture mode, whether capture changes timing |

---

## 2. M3-B-R, the owner's capture analysis of 2026-12-14

The owner then sent the account of a local analysis named **M3-B-R** (15 captures taken during
session R and replayed with RenderDoc on their machine). What follows keeps the account's **own**
division between what it calls established and what it calls hypothetical. **Every line is
REPORTED; none is verified here.** Scene kinds are the account's own labels, which it says were
read from thumbnails and *"proved unreliable for the blur on two captures"*.

### 2.1 What the account presents as established

| | REPORTED — ESTABLISHED |
|---|---|
| **the doubled depth, in all 15 captures** | after drawing the scene, the title **rewrites its depth** in a full-screen pass, as `1 − value`. **What it reads back next is exactly twice that**, to the sixth decimal. The account says the pinned SDK's code explains the factor (the cloud's reading of that code is §5) |
| examples given (depth read before → after) | normal camera: 0.4065–0.8565 → 0.2871–1.1870; close-up: 0.0042–0.0089 → 1.9822–1.9916; pre-match: 0.0033–0.0242 → 1.9516–1.9934 |
| share of the image read back **above 1** | normal camera (3 captures) 12–34 %; goalkeeper's clearance (1) 81 %; close-ups (3) 100 %; pre-match (8) 100 % |
| **a discontinuity** | in 5 captures, pixels where nothing was drawn (4–28 % of the image) are written at 1.0 and **read back at 0** instead of the highest value |
| **the haze** | in all 15 captures it appears **at the output of one and the same pass**, which reads the colour and the doubled depth. By its effect, a **distance-fog pass**. On the clearance, one column of pixels read before and after it: depth read up to ≈ 0.95 untouched, 0.95–1.0 a rising veil, **from 1.0 the same strong veil everywhere**; the straight edge of the veil on the pitch is the line where the read value crosses 1.0. The normal camera is **not entirely spared**: the same pass adds a lighter veil, stronger towards the top of the image |
| **the blur** | appears **at the output of the pass that combines the sharp image, four reduced levels and the doubled depth**. That chain exists in 9 captures (close-ups and 6 pre-match), and is **absent** from the normal camera, the clearance and two wide stadium views, which show no blur |
| **the confetti** | **8 draws of 1 000 small quads**, in the 8 pre-match captures and no other, drawn **after all post-processing**. In the image examined their depth is bounded to **[0, 0.5]** while the buffer they are tested against holds **0.987–0.995** — the value the title rewrote, **not divided by two** — so **the test can reject no fragment** |
| **gamma** | **no gamma-format target** in the 15 captures, and **no gamma flag** on the draws examined (on the eight fully replayed: no draw on a 16-bit target). The setting of session G is **without object for these scenes**, and **undetermined** for scenes not captured |
| a correction the account makes to itself | `depth_float24_round` does **not** turn on the conversion of shader-written depth; only `depth_float24_convert_in_pixel_shader` does, and `depth_float24_round` only chooses the rounding once it is on. The latter setting also changes other things the account did not follow (depth bounds, depth transfers, per-sample execution), so a trial with it should be read with a capture, and its performance cost is unknown |

### 2.2 What the account presents as hypothetical

| | REPORTED — HYPOTHESIS |
|---|---|
| the cause | that the console produces the **undoubled** value, so that the doubling causes the three symptoms. **Only a trial that changes this depth would show it** |
| `BUG-002` | that the confetti's failed masking is the **whole** explanation of `BUG-002` |
| the second reduction chain | its function (a glow-like look) |
| the read-back at 0 | its mechanism — possibly the value 2.0 leaving the format's range |
| the normal camera | how much of its veil the owner actually perceives in play, and how much the title intends |

### 2.3 The account's own limits

* Seven captures (1 557 to 3 761 draws) exceeded 40 minutes in a full replay and were replayed in a
  **reduced mode**: all of post-processing, but only the first and last draw of each forward pass;
  their per-draw scene counts are not available.
* The pixel readings cover **one column of one capture**.
* After the analysis, the account **did not verify** that the shader cache is still identical to
  the reference — its check command failed, and no game ran after the end-of-session check.
* The scene labels were read from thumbnails.

### 2.4 What the owner's account leaves to the owner

The account ends on three decisions it does **not** take. **They are the owner's**, and are put to
them in §6 with the others, without being decided here:

1. **M3-B-G** — the account recommends not running it, or reducing it to one control capture.
2. **a session with `--depth_float24_convert_in_pixel_shader`** — the direct trial of the depth
   lead, which the owner had deferred until after G, F and M3; the account recommends bringing it
   forward, with RenderDoc, under the two reserves of §2.1.
3. **M2-F** — still waiting on the owner's agreement (since **postponed without a date**, §6, F-102).

---

## 3. What changes in the anomalies, and what does not

| Anomaly | Before 2026-12-14 | After the owner's reports | Status |
|---|---|---|---|
| `BUG-001` crackle | no cause looked into on the owner's machine | reproduced during M2 session G (REPORTED) | **open** |
| `BUG-002` confetti | *"Nothing has been looked into"* | the confetti draws identified, and a depth test that cannot reject a fragment in the image examined (REPORTED — ESTABLISHED); that this is the whole explanation (REPORTED — HYPOTHESIS) | **open** |
| `BUG-003` haze and blur | one entry, as the owner named it | haze and blur born in **two different passes**, both consumers of the doubled depth (REPORTED — ESTABLISHED); causation (REPORTED — HYPOTHESIS). Whether to **split** the entry is the owner's (§6, Q-3) | **open** |
| `BUG-007` | H1, H2, H3 level; H6 the sharp form of H3 | the mutex is real in our builds (M1); H6 **lowered, open**; H3 **open**; `sub_82050908` a **priority hypothesis** (M7); not reproduced in R or G | **open, critical** |
| `BUG-008` | 5 occurrences in 3 sessions | *"trois occurrences cumulées"* — not reconciled (Q-1) | **open** |
| `BUG-004`, `BUG-005`, `BUG-006` | — | nothing reported | **open** |

---

## 4. The provenance notice on R-30 and R-31

`docs/BUG-007_DIAGNOSIS.md` keeps R-30 and R-31 as written — the record does not erase its own
history — and gains a notice at the head of their section: by the owner's report of 2026-12-21
(result 2), the generated code those two reserves were checked against **came from the old port, not
from this port's candidate**, and M1 found a **recursive mutex** in our trees (result 1). The text
of the correction itself — which tree, which SDK, which counts carry over — waits on the details
listed as MISSING in §1, and is **not written ahead of them**.

---

## 5. One cloud reading that bears on M3-B-R — VERIFIED IN THE CLOUD, public source only

The account says the pinned SDK's code explains the factor two. **What was read here**, in the
public ReXGlue source at the commits named, without any game data:

| | Read at | What it says |
|---|---|---|
| Vulkan host render targets keep guest float24 depth in **[0, 0.5]** | `bd833a2` `src/graphics/util/draw.cpp:512–518` (`full_float24_in_0_to_1`: *"Remap the full [0...2) float24 range to [0...1)"*, `z_min *= 0.5f; z_max *= 0.5f`), called from `src/graphics/vulkan/command_processor.cpp:3928–3933` with that argument set to `host_render_targets_used` | the viewport halves depth produced by rasterisation |
| the **Direct3D 12** translator halves **shader-written** depth too | `bd833a2` `src/graphics/pipeline/shader/dxbc_translator_om.cpp:1575–1588`: *"if not converting, but the shader writes depth explicitly, for float24, need to scale it from guest 0...1 to host 0...0.5 … as viewport scaling doesn't apply to oDepth"* | D3D12 multiplies `oDepth` by 0.5 |
| the **SPIR-V (Vulkan)** translator does **not**, at the pin, at v0.14.0 or at v0.15.0 | no such scaling in `src/graphics/pipeline/shader/spirv_translator*.cpp` at `bd833a2`, nor in `src/gpu/xenos/pipeline/shader/spirv_translator*.cpp` at `54dc932` (v0.14.0) and `0a5135f` (v0.15.0) | on Vulkan, shader-written depth reaches the host target **unhalved**, where every other depth is halved |
| upstream adds it **after v0.15.0**, on `development` only | `aee7113c` (2026-12-18, #794, *"complete the render target formats, EDRAM aliasing and primitive types on Vulkan"*): in `CompleteFragmentShaderInMain`, *"Float24 oDepth is scaled 0...1 to host 0...0.5, viewport scaling skips oDepth"*, then `depth * 0.5` when `kSysFlagDepthFloat24` is set; present at `development` `173734e0` in `spirv_translator_rb.cpp:1360–1374`. **In no release** | the SPIR-V path gets the D3D12 path's halving |
| with `depth_float24_convert_in_pixel_shader` on, the pin's SPIR-V path takes shader-written depth *"already in guest [0, 1]"* and converts it | `bd833a2` `src/graphics/pipeline/shader/spirv_translator_rb.cpp:1365–1380` | the setting of the owner's proposed trial sends `oDepth` down another path |

**What this establishes, and what it does not.** It establishes, **from the source only**, that on
the Vulkan path of our SDK a depth the title writes from a shader reaches the host target
**unhalved** while every other depth is stored halved, and that upstream itself treated the missing
halving as a defect, after v0.15.0. That the unhalved value is then **read back doubled** — the
factor M3-B-R measured — **would** follow from the halved convention, but **no read-back code
(resolve, EDRAM transfer, depth sampling) is cited here**: that step is a **HYPOTHESIS**. It does **not** establish that this is what happens in the
title's frames (that is the owner's capture), nor that it causes the haze, the blur or the confetti
(M3-B-R's own hypothesis), nor anything about Windows — where the D3D12 path already halves, so the
same frames **might** not double there; **not verified**, and Windows is not built here. The consequences for
LOT-05C-C's candidates are in `docs/LOT-05C-C_SDK_V0150_STUDY.md` §7.

---

## 6. For the owner — the questions this consolidation cannot answer

Grouped with LOT-05C-C's arbitrages in `docs/LOT-05C-C_SDK_V0150_STUDY.md` §13; listed here so this
document is complete on its own.

| | Question |
|---|---|
| **Q-1** | `BUG-008`, *"trois occurrences cumulées"*: three **new** occurrences on 2026-12-14, or a total counted another way? With which sessions and timestamps? |
| **Q-2** | R-30 / R-31: which tree is *"l'ancien portage"*, which SDK generated it, and which of the counts quoted in `docs/BUG-007_DIAGNOSIS.md` (364 `.cpp`, 627 / 732) were made on it? |
| **Q-3** | `BUG-003`: keep haze and blur in one entry, or split them now that M3-B-R places them in two passes? |
| **Q-4** | H3 and H6: the ranks to record (H6 lowered to what; H3 against H1 and H2)? |
| **Q-5** | The details of M7 and M2 listed as MISSING in §1, if the owner wishes them recorded |
| **part-1 D-1 to D-3** (not LOT-05C-D's arbitrages D-1 to D-4) | the three decisions M3-B-R leaves open (§2.4) — **settled by the owner on 2026-12-21 (LOT-05C-D message)**: **M3-B-G abandoned** for the scenes studied; **M2-F postponed** without a date; the `depth_float24_convert_in_pixel_shader` session **was run locally** as M3-C and M3-C2 — reported, not verified in the cloud — on the local candidate dated `candidate-20261208-1715`, whose identity with LOT-05C-B's A-candidate is **not established** and must not be presumed (the owner's words). Its results are recorded in §7.5, as Q-5 asks; their continuation (M3-D, 0107) is LOT-05C-D's |

**After this lot (owner, 2026-12-21, reported):** 0104 stays in the A-candidate. Q-1 to Q-5 were still open at that point; they are answered in §7 (F-102).

---

## 7. The owner's answers, 2026-12-21 evening (F-102) — Q-1 to Q-5

The owner's words first; every figure is **REPORTED** from the owner's machine and **not verified
in the cloud**.

### 7.1 Q-1 — `BUG-008`

*"Trois occurrences supplémentaires de BUG-008 pendant les sessions du 14 décembre : M2-R : une à
14:52:27. M2-G : deux, horaires à récupérer localement. Ne pas confondre avec le cumul historique."*

| | |
|---|---|
| REPORTED | **three additional** occurrences on 2026-12-14: **one in M2-R at 14:52:27**, **two in M2-G** |
| MISSING | the two M2-G timestamps (to be recovered locally); the time zone of 14:52:27 is not stated |
| the count | **3 new on 2026-12-14** (scope: M2-R and M2-G only; nothing is stated for the other sessions of that day, M1, M3-A, M3-B-R) and, kept apart, the **5 historical** occurrences in three sessions of `docs/ANOMALIES.md` (scope: the 22 sessions kept up to 2026-12-12). No sum is the owner's: *"Ne pas confondre avec le cumul historique"* |

### 7.2 Q-2 — the provenance of R-30 and R-31

| | Old tree | Current tree |
|---|---|---|
| identified by | `wc2010_pch.h` | `fifawc10_pch.h` |
| generated C++ files | **364** | **348** |
| `REX_ENTER_GLOBAL_LOCK` | a change of the **MSR bit** | a **recursive mutex** |
| SDK | **to be confirmed locally** | the pin (eleven patches) — as the project records it, not re-verified here |

* **R-30 reproduced on the current candidate**: **zero** occurrences of the five markers searched.
* **R-31 on the current candidate**: **132 / 132** reservation loads preceded by the lock in
  `default`, **481 / 481** in `fifadllzf`.
* The provenance of the figures **629 / 734** and of **"5 outside"** is **to be corrected** (the
  owner). That they come from the old tree is a reading here, **not stated** by the owner.
* The provenance of **627 / 732** is **to be verified separately**; they are **not replaced without
  proof**.

All REPORTED. So, by the owner's report, R-30's conclusion holds on the current tree, and R-31's
*"not a lock, and it excludes nothing"* described the old tree's MSR-bit lock, not the current
tree's recursive mutex.

### 7.3 Q-3 — `BUG-003` subdivided

*"Conserver BUG-003 comme anomalie principale. Créer deux subdivisions : BUG-003a — Brume
excessive. BUG-003b — Flou généralisé et profondeur de champ. Suivi et validation indépendants.
Conserver BUG-002 distincte."* Done in `docs/ANOMALIES.md`; both subdivisions **open**.

### 7.4 Q-4 — the ranks of `BUG-007`'s hypotheses

| Hypothesis | The owner's rank |
|---|---|
| **H0** | the **preferred reading of the address** |
| **H1**, **H2** | **high priority, same rank** |
| **H3** | **medium priority, open** |
| **H4** | **low priority, open** |
| **H5** | **rejected within the scope actually analysed** |
| **H6** | **low priority, open** — keeping in particular the **residual risk of concurrent ordinary writes** |
| `sub_82050908` | kept as the **priority localisation lead**, with **no causal attribution before M4/M5** |

H7 to H9 are not ranked by this answer and keep their entries as written.

### 7.5 Q-5 — every available result of M7, M2, M3-A, M3-B-R, M3-C and M3-C2

*"Oui, consigner tous les résultats disponibles […] Distinguer mesures rapportées, vérifications
cloud, hypothèses et informations manquantes."* What the project has received, in one place:

| Mandate | REPORTED | VERIFIED IN THE CLOUD | HYPOTHESIS | MISSING |
|---|---|---|---|---|
| **M7** | done; `sub_82050908` stays the priority lead | — | that it is `BUG-007`'s fault site (none before M4/M5) | M7's four answers (§1, row 5) |
| **M2-R, M2-G** | no visible difference; gamma's effect undetermined; `BUG-001` reproduced in G; `BUG-007` not reproduced; `BUG-008` once in R (14:52:27) and twice in G | — | — | the `vulkaninfo` answer, cache sizes, per-scene haze/blur, the G timestamps. **M2-F postponed without a date** |
| **M3-A** | RenderDoc capture and replay validated; texture extraction and automated analysis possible | — | — | version, capture mode |
| **M3-B-R** | §2 | §5: the Vulkan path does not halve shader-written float24 depth; D3D12 does; upstream `aee7113c` adds it after v0.15.0 | the doubling as the cause; the read-back step (§5) | §2.3. **M3-B-G abandoned for the scenes studied** |
| **M3-C** | run with `--depth_float24_convert_in_pixel_shader` on the local candidate `candidate-20261208-1715`; **favourable results**; confetti: **8 draws**, their maximum depth **0.5**; the depth buffer **0.987–0.995 in R** and **at most 0.4995 in C**, so **the depth test can now reject fragments**; the visual result judged **satisfactory** | — | that the setting acts through the depth path M3-B-R named (consistent, not shown) | **the number of fragments actually rejected was not measured**; the candidate's **identity with the A-candidate is not established** and must not be presumed |
| **M3-C2** | visual validation without RenderDoc; **favourable results**, no regression perceived (audio crackle persists, `BUG-001`) | — | — | its details; the candidate's **identity with the A-candidate is not established** — M3-C2 also ran on `candidate-20261208-1715` |

Their continuation (M3-D, the back-port 0107) belongs to LOT-05C-D and is recorded there.
