# LOT-01 — Comparing the two copies of the game

Measured 2026-12-06. No game was run, no original data was changed, and no guest code was
generated. Each row says whether it is **measured**, **read** or **unavailable**.

**State on 2026-12-07.** The measurements below stand. The **recommendation of §5 does not**: it
priced re-deriving the configuration at *"days to weeks"*, an estimate; F-017 measured it at 1.4
seconds for the pointers, the owner kept our own copy (F-020), and a match was played from the
rebuilt configuration (F-028). §5.1 and §5.2 are kept as the reasoning of that morning. The two
copies compared here are **ours and upstream's** — 0.0.0.3 and 0.0.0.2 of the same PAL release
(F-016). The technical referential is not a third copy: it was built from ours (F-035).

## 1. What reference data actually exists

This matters more than anything below, because most of the comparison the mandate lists **cannot be
done**: the upstream project publishes almost nothing about its own copy.

| Reference datum | Published? | Where |
|---|---|---|
| SHA-256 of `default.xex` and `fifadllzf.xex` | **yes** | `launcher/GameSource.cs` |
| Region and languages | **yes**, in prose: *"Europe (En, Es, Nl)"* | `README.md`, `BUILDING.md` |
| Load address of `default.xex` | **yes**, `0x82000000` | comment in `pc/config/default.toml` |
| End of `default.xex`'s image | **yes**, `0x821F0000` | same comment |
| Mapping address of `fifadllzf.xex` | **yes**, `0x82300000` | same comment |
| 17 024 code-pointer targets + the data word holding each | **yes** | `pc/config/fifadllzf_pointers.toml` |
| 659 the same for `default.xex` | **yes** | `pc/config/default_pointers.toml` |
| 13 + 1 function starts, `setjmp`/`longjmp`, `function_table_base` | **yes** | `pc/config/*.toml` |
| Seven function entry points named in prose or code | **yes** | `pc/fixes/boot_fixes.cpp` |
| **Title id** | **unavailable** | — |
| **Media id** | **unavailable** | — |
| **Executable version** | **unavailable** | — |
| **Section table of the decompressed images** | **unavailable** | — |
| **Entry points** | **unavailable** | — |
| **Import and export tables** | **unavailable** | — |
| **Image size of `fifadllzf.xex`** | **unavailable** | — |
| **Any byte of either image** | **unavailable** | — |

So there is **no second image to compare against**. What can be compared is our image against the
*addresses and descriptions* the upstream project derived from its own. Nothing below claims more.

One further reference exists and is used here: a second, independent project
(`RamiChaaben8/Fifa_World_Cup_2010_PC_Port`, MIT) published a **verbatim disassembly** of nine
instructions of its own copy, with their addresses. That is the only published instruction-level
reference data in the corpus, and it turns out to be the decisive one.

## 2. Our copy, measured

From the J0 identification report of the technical referential, read from plaintext header fields
without decrypting anything.

| | `default.xex` | `fifadllzf.xex` |
|---|---|---|
| SHA-256 | `DCE08CE3…E287` | `788474D3…6485` |
| Load address | `0x82000000` | `0x82300000` |
| Loaded image size | `0x1F0000` | `0x1850000` |
| End of image | `0x821F0000` | `0x83B50000` |
| Encryption / compression | normal (AES) / normal (LZX) | the same |
| Imported libraries | `xam.xex`, `xboxkrnl.exe` | the same |
| Library versions | 2.0.9328.0 (min 2.0.8955.0) | the same |

| Title field | Value |
|---|---|
| Title id | `454108E4` |
| Media id | `6CCD3565` |
| Region | PAL, `0x00FF0000` — every PAL bit, no NTSC bit |
| Version | `0.0.0.3` |
| Disc | XGD2, 49 files, 8 folders, nothing past the end of the image |

## 3. The comparison, test by test

### 3.1 Fingerprints — differ, and packaging does not explain it

**Measured.** Both differ from the published ones. Stripping trailing sector padding changes the
hash without matching it. So this is not an extraction artefact.

### 3.2 Load geometry — identical

**Measured against read.** Their comment states `default.xex` at `0x82000000` ending at
`0x821F0000`, and `fifadllzf.xex` mapped at `0x82300000`. Our image: `0x82000000`, size `0x1F0000`
(so ending at `0x821F0000` exactly), and `0x82300000`. **Three values out of three agree.**

A different *build* of the same title keeps its load addresses and, here, the loader module's image
size to the page. This rules out a wholesale relocation and rules out a different title.

