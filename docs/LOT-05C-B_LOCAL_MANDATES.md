# LOT-05C-B — The local mandates, prepared and NOT run

**Prepared 2026-12-13** (F-093 to F-095). Every mandate below runs on the **owner's machine**, and
**none of them has been run**: the cloud environment of this lot has no copy of the game, no
generated code, no candidate and no GPU, and the owner's instruction is to prepare these
verifications, not to carry them out from the cloud. **Each one needs the owner's own go-ahead
before it starts**; several also need an authorisation the standing instructions reserve to the
owner (a launch, a regeneration), and each says which.

The order below is the recommended order. M1 needs nothing but a shell; M2 and M3 use the **current
Linux candidate unchanged**; M4 to M6 need a candidate built against the A-candidate SDK; M7 is a
static read.

## Rules common to all of them

| | |
|---|---|
| **never touched** | the milestone `first-playable-match-linux-20261207` and its folder; the current Linux candidate's binaries, generated code and SDK link; the saves; the shader cache; the log level |
| **configuration** | every change is on the **command line of one session**, never in `userdata/fifawc10.toml`. When a step cannot avoid the file, it is copied first and restored **byte for byte** after, and the restoration is checked (`cmp`) |
| **one variable per session** | a session changes one thing against the reference, so a difference can be attributed (arbitrage 6) |
| **judging** | the owner's eye and ear judge; **haze and blur are judged separately**, per scene; *"the message is gone"* is never *"the cause is fixed"* |
| **what comes back** | the answers each mandate asks for, the logs it names — **kept on the owner's machine**, and only the excerpts the owner chooses to send. No game data, no generated code, no binary, no absolute path or machine name enters this repository |
| **stop** | a machine freeze, a `BUG-007` storm, or anything unexpected ends the session; the owner decides what follows |

Throughout, `$CAND` is the current Linux candidate's folder, `$PRIV` the private tree of
`docs/BUILDING_LINUX.md` §3, and `$MILE` the milestone's folder; none of these paths is to be sent.

---

## M1 — Arbitrage 1: which generator wrote the code `BUG-007`'s diagnosis quoted

**Authorisation**: arbitrage 1 (option A). **Read-only**: no build, no launch, nothing written.
**Purpose**: settle the contradiction of `docs/LOT-05C-A_SDK_STUDY.md` §6 before H3 and H6 are
re-weighed. The pinned template defines `REX_ENTER_GLOBAL_LOCK` as a process-wide recursive mutex;
`docs/BUG-007_DIAGNOSIS.md` §3ter quoted a header named `wc2010_pch.h` where it is an `msr` bit, and
loads spelled `u32*`, two marks of a v0.11.0-or-later generator.

```bash
for T in "$PRIV/generated" "$MILE/generated"; do     # adjust to where each tree really is
  echo "== $(basename "$(dirname "$T")")/$(basename "$T")"
  find "$T" -maxdepth 2 -name '*_pch.h' -printf '%P\n'
  for H in $(find "$T" -maxdepth 2 -name '*_pch.h'); do
    grep -n -A4 'define REX_ENTER_GLOBAL_LOCK' "$H"
  done
  printf 'uint32_t*)REX_RAW_ADDR : '; grep -rhoF 'uint32_t*)REX_RAW_ADDR' "$T" --include='*.cpp' | wc -l
  printf 'u32*)REX_RAW_ADDR      : '; grep -rhoF 'u32*)REX_RAW_ADDR'      "$T" --include='*.cpp' | wc -l
done
# Where the quoted header lives, if it exists anywhere in the private folders (relative paths only):
find "$PRIV/.." -name 'wc2010_pch.h' -printf '%P\n' 2>/dev/null
```

**What to send back**: for each tree, the header's name, the five lines of the definition (they are
the SDK template's text, not game code), the two counts, and the relative location of any
`wc2010_pch.h` with what that folder is (which project, which SDK, if known).

| Result | Reading |
|---|---|
| both trees: `fifawc10_pch.h`, a `mutex().lock()` definition, `uint32_t` > 0, `u32` = 0 | **(a)**: §3ter quoted another tree. R-31's *"excludes nothing"* is wrong for our builds; H6 keeps only its consequences 1 and 3; H3 and H6 are re-weighed in the record |
| either tree has the `msr` form, or `u32*` counts | **(b)** for that tree: it was written by a later generator. A finding in itself, recorded before anything else |
| a mixture | recorded as found; nothing is concluded until it is understood |

---

## M2 — Arbitrage 6: the two graphics settings, before any SDK correction

