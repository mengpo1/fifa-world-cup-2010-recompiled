# LOT-05C-D — Local mandate M3-D: the setting and patch 0107, compared on one build

**Prepared 2026-12-21, in the cloud. Begun by the owner: session R-W is run (reported on 2026-12-23,
below).** It runs on the **owner's machine**, by the owner;
nothing here is run from the cloud. **Authorised by the owner on 2026-12-21 (F-101, D-1)**: the four
configurations R, S, P and PS, **without regeneration of the guest code** (D-4: F-096 is not
extended, no regeneration for M3-D). Each launch of the game still rests on the owner's word at the
time. The dossier is `docs/LOT-05C-D_FLOAT24_ODEPTH_BACKPORT.md`; this document supersedes its §10.
**D-5, decided on 2026-12-21 (F-104)**: if no conforming port built against A exists, its build is
authorised **as M5, under F-096 and its initial conditions only** — step 1.2b below (F-104 names M5
or M4; only M5's build conforms here); M3-D itself stays without regeneration.

**The block of 2026-12-22 (F-107) is met, by the owner's report of 2026-12-23, not verified in the
cloud**: the M5 build's object comparison says `IDENTICAL` on 359 objects, and the headers, static
libraries, compiler and compile commands are the same. No waiver was given. Also reported: A+0107's SDK
built, `$PORTAD` prepared, only the graphics plugin differing from `$PORTA` over 389 files compared;
session **R-W run** on the A-candidate, nine private captures. M5's block, run again as corrected since,
confirms R-134 and R-135.

**R-W, first results (REPORTED on 2026-12-23, not verified in the cloud)**: the depth storage defect is
reproduced, 189 pixels out of 189 agreeing; the conversion is confirmed off in the nine captures (§4.1);
blur and haze are reproduced, as §2 expects of R. The further pass, for the confetti and the missing scenes, is
R-W2, below; R-M is still to run. S, P and PS are not reported: no comparison exists yet, and §7's table is not filled.

**R-W2, the further pass of R, is done (REPORTED on 2026-12-24, not verified in the cloud; F-109)**: 989 seconds, 37
captures, 11 of them with the confetti, the ten selected replays finished. The interpretation and the SPIR-V check
(§4.1) remain. **No conclusion is drawn before the owner's definitive report.**

**Which run stands for R (the owner, 2026-12-24; R-139, F-109 §6)**: `--user_data_root` was wrong in this mandate and
was corrected on the owner's machine **between R-W and R-W2** (REPORTED). **R-W is kept as a historical observation**,
made without the intended saves. **R-W2 is the comparison's reference**, subject to its definitive report. R-M, S, P
and PS use R-W2's corrected structure, below.

The rules common to every local mandate apply (`docs/LOT-05C-B_LOCAL_MANDATES.md`, *Rules common to
all of them*): the milestone, the current candidate's binaries and generated code, the saves and the
**existing shader caches are never touched**; the configuration is given on the **command line of one
session**, never in `userdata/fifawc10.toml`; one variable per comparison; haze, blur and confetti
are judged **separately**; captures, logs and binaries are game data and **stay on the owner's
machine**; a freeze, a `BUG-007` storm or anything unexpected **stops** the session.

Throughout: `$REPO` is a checkout of this branch, `$PORTA` the folder the port **built against the
A-candidate SDK** runs from (where `librexgpu-xenos.so` sits beside `fifawc10`), `$PORTAD` its copy
for A+0107 (step 2), `$C1715` the folder of the local candidate `candidate-20261208-1715`, `$EXP` a
**new** folder for this mandate's experimental caches, logs and notes. None of these paths is to be
sent.

---

## 0. What changed since the dossier's §10, and why

| | |
|---|---|
| **The setting's value is imposed in every session** (owner, D-3) | the local launcher now passes `--depth_float24_convert_in_pixel_shader` **by default**, and `DEPTH_CONVERT=0` turns it off. No session of M3-D may rely on that default: each states the value twice, in agreement (§3), and the value actually in force is **checked in the capture** (§4.1) |
| **No build of the port, hence no regeneration** (D-1, D-4) | the dossier's §10.2 proposed, as its first way, to *build* the port against A+0107. That was wrong as written: building the port against another SDK **re-runs the code generator** (the build's own rule; `docs/LOT-05C-B_LOCAL_MANDATES.md`, M4). M3-D therefore builds **nothing**: A+0107's folder is A's folder with **one file replaced** (step 2), on the grounds of §1 |
| **M3-B-R and M3-C are not substitutes** (owner) | M3-C and M3-C2 ran on `candidate-20261208-1715`; its identity with the A-candidate is **not established** and is not presumed. R and S are therefore **run**, not taken from earlier sessions, unless step 1.3 proves the identity — and even then the four sessions are run, for comparable warm-up and the same scenes |