### 3.3 Their pointer configuration against our function starts — **circular, no information**

17 023 of their 17 024 `fifadllzf` targets, and 659 of 659 `default` targets, are exactly function
starts in our generated code (**measured**). **This proves nothing**: those very files are included
in our own manifest, so our code generator was told to put a function start at each one. The test
measures our configuration against itself. It is recorded here only because it is the first thing
anyone would try, and it is worthless.

### 3.4 The seven entry points named in prose — **all land mid-function**

**Measured**, and non-circular: these seven addresses appear in **neither** project's configuration
files, so nothing seeded them. They are the functions `pc/fixes/boot_fixes.cpp` and the other
project's notes name by address and by role.

| Role, as the external projects describe it | In our image |
|---|---|
| the per-frame front-end update that faults without the database | 336 bytes **inside** a function |
| the front-end update that calls it | 680 bytes inside |
| the database allocator | 208 bytes inside |
| the registry getter | 224 bytes inside |
| the boot task | 120 bytes inside |
| the database constructor | 160 bytes inside |
| the save enumeration caller | 48 bytes inside |

**Not one is a function start in our image**, in a function set that already contains 103 442 starts.
Every one is a few hundred bytes past the nearest one. So their addresses are wrong for our copy by
small, varying amounts.

### 3.5 Instruction content at a published anchor — **thirteen of thirteen, displaced by 0x600**

**Measured.** The other project published thirteen instructions of its own image with addresses. Our
generated code carries each guest instruction as a comment, so the comparison is direct. Taking
their addresses and adding `0x600`:

| Their address | Instruction | Ours at +0x600 | |
|---|---|---|---|
| `0x8319C5DC` | `li r11,-1` | `li r11,-1` | identical |
| `0x8319C5E8` | `std r11,80(r1)` | `std r11,80(r1)` | identical |
| `0x8319C610` | `lis r11,-31834` | `lis r11,-31834` | identical |
| `0x8319C614` | `li r3,633` | `li r3,633` | identical |
| `0x8319C618` | `addi r30,r11,16428` | `addi r30,r11,16428` | identical |
| `0x8319C620` | `bl sub_8319C170` | `bl 0x8319c770` | same instruction, target **+0x600** |
| `0x8319C640` | `bl 0x838D7E5C` | `bl 0x838d7e7c` | same instruction, target **+0x20** |
| `0x8319C654` | `lwz r11,0(r30)` | `lwz r11,0(r30)` | identical |
| `0x8319C660` | `ld r3,80(r1)` | `ld r3,80(r1)` | identical |
| `0x8319C664` | `mr r5,r31` | `mr r5,r31` | identical |
| `0x8319C668` | `mr r4,r27` | `mr r4,r27` | identical |
| `0x8319C66C` | `mtctr r11` | `mtctr r11` | identical |
| `0x8319C670` | `bctrl` | `bctrl` | identical |

**Eleven identical, two branches whose only difference is their target, nothing differing.**
`li r3,633` — the XAM ordinal `0x279` — occurs **exactly once** in our whole 19 MB of code, as it
does in theirs. The containing function is displaced by the same `0x600`: theirs starts at
`0x8319C5D0`, ours at `0x8319CBD0`.

> **Correction.** An earlier version of this document said *eight of nine*. That was wrong twice
> over, and both faults were mine. The listing has thirteen instructions, not nine, and I had taken
> only part of it; and the `bctrl` our generator writes carries a **trailing space** in its comment,
> which my exact-string comparison counted as a difference. With the whole listing and whitespace
> normalised, nothing differs.

The second branch is the more interesting line of the table. `bl` to the import thunk region drifts
by **`+0x20`**, not `0x600`, in the same instruction stream — so the two images differ by a
displacement that **varies by region**, measured here at two values rather than inferred.

### 3.6 A second content anchor — the same unique constant

**Measured.** The upstream project's boot fix says the game database is a **0x6C6D0-byte** object.
In our image, `ori r3,r3,50896` (the low half of `0x6C6D0`, loaded into the first argument register
— an allocation size) occurs **exactly once** in 103 442 functions. The code upstream describes is
in our image.

### 3.7 Is the displacement uniform? — **inconclusive**