**Authorisation**: arbitrage 6 (the comparative trials); **each launch** still needs the owner's
word, as in LOT-05B. **On the current Linux candidate, unchanged** (the eleven-patch SDK): no
rebuild. **Before** M5 (the A-candidate with `87bf97d2`'s back-port), so that the setting is known
before the correction on the same scenes.

**Preliminary, read-only**: does the GPU expose fragment-shader interlock? At the pin the `fsi`
path is **silently replaced** by the host render-target path when it is not supported
(`src/graphics/vulkan/render_target_cache.cpp:209` and `:236`), and the gamma setting is then the
only one of the two that changes anything.

```bash
vulkaninfo 2>/dev/null | grep -Ei 'fragmentShader(Sample|Pixel)Interlock|sampleRateShading|fragmentStoresAndAtomics'
```

**The sessions**, each a separate start, each with the same match settings and the same scenes —
the coaches, the corners, the named spectators, a replay, the pre-match presentation — and each
ended by closing the window normally:

| Session | Command line added to the usual start | What it isolates |
|---|---|---|
| R | nothing | the reference, the same day, the same scenes |
| G | `--no-gamma_render_target_as_unorm16` | gamma render targets as 8-bit sRGB: the conversion `87bf97d2` corrects is no longer used. **If the haze goes, the haze is in that path**; if the blur stays, the blur is not |
| F | `--render_target_path_vulkan=fsi` | only if the preliminary shows interlock. The whole render-target emulation changes — EDRAM in a storage buffer — so a change here says *the host render-target path*, not which part of it |

`gamma_render_target_as_unorm16` is declared hot-reloadable, but the formats are chosen when the
renderer starts: it is set at start-up here, never changed during a session. `render_target_path_vulkan`
is init-only by declaration.

**What to record**, per session and per scene: haze yes/no, blur yes/no (**separately**), the
owner's screenshots if they wish, the start of the log up to the first frame, and the shader-cache
folder's size before and after (a new path compiles new shaders; a first session is slower for
that reason alone).

**Not concluded from M2**: a disappearance is a result for **that** setting on **that** scene; it
does not show that `87bf97d2` is the cause, which M5 tests.

---

## M3 — Arbitrage 7: captures for `BUG-002` and `BUG-003`

**Authorisation**: arbitrage 7 (captures for those two anomalies only); each launch needs the
owner's word; installing a capture tool is the owner's choice. **On the current candidate,
unchanged.**

| | |
|---|---|
| tool | RenderDoc (Vulkan layer) is the proposal; the SDK's own trace dump is not built at the pin. Whether RenderDoc attaches to this executable is **unknown** and is the first thing to try |
| frames | one **hazy** frame, one **blurred** frame, one **confetti** frame (in front of everything), one **correct** frame of a similar scene for comparison |
| what to look at, if the owner wishes | the format of the targets involved (`R16G16B16A16_UNORM` for a gamma target, or sRGB), the passes after the 3D scene (a full-screen blur or a depth-of-field pass), and for the confetti the depth state of the particle draw |
| what stays private | **a capture contains the game's textures, geometry and shaders**: it is **game data**. It stays on the owner's machine; only a description, or a screenshot the owner chooses, may leave it |

---

## M4 — The diagnostic variant of the A-candidate