## 1. Why A+0107 is A's folder with one file replaced — what is established, what is inferred

* The GPU plugin is loaded **from the executable's own folder**, by file name, at run time
  (`src/system/gpu_plugin_loader.cpp:57–63` at the pin): `GetExecutableFolder() /
  "librexgpu-xenos.so"`.
* The cloud compared the installed A and A+0107 SDKs file by file (`tools/check_depth_fix.py
  installed`, in CI on every push): **everything is identical except `lib/librexgpu-xenos.so`** and
  the build's own records; the three other ELF files differ only in the loader's RUNPATH bookkeeping,
  with **identical code and data**. The generated code, the headers and the generator are the same.
  So A and A+0107 differ **in code and data** in that one file alone. ESTABLISHED in the cloud.
* *Inferred from the source and the dynamic loader, not tested*: A+0107's plugin names
  `librexruntime.so` as `NEEDED` with a RUNPATH pointing into `$SDKAD`; in a process started from
  `$PORTA`'s executable, `librexruntime.so` is already loaded from `$SDKA`, and the loader reuses it by
  soname. The two copies have identical code and data, so a port built against A, with its staged
  `librexgpu-xenos.so` replaced by A+0107's, runs the same code a port built against A+0107 would
  run. **No compilation, no generator.** Checked at run time by step 3.4.

Consequence: M3-D needs **a port already built against the A-candidate SDK** (`$PORTA`). Building one
is M5's business, under F-096's own condition (the generated code identical,
`tools/compare_generated_trees.py`); **it is not part of M3-D**. If no such build exists on the
owner's machine, it is built **as M5** under F-096, which the owner confirmed on
2026-12-21 still applies to those builds despite F-102's general ban on new regeneration (D-5,
F-104): step 1.2b. That build is M5's, **not M3-D's**; it is the only exception, limited to
the A-candidate and to F-096's initial conditions — **no** extension to A+0107, B or C, and **no**
substitution of any file in the current candidate.

## 2. The four configurations

| | Folder | Plugin | `--depth_float24_convert_in_pixel_shader` | `DEPTH_CONVERT` | Expected if the oDepth halving is the operative mechanism |
|---|---|---|---|---|---|
| **R** | `$PORTA` | A's | **off**: `--no-depth_float24_convert_in_pixel_shader` | `0` | as M3-B-R: depth read back ×2, haze, blur, confetti in front |
| **S** | `$PORTA` | A's | **on**: `--depth_float24_convert_in_pixel_shader` | `1` | as M3-C/C2: factor gone, haze and blur gone, confetti can be rejected |
| **P** | `$PORTAD` | **A+0107's** | **off** | `0` | **as S** for the factor, haze, blur and confetti |
| **PS** | `$PORTAD` | A+0107's | **on** | `1` | **identical to S** (no double conversion: in conversion mode 0107's branch is not reached, §7 of the dossier) |

R ↔ P differ by the plugin alone; R ↔ S and P ↔ PS by the setting alone; S ↔ PS by the plugin alone.

---

## Step 1 — Identify everything before any launch (no launch, no build of the port)

### 1.1 The SDKs, built locally from this branch

```bash
mkdir "$EXP"                                # must not exist yet
cd "$REPO" && git rev-parse HEAD            # record it
# the out-links keep both SDKs from garbage collection while $PORTA and $PORTAD use them
SDKA=$(nix build .#rexglue-sdk-candidate-a --out-link "$EXP/sdk-a" --print-out-paths | tail -1)
SDKAD=$(nix build .#rexglue-sdk-candidate-a-depth --out-link "$EXP/sdk-a-depth" --print-out-paths | tail -1)
python3 tools/check_sdk_variant.py --sdk "$SDKA"  --expect candidate-a
python3 tools/check_sdk_variant.py --sdk "$SDKAD" --expect candidate-a-depth
python3 tools/check_depth_fix.py installed --base "$SDKA" --variant "$SDKAD"
echo "$SDKA"; echo "$SDKAD"
sha256sum "$SDKA/lib/librexgpu-xenos.so" "$SDKAD/lib/librexgpu-xenos.so"
```