**Measured, and the answer is that the method cannot tell.** Searching for a global shift that makes
their 17 024 targets land on function starts our analyser found *independently* (81 082 of them,
excluding every configured address) gives no winner: the best candidate matches 2 236 of 17 024, and
every other offset matches about 2 000. A per-megabyte modal offset gives tiny values (±8 to ±136
bytes) with counts in the dozens. Both are consistent with chance, because those regions are dense
with small functions.

So: two drifts are **measured** — `+0x600` in the `0x8319C…` neighbourhood and `+0x20` for the
import thunk at `0x838D7…`, both from the single instruction stream of §3.5. A **general** drift
profile is **not established**: the statistical search cannot separate signal from the density of
small functions, and no third anchor has been pinned down.

## 4. Distinguishing the four possibilities

| | Verdict | Supported? |
|---|---|---|
| A packaging difference | **no** | padding does not explain the hashes (§3.1); the code is at different addresses (§3.4, §3.5) |
| A language or region difference | **likely the origin** | both copies are European; the published one is En/Es/Nl, ours is PAL with every PAL bit; a different language SKU changes resources and shifts code |
| A displacement of addresses | **yes, demonstrated locally** | the same nine instructions at a uniform `+0x600`, the same unique constants, identical load geometry (§3.2, §3.5, §3.6) |
| An effective modification of the code | **not supported** | every instruction compared is identical; the two distinctive immediates and both unique constants are present and unique |

**The two copies are the same game, built twice.** The instructions match; the addresses do not.

## 5. Verdict

> ### Adaptation substantielle.
>
> Not *direct compatibility*: their addresses are wrong for our copy, and §3.4 shows it on seven
> independent entry points.
> Not *limited adaptation*: it is not a constant shift that could be corrected arithmetically, and
> §3.7 shows we cannot even demonstrate one.
> Not a *different game*: §3.5 and §3.6 show the same code with the same unique constants.
>
> **Every address in `pc/config/` has to be re-derived against our copy — or we use the copy those
> addresses were derived from.**

### 5.1 Why acquiring the exact edition is the better route

| | Re-derive against our copy | Acquire the published edition |
|---|---|---|
| What it costs | the 17 024 code pointers, the function starts, `setjmp`/`longjmp`, `function_table_base`, and the boot fix's hook address, all re-found; days to weeks | the price of a used disc, plus ripping |
| What it risks | this is the work that produced the technical referential's state: 5 373 unvalidated seeds, 1 146 one-instruction function fragments | nothing technical |
| What it leaves | a configuration only we can maintain, diverging from upstream for ever | upstream's configuration valid as it stands, and every future upstream change usable |
| The launcher | would have to be taught our hashes | passes as shipped |
| Effect on the goal | the port becomes a recompilation project again | the port stays a **platform** project, which is the whole point of the pivot |

**Recommendation: acquire the edition the project publishes.** It is the only route that keeps the
mandate's own principle — *reduce redundant work and concentrate on what is specific to Linux and
macOS*.

### 5.2 The edition to look for

| | |
|---|---|
| Platform | Xbox 360, XGD2 disc |
| Title | *2010 FIFA World Cup South Africa* |
| Title id | `454108E4` — the same as ours, so this does **not** discriminate |
| Region | Europe |
| Languages on the sleeve | **En, Es, Nl** (English, Spanish, Dutch) |
| `default.xex` SHA-256 | `D0DF5465E077EAEBEADDA252C786D9322551AB13EF23AAD461836E510971337D` |
| `fifadllzf.xex` SHA-256 | `462676F9FBAB83530C2659E79AA43E3DBE81B43DC917DB9299933C19FA34905D` |
| Media id | **not published** — cannot be used to pick a disc |
| Executable version | **not published**; ours is `0.0.0.3` |

**Ours is most likely a different language SKU of the same European release.** The sleeve languages
are the only field that can be checked before buying; the two hashes are the only ones that settle
it afterwards. Both of our own module hashes are recorded above, so a second disc can be told apart
from ours immediately.

A cheaper intermediate step, if a disc is hard to find: ask the upstream author for the media id and
executable version of their copy. Two numbers would turn "most likely a language SKU" into a fact
and would let a listing be judged before purchase.

## 6. What this comparison does not establish

- Any section table, entry point, import or export comparison. **No reference data exists** (§1).
- That the displacement is `0x600` anywhere but in one neighbourhood (§3.7).
- That no byte of code differs between the two builds. Nine instructions and two constants were
  compared, out of about 4.8 million instructions.
- That re-deriving the configuration would fail. It would be the referential's work again, with
  better tools; the argument against it is cost and divergence, not impossibility.