**Authorisation given by the owner on 2026-12-13 (F-096), for the A-candidate only, on the condition
of step 4 below**; each launch of the game still needs the owner's word. Building the port against
another SDK **runs the code generator again** — the build's own rule re-runs it and writes its bookkeeping
(`docs/DECISIONS.md` F-046/F-047, `codegen.build.stamp`, `codegen.d`). That is a **generation of
guest code**, which the standing instructions reserve to the owner's explicit authorisation. The
A-candidate's patches change nothing the generator reads or writes (`tools/check_candidate_a.py
patches`), so the generated code is expected to be **identical**; that expectation is checked, not
assumed.

**Steps, once authorised**:

1. A **new** private tree beside the current one, never the current candidate's: the same layout as
   `docs/BUILDING_LINUX.md` §3, with `generated/` **copied** from the current candidate's tree.
2. The SDK, built locally from this branch and identified before use:
   ```bash
   SDKA=$(nix build .#rexglue-sdk-candidate-a-diag --no-link --print-out-paths | tail -1)
   python3 tools/check_sdk_variant.py --sdk "$SDKA" --expect candidate-a-diag
   ```
3. Configure and build as `docs/BUILDING_LINUX.md` §5 with `-Drexglue_DIR=$SDKA/lib/cmake/rexglue`.
4. **The check that the generated code did not change**:
   ```bash
   python3 tools/compare_generated_trees.py "$PRIV/generated" "$NEW/generated"
   ```
   The expected verdict is identical code (only the two bookkeeping files set aside). **Any other
   verdict stops the mandate**: the candidate would then not be the current one with a different
   runtime, and nothing measured on it would be comparable.
5. `ldd -r` on both binaries, as §5 there: no undefined symbol.

**Sessions** (each launch on the owner's word): the existing `BUG-007` surveillance (`diag007.sh`)
on every session. What the diagnostics add, and where to read it:

| Diagnostic | Where | What it says |
|---|---|---|
| unclaimed fault (0101) | **stderr at the moment of the fault**, then the log, lines beginning `[unclaimed-fault]` | the **first** unclaimed fault: host PC, module and file offset, faulting address, guest thread and its name, guest `lr`, `ctr`, `r0`–`r31`, 16 words of host stack; then a running count. **Nothing is printed if no fault goes unclaimed.** The storm still loops as before |
| heap release (0102) | the log, `[heap-release]` after each `BaseHeap::Release failed …` line | the region the address falls in, its state, the guest thread and `lr`, and the host call chain by module + offset |
| audio silence (0103) | the log, `[audio-underrun]` warnings at most every 5 s, and `[audio-underrun] session totals` at shutdown | how many chunks of silence were spliced into playback after the first real buffer |

**Three sessions at least** for `BUG-001` (it varies); **absence of a `BUG-007` storm proves
nothing** (2 occurrences in 20 starts). If a storm comes, the `[unclaimed-fault]` block is the
evidence the whole lot was built for: keep the log whole, send the block's lines.

**Symbolising the PC offline** (no game data leaves the machine): the block gives the module's file
name and the file offset of the PC. In the generated code's own binary,
`llvm-symbolizer --obj=<that module> 0x<offset>` (or `addr2line -f -e`) names the host function, and
the generated function's name carries its guest address (`sub_XXXXXXXX`). The guest `lr` is a guest
address directly. Send the two names, not the code.

---

## M5 — The full A-candidate: diagnostics and the three back-ports

As M4, with `rexglue-sdk-candidate-a` and `--expect candidate-a`, in a **third** tree. The same
authorisation question. Then the same scenes as M2's session R, judged the same way, **and compared
with M2's sessions**:

| Back-port | What a session can show | What it cannot |
|---|---|---|
| 0104 (`87bf97d2`) | whether the haze changes on the same scenes, with the setting at its default. Compared with M2's session G | that the haze is *only* this |
| 0105 (`4c26323f`) | whether the `BaseHeap::Release failed` lines change in number, and what 0102 says about the ones that remain | the line's absence over one session is not a resolution of `BUG-008` |
| 0106 (`48846eeb`) | see M6 | — |

---

## M6 — Arbitrage 10: the shared-memory names, with its own validation

**Before the first session of M5**, read-only: `ls -l /dev/shm | grep xenia_memory`. **Names of the
old form `xenia_memory_<ticks>` are not touched by 0106**: any left by earlier crashes are still
removed **by hand**, as under arbitrage 15 (b), and that rule stays in force for every build
without 0106 — the milestone and the current candidate included.

| Step | Expected |
|---|---|
| while an M5 session runs | exactly one `xenia_memory_<pid>_<16 hex>` whose `<pid>` is the game's process |
| after a normal close | none of the new form for that process |
| after a forced end of an M5 session (only if one happens on its own — **never provoked** without the owner's authorisation) | the name stays; **at the next M5 start it is removed**, and only it |
| any time | an old-form name, or a name with another prefix, is never removed. **A new-form name left by any other program built on this SDK whose process is dead is removed too**: the prefix is the SDK's, not the game's |

**Limit**: the process id is read in the process's own PID namespace; two instances in different
namespaces could see each other's names as dead. Not a case this project has; recorded.

---

## M7 — A static reading of `sub_82050908` in our own generated code

**Read-only** in the current candidate's generated tree; no build, no launch. The other port of
**our edition** (`camillerobin/wc10-recomp-android`, same `default.xex`) hooks this function to wait
up to two seconds for two fields (`+76`, `+80`) of its argument, because *"the worker sometimes wins
the race and reads guest address 4"*.

What to read, and send back as answers (not as code): whether `sub_82050908` exists in our tree;
which guest address a load from `r3 + 76` / `r3 + 80` dereferences next; whether anything in it, or
in its first callee, reads guest `0x4` when one of the two fields is still zero; and which thread
creates the worker that calls it, if that can be read.

**Not to be done**: copying the two-second wait. It hides a race by sleeping, its timeout is
arbitrary, and if this is not our fault site it changes timing for nothing. **Only a PC from M4 or
M5 lands the question**: if it falls in or under `sub_82050908`, a correction is designed for our
build and put to the owner; otherwise this lead is closed by reading.