**Expected**: both `check_sdk_variant` lines `OK`; `check_depth_fix installed` `OK`; the store paths
those the cloud and CI built — `/nix/store/8bsjj9irdrh4zlndr9497f5c55x7yaai-rexglue-sdk-0.10.1-candidate-a`
(recorded in `nix/candidate-sdk.json`) and
`/nix/store/r9jhp92kgr75pd1iyfjwj8ds796gc0x6-rexglue-sdk-0.10.1-candidate-a-depth`. A different path
means a different input (flake lock, patches, checker): **stop**. These paths and the two plugin
hashes are derived from public sources and may be sent. For reference, the plugins measured in the
cloud (the lot's own builds) at those same store paths hash to
`28163f8ff82d7ae995b93f0ac5b196fa0edcfdfa31549aa96f0e4c611cb7dbf6` (A) and
`47f512be0fcd9b65f2b386c8b8abfd0daa21b8ec7f3fa9e0005244e1e72717b0` (A+0107); a
different hash at the same path points to a build that is not bit-reproducible, **not** a reason to
stop — the plugin that counts is the one built locally and staged in step 2. If one of these two SDK
builds is refused by its own test check, F-105 applies: one re-run by hand with `--cores 1`, if and
only if it is F-042 as defined there.

### 1.2 The A port — fingerprints

```bash
cd "$PORTA" && find . -maxdepth 1 -type f \( -name fifawc10 -o -name '*.so' \) -exec sha256sum {} + \
  | sort -k2 > "$EXP/porta.sha256"
readelf -d "$PORTA/fifawc10" | grep -E 'RUNPATH|RPATH'
sha256sum "$PORTA/librexgpu-xenos.so"
```

**Expected**: the executable's RUNPATH names `$SDKA` (the `8bsjj9ir…` path) and **no other SDK**; the
staged `librexgpu-xenos.so` has **the same hash as `$SDKA/lib/librexgpu-xenos.so`**. Record also how
`$PORTA` was made (M5, its `compare_generated_trees.py` verdict, its `compare_object_code.py --complete`
verdict: 359 objects, exit status 0 — F-107). **A conforming `$PORTA` is one for which the
RUNPATH, the plugin's hash, BOTH verdicts, `IDENTICAL`, and what step 1.2b asks at 5 and 6 (headers,
static libraries, compiler, compile commands the same; `ldd -r` without an undefined symbol) are established**; a result missing, or any
other, is a check that fails. **If a conforming `$PORTA` exists, reuse it** and go to step 1.3. **If none exists**, go to
step 1.2b. **If one exists but a check fails**: stop and report — do not build over it.

### 1.2b Only if no conforming A port exists — build it as M5, under F-096 (D-5, F-104)

This step is **M5's build** (the full A-candidate, `rexglue-sdk-candidate-a`), exactly as
`docs/LOT-05C-B_LOCAL_MANDATES.md` M4 steps 1 to 6 describe it, with `$SDKA` from step 1.1. **An M4
build does not conform for M3-D**: it is linked against `rexglue-sdk-candidate-a-diag` (0101–0103
only), while A+0107 is the full A-candidate plus 0107, so swapping A+0107's plugin into an M4 folder
would mix two patch sets; step 1.2 refuses it (its RUNPATH does not name `$SDKA`). M4 may still be
built for its own purpose under F-096, but it is not `$PORTA`. It is the **only** regeneration in this procedure, and it is F-096's:

1. a **new, isolated** private tree, beside and never in place of the current candidate's; its
   `generated/` **copied** from the current candidate's tree; the current candidate, its folder, its
   binaries, its generated code and its SDK link are **not touched** (`$EXP/current-before.sha256`:
   the same `find … sha256sum` as step 1.2 over the current candidate's run folder, compared after);
2. `python3 tools/check_sdk_variant.py --sdk "$SDKA" --expect candidate-a` before configuring;
3. configure and build against `$SDKA` (`-Drexglue_DIR=$SDKA/lib/cmake/rexglue`);
4. **`tools/compare_generated_trees.py`** between the current candidate's `generated/` and the new
   tree's: **`IDENTICAL`** required (the three bookkeeping files set aside by name excepted);
5. **`tools/compare_object_code.py --complete`** on **every object of the two builds**, with both
   `--path` pairs (the two trees, and the eleven-patch SDK against `$SDKA`), by the exact command of
   M4 step 5 (whole, for M5, in that document's M5 section): **`IDENTICAL`** required, on 359 objects; `CANNOT TELL`, or a verdict `WITHIN` one folder, is not it (F-107). The
   installed headers, the SDK's static libraries, the compiler and the compile commands **the same**, by the commands given there;
6. `ldd -r` on both binaries: no undefined symbol.

**Any unexpected difference at 4, 5 or 6 stops the procedure**: no session, no M3-D; the owner is
given a diagnosis (which files or sections differ, by name and size, never their content) before
anything continues. When all pass, the new tree's run folder is `$PORTA`; go back to step 1.2 and
record its fingerprints.

The hashes of `fifawc10` and of the game module identify private binaries: they are **recorded
locally** in `$EXP/porta.sha256`; what is sent is the verdicts (*same / different*), and the hashes
only if the owner chooses.

### 1.3 `candidate-20261208-1715` — what it is, without presuming

```bash
cd "$C1715" && find . -maxdepth 1 -type f \( -name fifawc10 -o -name '*.so' \) -exec sha256sum {} + \
  | sort -k2 > "$EXP/c1715.sha256"
readelf -d "$C1715/fifawc10" | grep -E 'RUNPATH|RPATH'
diff "$EXP/c1715.sha256" "$EXP/porta.sha256" && echo "same binaries as the A port"
```

Read the store path its RUNPATH names against the recorded ones: **ten**
`l8k5skhg…-rexglue-sdk-0.10.1`, **eleven** `wdj0wmbh…-rexglue-sdk-0.10.1-eleven`, **A**
`8bsjj9ir…-candidate-a`, **A-diag** `…-candidate-a-diag`, **A+0107** `r9jhp92k…-candidate-a-depth`.

| Finding | Reading |
|---|---|
| RUNPATH names **A** and the binaries equal `$PORTA`'s | identical with the A port: M3-C ran on A. Recorded; R and S are still run (§0) |
| RUNPATH names **eleven** | it is (very probably) the current Linux candidate of F-048, built on 2026-12-08 against the eleven-patch SDK — **not A**. M3-C then measured the setting on the eleven-patch build: still evidence for the mechanism (0101–0106 touch neither the oDepth store nor the read-back), but **not** a measurement on A |
| anything else | recorded as found; no conclusion drawn |

*Observation from the cloud, not a proof*: the date in the name, 2026-12-08, is five days before the
A-candidate's patches existed (2026-12-13, F-093/F-094); if it is the build's date, the candidate
cannot be an A build.

### 1.4 The launcher, read once

The local launcher (the one that now passes the setting by default) is not in this repository; the
cloud could not read it. Read it and write down, in `$EXP/notes.txt`:

1. how `DEPTH_CONVERT` maps to the flag (which values turn it off; what an unset variable does);
2. where the launcher puts the arguments it is given, relative to its own flag (before or after);
3. which folder it starts the game from, and whether that can be `$PORTA` and `$PORTAD`;
4. that stderr is kept in a file of the run folder (reserve R-42, as in M4).

**Why both forms are given in §3 and must agree**: the setting is registered late, by the GPU
plugin, so the SDK keeps every unrecognised `--name`, `--name=value` and `--no-name` of the command
line and applies the **last one seen** when the plugin registers it (`src/core/cvar.cpp:616–633` and
`:240–256` at the pin); the command line outranks the environment variable
`REX_DEPTH_FLOAT24_CONVERT_IN_PIXEL_SHADER`, which outranks the configuration file. With
`DEPTH_CONVERT` and the explicit flag in agreement, the order the launcher uses does not matter. If
the launcher cannot start `$PORTA`/`$PORTAD` or does not forward arguments, start `./fifawc10`
directly from the folder with the arguments the launcher would have given, under the same
surveillance.

### 1.5 The caches that must not move

```bash
# SDK cache (.xsh, .xpso), then the driver's (Mesa: ~/.cache/mesa_shader_cache; NVIDIA: ~/.cache/nvidia/GLCache)
for d in <the existing shader cache folder> <the driver's cache folder>; do
  (cd "$d" && find . -type f -printf '%P %s %T@\n' | sort); done > "$EXP/cache-before.txt"
# the user data (saves, configuration) of the A port
(cd "$PORTA/userdata" && find . -type f -exec sha256sum {} + | sort -k2) > "$EXP/userdata-before.sha256"
```

Repeated at the end (§6) and compared: **unchanged**, or the mandate reports where and why. To keep
the saves out of reach, each configuration is given its own copy of the user data (§3.1, `--user_data_root`,
`src/system/runtime.cpp:32`).

### 1.6 The shared-memory names, if this is the A port's first session

M6's reading before the first session of the M5 build (`docs/LOT-05C-B_LOCAL_MANDATES.md`):
`ls -l /dev/shm | grep xenia_memory`, read-only, recorded; its rules on what is removed, and by whom, apply.

**Done before R-W, REPORTED on 2026-12-23** (F-108): no `xenia_memory` name present. R-42's check of stderr
(§1.4, 4) is done too, with a dummy process and again during R-W.

## Step 2 — Make `$PORTAD`: A's folder, one file replaced

```bash
cp -a "$PORTA" "$PORTAD"                                  # a real copy
test ! -L "$PORTAD/fifawc10" && echo "fifawc10 is a regular file"   # if not: stop, copy it with cp -L
install -m 0755 "$SDKAD/lib/librexgpu-xenos.so" "$PORTAD/librexgpu-xenos.so"
diff -rq "$PORTA" "$PORTAD"                               # expected: only librexgpu-xenos.so differs
cmp "$SDKAD/lib/librexgpu-xenos.so" "$PORTAD/librexgpu-xenos.so" && echo "A+0107 plugin staged"
```

`fifawc10` must be a regular file in `$PORTAD`: the plugin is looked up beside the **resolved**
executable, so a link back to `$PORTA` would load A's plugin. If the folder holds or links the game
data, the copy stays on the same machine; nothing leaves.

## Step 3 — The sessions

### 3.1 The experimental caches — one per configuration, never the existing one

```bash
mkdir -p "$EXP"/cache/{R,S,P,PS} "$EXP"/drv/{R,S,P,PS} "$EXP"/log
# the user data, one real copy each; R-W2 made and used user-R-b, which R-M takes up again: do not remake it
if [ -L "$PORTA/userdata" ] || [ -n "$(find "$PORTA/userdata/saves" -type l)" ]; then
  echo "STOP: userdata or its saves are, or hold, a link: nothing copied"
else
  for c in S P PS; do
    if [ -L "$EXP/user-$c" ] || [ -L "$EXP/user-$c/saves" ]; then echo "STOP: user-$c is a link"; continue; fi
    if [ -e "$EXP/user-$c" ]; then echo "user-$c exists: not copied again"
    else cp -a "$PORTA/userdata" "$EXP/user-$c"; fi
    diff -r "$PORTA/userdata/saves" "$EXP/user-$c/saves" && echo "user-$c: saves as the original"
  done
fi
find "$EXP/user-R-b" -maxdepth 1 -type l        # R-W2's folder, before R-M: must print neither it nor its saves
```

*saves as the original* must appear for S, P and PS **before each one's run W**; if it does not, or on `STOP`,
no launch. (After its run W, a
configuration's saves may differ: the title writes there.)

* SDK cache: `--cache_root="$EXP/cache/<cfg>"` (`src/system/runtime.cpp:34`).
* User data: `--user_data_root="$EXP/user-<cfg>/saves"` (`src/system/runtime.cpp:32`), and
  `"$EXP/user-R-b/saves"` for R: **the `saves` folder itself**, not the one above it, so that no run
  writes the A port's saves. If the port does not honour it (the folder stays
  untouched while `$PORTA/userdata` changes, §6), report it.
* **Corrected on 2026-12-24 (R-139, F-109 §6)**: this mandate first gave `"$EXP/user-<cfg>"`, one level too high, and
  the game did not see the copied saves. R-W ran that way; R-W2 did not.
* Driver cache, so that the existing one is neither used nor written, and each configuration warms
  its own: Mesa `MESA_SHADER_CACHE_DIR="$EXP/drv/<cfg>"`; NVIDIA `__GL_SHADER_DISK_CACHE_PATH="$EXP/drv/<cfg>"`
  (driver behaviour — not read in the cloud; check which applies with `vulkaninfo --summary`, kept
  locally).

### 3.2 Two runs per configuration, the same scenes

Order: **R, S, P, PS**. R's run W is **R-W2**; R-W is set apart (R-139) and is not a third run to repeat elsewhere.
For each configuration:

| Run | RenderDoc | Cache state | What it is for |
|---|---|---|---|
| **W** (warm-up and captures) | **yes**, as validated by M3-A | empty at start, filled by this run | the captures of §4; it also warms the configuration's own caches |
| **M** (measure) | **no** | the **same** folders, now warm | frame figures (§5), the owner's judgement, a few minutes of play (as M3-C2) |

The W run warms each configuration's caches under RenderDoc; if the owner wants a strictly
comparable warm state for M, a first run without RenderDoc may be added and discarded, the same in
all four configurations.

The same scenes in both runs and in all four configurations, in the same order, as M3-B-R: the
coaches (haze), the corners, the spectators, a replay, **the pre-match confetti**. The same segment
for the frame figures, timed by the same marks.

### 3.3 The command lines

R-W2's own command and cache folder are the owner's record, not read in the cloud. If R-W2 used another SDK or driver
cache than `cache/R` and `drv/R`, R-M takes R-W2's; and if that cache was not empty at the start of R-W2, write it
down: S, P and PS start on empty ones.

The only differences between configurations are the folder, `DEPTH_CONVERT`, the flag and the
cache, user-data and log names. The log level is the same in every run, on the command line.
The game's log is a file of its own (`--log_file`, `src/core/logging.cpp:43`), kept apart from
stderr (reserve R-42).

```bash
# R, run M: what is left to run for R, without RenderDoc (R-W2 is its run W)
env -u REX_DEPTH_FLOAT24_CONVERT_IN_PIXEL_SHADER -u REX_RENDER_TARGET_PATH_VULKAN \
    DEPTH_CONVERT=0 MESA_SHADER_CACHE_DIR="$EXP/drv/R" \
    <launcher, starting $PORTA> --no-depth_float24_convert_in_pixel_shader \
    --cache_root="$EXP/cache/R" --user_data_root="$EXP/user-R-b/saves" \
    --log_level=debug --log_file="$EXP/log/R-M.log"   2> "$EXP/log/R-M.stderr"

# P, run W
env -u REX_DEPTH_FLOAT24_CONVERT_IN_PIXEL_SHADER -u REX_RENDER_TARGET_PATH_VULKAN \
    DEPTH_CONVERT=0 MESA_SHADER_CACHE_DIR="$EXP/drv/P" \
    <launcher, starting $PORTAD> --no-depth_float24_convert_in_pixel_shader \
    --cache_root="$EXP/cache/P" --user_data_root="$EXP/user-P/saves" \
    --log_level=debug --log_file="$EXP/log/P-W.log"   2> "$EXP/log/P-W.stderr"

# S, run W  (PS: replace $PORTA by $PORTAD and S by PS)
env -u REX_DEPTH_FLOAT24_CONVERT_IN_PIXEL_SHADER -u REX_RENDER_TARGET_PATH_VULKAN \
    DEPTH_CONVERT=1 MESA_SHADER_CACHE_DIR="$EXP/drv/S" \
    <launcher, starting $PORTA> --depth_float24_convert_in_pixel_shader \
    --cache_root="$EXP/cache/S" --user_data_root="$EXP/user-S/saves" \
    --log_level=debug --log_file="$EXP/log/S-W.log"   2> "$EXP/log/S-W.stderr"
```

**After each start, check the folder really in use**, on the machine only (the line holds a private path):

```bash
grep -nE 'User data:|XamContentAggregateCreateEnumerator.* added [0-9]+ items' "$EXP/log/<cfg>-<run>.log"
```

**Expected**: `User data:` ends in `user-<cfg>/saves` (`user-R-b/saves` for R), and **at least one** line has a
non-zero count (others may say 0; the lines come only once the title asks). R-W2's log shows that root and two saves
(REPORTED); the first start of S, P and PS should find as many as were copied. Anything else: stop.

For S, P and PS, run **M** is the same line, without RenderDoc, with `W` replaced by `M` in the two file names
(`--log_file="$EXP/log/<cfg>-M.log"`, `2> "$EXP/log/<cfg>-M.stderr"`); the cache and user-data
folders are the **same** as in W.

`DEPTH_CONVERT=1` stands for "whatever value the launcher reads as on" (step 1.4). Before each run:
`grep -n 'depth_float24\|render_target_path' <the folder>/userdata/fifawc10.toml` prints nothing
(the configuration file sets neither). `render_target_path_vulkan` is left at its default (host
render targets): 0107 acts only there; on the `fsi` path the conversion is forced on
(`src/graphics/vulkan/render_target_cache.cpp:833–835`) and 0107's branch is never reached. The
default can still switch to `fsi` by itself, with a warning, on a device missing some formats
(`render_target_cache.cpp:300–332`, `:400–412`): after each run,
`grep -n 'switching to fragment shader interlock\|fragment shader interlock path' "$EXP/log/<cfg>-<run>.log"`
must print nothing; otherwise the run is on `fsi` and **does not count** for M3-D.

### 3.4 The libraries actually loaded — R and P, once each

For R: in R-W2 if it was done there, otherwise in R-M.

While the game runs (any scene), from another terminal:

```bash
grep -E 'librex(runtime|gpu-xenos)' /proc/$(pgrep -n fifawc10)/maps | awk '{print $6}' | sort -u
```

**Expected**: exactly one `librexruntime.so`, from `$SDKA`, in both R and P; `librexgpu-xenos.so`
from the run's own folder (`$PORTA` in R, `$PORTAD` in P). Anything else: stop, report the lines
with the folder parts replaced by `$PORTA`, `$PORTAD`, `$SDKA`, `$SDKAD`.

## Step 4 — In the captures (run W)

### 4.1 First, the value actually in force — per configuration, from the capture itself

| Check, in RenderDoc's SPIR-V disassembly | R | S | P | PS |
|---|---|---|---|---|
| a float24 draw whose guest pixel shader does **not** write `oDepth`: does its fragment shader write `BuiltIn FragDepth`? (`src/graphics/pipeline/shader/spirv_translator.cpp:2972`, `spirv_translator_rb.cpp:1368–1404`) | no | **yes** (the conversion writes it) | no | **yes** |
| the title's `oDepth` draw: before the store to `FragDepth`, an `OpFMul … 0.5` selected by `OpSelect` on the float24 flag? | no | no (conversion code instead) | **yes** | no — **identical to S** |
| the draws have a depth attachment (host render targets, not `fsi`) | yes | yes | yes | yes |

Any cell different from this table: the configuration is **not** what it claims; **stop** that
configuration and report the cell. (Optional cross-check: the console overlay, if this port opens it,
prints a variable's current value when its name is typed alone — `src/ui/overlay/console_overlay.cpp:209–216`.
It shows the value **requested**, not the one in force: on `fsi` the conversion is forced on whatever
it says. Never *set* it there: the render-target cache reads it once at start.)

### 4.2 The depth — produced, stored, read back

Per scene, at **two fixed pixels** chosen in R and reused in every configuration (one in the haze
area, one under the confetti), and the same frame as near as the replay allows:

| Value | Where in RenderDoc | Unit | Expected R | Expected S, P, PS |
|---|---|---|---|---|
| **produced** `d` | RenderDoc's **shader debugger** on the `oDepth` draw at that pixel: the `oDepth` value **before** the final store to `FragDepth` | guest, 0–1 | `d` | `d` |
| **stored** `h` | the depth attachment after that pass | host | `≈ d` (unhalved) | `≈ d/2` (S/PS: float24-quantised) |
| **read back** `r` | the value the distance-fog and four-level-combine passes sample at that pixel (the passes M3-B-R found) | guest | `≈ 2d` (clamped below 2) | `≈ d` |
| ratio `r/d` | | | **≈ 2** | **≈ 1** |

Pixel History's *shader output* depth is the value stored to `FragDepth`, **after** 0107's halving
or the conversion: it reads `≈ d` in R and `≈ d/2` in S, P and PS — the *stored* row, not the
*produced* one.

### 4.3 Haze, blur and confetti — measured separately

* **Haze**: in the distance-fog pass, the fog factor at the haze pixel (or the output's
  luminance there), per configuration.
* **Blur**: in the four-level combine, the weight (or the level) selected at the haze pixel, per
  configuration.
* **Confetti** (`BUG-002`): the **eight** confetti draws M3-C identified; for each, the confetti's
  maximum depth and the depth buffer's range under them just before the draw (M3-C reported, for
  comparison: confetti maximum 0.5; buffer 0.987–0.995 in R, at most 0.4995 in C).

### 4.4 The confetti fragments actually rejected — if possible

For each of the eight draws, in each configuration:

1. RenderDoc's **Depth Test overlay** on the draw: green where the depth test passed, red where it
   failed. With M3-A's automated analysis (owner-validated), save the overlay texture of each event
   and count green and red pixels — in RenderDoc's Python API, a `TextureDisplay` with
   `overlay = DebugOverlay.Depth`, then the output's `GetDebugOverlayTexID()` saved with
   `SaveTexture` (**API names to be checked against the owner's RenderDoc version; not run in the
   cloud**). Rejected fraction = red / (red + green).
2. If the counts cannot be scripted: **Pixel History** on a fixed grid (for instance 5 × 4 points
   over the confetti's area), counting the fragments marked *depth test failed* — an estimate, said
   so.
3. Optionally the performance counter **Samples Passed** per confetti event, which counts passed
   samples only.

**Expected**: R — none rejected (the buffer holds the unhalved depth); S, P, PS — some rejected
where the buffer is nearer than the confetti. Not a target: whatever is found is recorded.

## Step 5 — The cost: 0107 against the global setting (run M, warm)

1. **Presentation requests** over the same segment, from each M run's debug log:
   ```bash
   python3 tools/summarise_present_log.py "$EXP/log/<cfg>-M.log" --segment match=<from>..<to>
   ```
   These are *requests*, not images (the tool's own note); with vsync they may all sit at the cap —
   then this measure cannot separate the configurations, which is itself a result.
2. **GPU time**, from run W's captures: RenderDoc's Performance Counter Viewer, counter *GPU
   Duration*, on the same frame of each scene — the whole frame, the `oDepth` pass, the eight confetti
   draws. Replay timings, comparable between configurations on the same machine only.
3. **Reading**: P − R is 0107's cost (one multiply and one select per `oDepth` fragment, expected
   negligible); S − R is the setting's (a conversion in **every** float24 draw, and no early depth
   test for them, `include/rex/graphics/pipeline/shader/spirv_translator.h:536–551`); PS − S should be zero.

## Step 6 — Afterwards

```bash
for d in <the existing shader cache folder> <the driver's cache folder>; do
  (cd "$d" && find . -type f -printf '%P %s %T@\n' | sort); done > "$EXP/cache-after.txt"
diff "$EXP/cache-before.txt" "$EXP/cache-after.txt" && echo "existing caches untouched"
(cd "$PORTA/userdata" && find . -type f -exec sha256sum {} + | sort -k2) > "$EXP/userdata-after.sha256"
diff "$EXP/userdata-before.sha256" "$EXP/userdata-after.sha256" && echo "A port's user data untouched"
sha256sum -c <(sed "s#  \./#  $PORTA/#" "$EXP/porta.sha256") | grep -v ': OK$' ; echo "A port unchanged if nothing above"
```

(The `sed` expression breaks if `$PORTA` contains `#` or `&`; then run `cd "$PORTA" && sha256sum -c
"$EXP/porta.sha256"` instead.) `find … -printf` lists every file with its size and time, so a file
written or added in an existing cache shows; it cannot show that a cache was **read**, which the
separate cache variables of §3.1 are there to prevent.

`$PORTAD` and `$EXP` are kept until the owner decides; they are private and never sent.

---

## 7. The reception grid — what comes back

**Column R is filled from R-W2 and R-M.** Anything taken from R-W is marked *R-W, historical* and is not compared.
One row per configuration; no capture, no binary, no path, no file of the game. Values the owner
chooses to send; anything not measured is written **not measured**.

| | R | S | P | PS |
|---|---|---|---|---|
| SDK identity (1.1) — `check_sdk_variant` verdict, store path prefix | | | | |
| plugin hash equals the SDK's (1.2 / step 2) | | | | |
| libraries loaded (3.4, R and P): one `librexruntime.so` from `$SDKA`, the plugin from the run's folder | | — | | — |
| no switch to `fsi` in either run's log (3.3) | | | | |
| setting actually in force (4.1) — the three cells | | | | |
| ratio `r/d`, haze pixel / confetti pixel, per scene (4.2) | | | | |
| haze: fog factor (4.3), and the owner's eye: present / reduced / absent, per scene | | | | |
| blur: combine weight (4.3), and the owner's eye, per scene | | | | |
| confetti: max depth vs buffer range (4.3); rejected fraction per draw (4.4, method stated) | | | | |
| requests/s, median and 5th percentile over the segment (5.1) | | | | |
| GPU duration: frame / `oDepth` pass / confetti draws (5.2) | | | | |
| user data folder confirmed in the log (`…/saves`), number of saves found (3.3) | | | | |
| a few minutes of play: any regression seen (M run) | | | | |
| freeze, `BUG-007` storm, anything unexpected | | | | |

And once: the identity found for `candidate-20261208-1715` (1.3); the `$PORTA` provenance (1.2);
the caches and configuration file unchanged (step 6); the launcher's behaviour (1.4); the order and
dates of the runs.

### 7.1 Reading it

| Outcome | Reading |
|---|---|
| **P ≈ S** on ratio, haze, blur and confetti | the `oDepth` halving is the operative mechanism; 0107 does the work without the setting's global conversion. D-2 already decided: A+0107 stays a separate variant |
| P fixes the ratio but **not** haze or blur; S fixes all | the rest comes from what the setting does beyond `oDepth` (float24 quantisation of rasterised depth): 0107 necessary, not sufficient |
| **P changes nothing** | the rewritten depth does not reach 0107's branch: contradicts the current reading — stop, look again |
| **PS ≠ S** (4.1 second row, 4.2, or the eye) | a double conversion in practice, against §7 of the dossier — **stop**, report |
| S or PS slower than P by a margin the owner judges material | a reason, beyond correctness, to prefer 0107 over the setting |

**None of these outcomes closes an anomaly.** `BUG-002` and `BUG-003` stay open until the owner
decides otherwise; *"the symptom is gone"* is never *"the cause is fixed"*.
