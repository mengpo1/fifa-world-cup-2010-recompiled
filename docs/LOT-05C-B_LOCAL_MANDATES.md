# LOT-05C-B — The local mandates, prepared in the cloud, run by the owner only

**Prepared 2026-12-13** (F-093 to F-095). **State on 2026-12-23, as the owner reports it, not
verified in the cloud**: M1, M7, M2 (sessions R and G), M3-A and M3-B-R have been run (F-098); **M5 is built**
and its object comparison says `IDENTICAL` (F-107); its scenes are not reported; M4 and M6 have not been run. *M4 and M5 here are LOT-05C's
mandates, not LOT-06's milestones of the same names.*

Every mandate below runs on the **owner's machine**, and none was run from the cloud: the cloud environment of this lot has no copy of the game, no
generated code, no candidate and no GPU, and the owner's instruction is to prepare these
verifications, not to carry them out from the cloud. **Each one needs the owner's own go-ahead
before it starts**; several also need an authorisation the standing instructions reserve to the
owner (a launch, a regeneration), and each says which.

**Owner decision of 2026-12-13 (F-097)**: **M1, M7, M2 and M3 are authorised, in that order**, to be
run **by the owner on their machine**, under the protections below; each launch of the game in M2
and M3 still rests on the owner's word at the time. M4 to M6 keep the conditions written in each.
The validation of back-port 0104 on **D3D12** is **deferred** to the Windows validation after
LOT-06 (M5). Nothing here is run from the cloud.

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

> **Confirmed again by the owner on 2026-12-24 (F-109)**: this **build** is authorised under F-096 and F-104, on the
> **diagnostic A-candidate only**, in an isolated folder, under the conditions below. It is a limited exception to the
> ban of 2026-12-23 on regeneration. *"Aucun lancement automatique."* It comes after M3-D.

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
   If this SDK build is refused by its own test check, `docs/DECISIONS.md` F-105 says what counts as
   F-042 and allows then **one** re-run, by hand, with `--cores 1`; any other refusal stops here.
3. Configure and build as `docs/BUILDING_LINUX.md` §5 with `-Drexglue_DIR=$SDKA/lib/cmake/rexglue`.
4. **The check that the generated code did not change**:
   ```bash
   python3 tools/compare_generated_trees.py "$PRIV/fifawc10-ours/generated" "$NEW/fifawc10-ours/generated"
   ```
   The expected verdict is `IDENTICAL`: every file the same, the **three** bookkeeping files the
   tool sets aside by name excepted — `codegen.stamp` (rewritten by every run of the generator),
   `codegen.build.stamp` (a digest of the run the build made) and `codegen.d` (that run's
   dependency list, which holds the tree's absolute path). Those three are reported apart and may
   differ. **Any other verdict stops the mandate**: the candidate would then not be the
   current one with a different runtime, and nothing measured on it would be comparable.
5. **Identical sources are not yet identical compiled code** (reserve R-45). Step 4 proves the
   generated *text* the same; the objects compiled from it also depend on the compiler, its flags
   and definitions, and every header the sources include — the SDK's installed headers among them,
   through the precompiled header. Before any conclusion of comparability:
   - **the SDK's installed interface**: the A-candidate's patches touch only `src/` (outside
     `src/codegen/`) and `tests/` (`tools/check_candidate_a.py patches`, in CI). The cloud also
     compared the built SDKs themselves: see `docs/LOT-05C-B_IMPLEMENTATION.md` §13 for which
     files of `include/`, `lib/cmake/` and `share/` are identical between the eleven-patch SDK
     and each A variant, and why the rest differ. Repeat it locally on the SDKs actually used:
     ```bash
     SDK11=$(nix build .#rexglue-sdk --no-link --print-out-paths | tail -1)
     diff -r "$SDK11/include" "$SDKA/include" && echo "installed headers identical"
     ```
   - **the compilation conditions**: the same compiler (`clang --version` in the shell the
     build runs in, recorded for both trees), and the same command lines for the generated
     sources: compare the two `compile_commands.json` with each tree's own folder replaced by a
     placeholder — only the SDK's store path may differ;
   - **the compiled code itself** (rewritten on 2026-12-22, F-107: the former command looked at the
     executable's own folder only, which holds none of the generated code): **every object of the
     build**, pair by pair. The port is three CMake targets — `fifawc10.dir`, the executable's
     sources and two of the SDK's (9 objects); `fifawc10_recomp.dir` and `fifawc10_fifadllzf.dir`,
     the generated code and `pc/fixes/` (350 objects between them) — so no `--under`. The two builds
     sit in different folders and use different SDK store paths, which are in the objects' strings
     (`__FILE__`) and, for the SDK's two sources, in the objects' **names**; both pairs of folders
     are declared, and read from each build's own cache rather than typed. `$SDK11` and `$SDKA` are
     set above; from the root of a checkout that holds F-107's tool:
     ```bash
     L="$PRIV/fifawc10-ours/build"    # the current candidate's build folder
     R="$NEW/fifawc10-ours/build"     # the new build's
     tree() { dirname "$(sed -n 's|^CMAKE_HOME_DIRECTORY:INTERNAL=||p' "$1/CMakeCache.txt")"; }
     sdk()  { sed -n 's|^rexglue_DIR:[A-Z]*=\(.*\)/lib/cmake/rexglue/*$|\1|p' "$1/CMakeCache.txt"; }
     if [ "$(sdk "$L")" = "$SDK11" ] && [ "$(sdk "$R")" = "$SDKA" ]; then
       python3 tools/compare_object_code.py "$L" "$R" --complete \
         --path "$(tree "$L")=$(tree "$R")" --path "$SDK11=$SDKA"; echo "exit status $?"
     else echo "STOP: one of the two builds was not configured with the SDK expected of it"; fi
     ```
     and, in the same shell, the **conditions** of the two points above, which also only read (`bash`;
     `ninja -t compdb -x` prints the commands a build would run and runs none):
     ```bash
     # A function whose pipeline fails gives nothing, and nothing is NOT READ.
     cxx()  ( set -o pipefail; cat "$1"/CMakeFiles/*/CMakeCXXCompiler.cmake | grep -E '^set\(CMAKE_CXX_COMPILER(_VERSION)? ' )
     lit()  { printf '%s' "$1" | sed 's/[][\.*^$|]/\\&/g'; }      # a path, as literal text for sed
     # Without the "file" lines: every compile command names its source, and that of CMake's own re-run is
     # only the first of a sorted list of absolute paths, which depends on where the tree is.
     cmds() ( set -o pipefail
              ninja -C "$1" -t compdb -x | grep -v '^ *"file": ' |
                sed -e "s|$(lit "$(cd "$(tree "$1")" && pwd -P)")|<tree>|g" \
                    -e "s|$(lit "$(tree "$1")")|<tree>|g" -e "s|$(lit "$(sdk "$1")")|<sdk>|g" )
     sums() ( set -o pipefail; cd "$1" && find . -type f -name "$2" -exec sha256sum {} + | sort -k2 )
     got()  { local out; out=$("$@") && printf '%s\n' "$out"; }
     same() { if [ -z "$2" ] || [ -z "$3" ]; then echo "$1: NOT READ"
              elif [ "$2" = "$3" ]; then echo "$1: same"; else echo "$1: DIFFERENT"; fi; }
     same "installed headers"     "$(got sums "$SDK11/include" '*')" "$(got sums "$SDKA/include" '*')"
     same "SDK static libraries"  "$(got sums "$SDK11/lib" '*.a')"   "$(got sums "$SDKA/lib" '*.a')"
     same "compiler and version"  "$(got cxx "$L")"  "$(got cxx "$R")"
     same "compile commands"      "$(got cmds "$L")" "$(got cmds "$R")"
     ```
     Four times *same* is expected. A *DIFFERENT* or a *NOT READ* there **stops the mandate as well**:
     it is reported with the verdict, and the owner decides what follows. These lines describe the
     build folder as it is **configured now**; that its objects were made so is what the finished
     build says, and what the comparison of the objects itself checks.
     Links inside the SDK's folders are not followed by these sums.
     **Expected of the objects**: exit status 0, *"complete by its own
     build.ninja on both sides"*, `9 pair(s) in CMakeFiles/fifawc10.dir`, the two other folders
     with 350 pairs between them, **two** lines *"paired through a declared folder"* (the SDK's
     `rex_app.cpp.o` and `windowed_app_main_sdl.cpp.o`), and `IDENTICAL: 359 object(s)`. The counts
     are those of our edition's 348 generated `.cpp`; **other counts are to be reported with the
     verdict**, not accepted.

     | Verdict | What follows |
     |---|---|
     | `IDENTICAL` (0), without the word `WITHIN` | code, data, relocations and symbols are the same in the whole build, debug information aside and the two declared folders read as equal: a session on this candidate can be compared with one on the current candidate |
     | `DIFFERENT` (1) | **stops the mandate** as step 4 does. The sections it names are the answer to send; string sections are named by string number and length, never by their text. *"In its strings only"*, or objects on one side only, can mean a folder not declared: the owner is told, and nothing is waived |
     | `CANNOT TELL` (2) | **stops the mandate** too: a build that is not complete, objects its `build.ninja` does not declare, one file on both sides, or a `--path` that nothing in the builds justifies. Its message says which |

     An object's name can hold a private folder when that folder is not declared: read the output
     before sending it. Renaming, copying or removing an object to make a pair, or a comparison
     `--under` one folder, is a diagnosis and never this step's verdict.
   Only the runtime library — the SDK's own objects — is expected to differ, and that is the
   variable the mandate measures.
6. `ldd -r` on both binaries, as §5 there: no undefined symbol.

**Sessions** (each launch on the owner's word): the existing `BUG-007` surveillance (`diag007.sh`)
on every session. **The depth setting is imposed, off, in every session of M4 and M5** — the local
launcher now turns it on by default (F-101, D-3), and M2's session R, the reference, ran without it:
`DEPTH_CONVERT=0` in the environment **and** `--no-depth_float24_convert_in_pixel_shader` on the
command line, as M3-D §3.3 does.

**Before the first session, check that the surveillance keeps stderr** (reserve R-42).
`diag007.sh` lives on the owner's machine, not in this repository, so the cloud could not read how
it starts the game; the check is the owner's:

1. read the line of `diag007.sh` that starts the game, and confirm that **its stderr goes to a file
   of the run folder that the script keeps** (for example `2> "$RUN/stderr.txt"`, or `2>&1` into
   the kept log) — not to `/dev/null`, not to a terminal only, not into a pipe whose reader may
   stop first;
2. confirm that nothing the watch does at a threshold (the interruption, the kill, the perf
   capture, the cleaning of the run folder) removes or truncates that file;
3. with `validate_diag007.sh`'s dummies, add one that writes a line beginning `[unclaimed-fault]`
   **to stderr only** and then loops like the storm, and check that the line is in the kept file
   after the watch has stopped the dummy.

**Done, REPORTED by the owner on 2026-12-23, not verified in the cloud** (F-108): with such a dummy, the
line was detected, the dummy stopped and the line kept; stderr was again kept apart during M3-D's R-W. To be
checked again only if the surveillance changes.

Why stderr matters: patch 0101 writes the first report to stderr **from the signal handler, at the
moment of the fault**, with a single `write`; the copy in the log is written later, from the GPU
vsync thread, and is lost if the process dies before that. If step 1 shows stderr is not kept, the
session does not start until the line is changed **on the owner's word** (a change to the
surveillance, not to its thresholds).

What the diagnostics add, and where to read it:

| Diagnostic | Where | What it says |
|---|---|---|
| unclaimed fault (0101) | **stderr at the moment of the fault**, then the log, lines beginning `[unclaimed-fault]` | the **first** unclaimed fault: host PC, module and file offset, faulting address, guest thread and its name, guest `lr`, `ctr`, `r0`–`r31`, 16 words of host stack; then a running count. **Nothing is printed if no fault goes unclaimed.** The storm still loops as before |
| heap release (0102) | the log, `[heap-release]` after each `BaseHeap::Release failed …` line | the region the address falls in, its state, the guest thread and `lr`, and the host call chain by module + offset |
| audio silence (0103) | the log, `[audio-underrun]` warnings at most every 5 s, and `[audio-underrun] session totals` at shutdown | how many chunks of silence were spliced into playback after the first real buffer |

> **Note of 2026-12-24 (R-170, F-110)**: closing the window leaves through `_Exit`, so the `session totals` line is **not
> written** then, and its absence means nothing. Read the running totals at the end of the last `[audio-underrun] last …` line.
> **Proposed to the owner**: the same three sessions carry the listening sheets of `docs/LOT-05C_PROTOCOL_TRIAL-5_SOUND.md`,
> with no argument added.

**Three sessions at least** for `BUG-001` (it varies); **absence of a `BUG-007` storm proves
nothing** (2 occurrences in 20 starts). If a storm comes, the `[unclaimed-fault]` block is the
evidence the whole lot was built for: keep the log whole, send the block's lines.

**Symbolising the PC offline** (no game data leaves the machine): the block gives the module's file
name and the **file offset** of the PC (`pc - mapping start + the mapping's file offset`, which is
what a signal handler can compute safely). **A file offset is not the address a symboliser takes**
(reserve R-42): llvm-symbolizer and addr2line want the address the linker gave, which differs from
the file offset by the `p_vaddr - p_offset` of the segment holding it. Convert first, with the very
binary the session ran (not a rebuild):

```bash
python3 tools/fault_offset_to_address.py --elf "$NEW/<the module the report names>" --report "$RUN/<the kept stderr file>"
# prints, for the PC and for every `module+` stack word:
#   0x<offset> -> 0x<address>  (PT_LOAD n, R E)  llvm-symbolizer --obj=<module> 0x<address>
```

then run the command it prints (or `addr2line -f -C -e <module> 0x<address>`). This names the host
function, and the generated function's name carries its guest address (`sub_XXXXXXXX`). The guest
`lr` is a guest address directly. Send the two names, not the code. The conversion is checked in
CI by `tools/test_fault_offset_to_address.py`: a program computes its own function's file offset
exactly as 0101 does, and addr2line must name that function through the conversion (llvm-symbolizer
too, where it is installed — it was in the cloud environment of this lot) — on a fixed-address
build, where the raw offset names nothing.

---

## M5 — The full A-candidate: diagnostics and the three back-ports

**F-104 (2026-12-21)**: the owner confirmed that F-096 still applies to the M4/M5 builds despite
F-102's general ban on new regeneration, strictly for the A-candidate and under F-096's initial
conditions. A conforming port already built against A is reused (for M3-D, only an M5 build
conforms: an M4 build links the diagnostic variant); M3-D's step 1.2b
(`docs/LOT-05C-D_M3-D_LOCAL_MANDATE.md`) carries the build when none exists: new isolated tree, the
current candidate untouched, `compare_generated_trees.py` and `compare_object_code.py` both
`IDENTICAL`, any unexpected difference stopping the procedure for a diagnosis.

**F-107 (2026-12-22)**: the build exists, and the owner **refuses to waive** the object comparison.
It is run again on the two **existing** build folders with M4 step 5's command as corrected: no
rebuild, no regeneration, no SDK rebuilt or replaced (the tool only reads). In that command `$SDKA`
is the full A-candidate, and `$NEW` M5's own tree. **The whole of it, for M5** — `bash`, from the
root of a checkout of F-107's branch, the first two lines to be filled in:
```bash
PRIV=<the folder that holds the current candidate's fifawc10-ours>
NEW=<the folder that holds the M5 build's fifawc10-ours>
SDK11=/nix/store/wdj0wmbh3l62fyc9zcnpin99b95q31p0-rexglue-sdk-0.10.1-eleven
SDKA=/nix/store/8bsjj9irdrh4zlndr9497f5c55x7yaai-rexglue-sdk-0.10.1-candidate-a
L="$PRIV/fifawc10-ours/build"    # the current candidate's build folder
R="$NEW/fifawc10-ours/build"     # the new build's
tree() { dirname "$(sed -n 's|^CMAKE_HOME_DIRECTORY:INTERNAL=||p' "$1/CMakeCache.txt")"; }
sdk()  { sed -n 's|^rexglue_DIR:[A-Z]*=\(.*\)/lib/cmake/rexglue/*$|\1|p' "$1/CMakeCache.txt"; }
if [ "$(sdk "$L")" = "$SDK11" ] && [ "$(sdk "$R")" = "$SDKA" ]; then
  python3 tools/compare_object_code.py "$L" "$R" --complete \
    --path "$(tree "$L")=$(tree "$R")" --path "$SDK11=$SDKA"; echo "exit status $?"
else echo "STOP: one of the two builds was not configured with the SDK expected of it"; fi
# A function whose pipeline fails gives nothing, and nothing is NOT READ.
cxx()  ( set -o pipefail; cat "$1"/CMakeFiles/*/CMakeCXXCompiler.cmake | grep -E '^set\(CMAKE_CXX_COMPILER(_VERSION)? ' )
lit()  { printf '%s' "$1" | sed 's/[][\.*^$|]/\\&/g'; }      # a path, as literal text for sed
# Without the "file" lines: every compile command names its source, and that of CMake's own re-run is
# only the first of a sorted list of absolute paths, which depends on where the tree is.
cmds() ( set -o pipefail
         ninja -C "$1" -t compdb -x | grep -v '^ *"file": ' |
           sed -e "s|$(lit "$(cd "$(tree "$1")" && pwd -P)")|<tree>|g" \
               -e "s|$(lit "$(tree "$1")")|<tree>|g" -e "s|$(lit "$(sdk "$1")")|<sdk>|g" )
sums() ( set -o pipefail; cd "$1" && find . -type f -name "$2" -exec sha256sum {} + | sort -k2 )
got()  { local out; out=$("$@") && printf '%s\n' "$out"; }
same() { if [ -z "$2" ] || [ -z "$3" ]; then echo "$1: NOT READ"
         elif [ "$2" = "$3" ]; then echo "$1: same"; else echo "$1: DIFFERENT"; fi; }
same "installed headers"     "$(got sums "$SDK11/include" '*')" "$(got sums "$SDKA/include" '*')"
same "SDK static libraries"  "$(got sums "$SDK11/lib" '*.a')"   "$(got sums "$SDKA/lib" '*.a')"
same "compiler and version"  "$(got cxx "$L")"  "$(got cxx "$R")"
same "compile commands"      "$(got cmds "$L")" "$(got cmds "$R")"
```
If either tree has another layout, `L` and `R` are its two build folders, the ones that hold
`build.ninja` (the SDKs are the paths of `nix/candidate-sdk.json`). **M3-D requires `IDENTICAL`, on 359
objects, and the four lines after it saying *same*.**

**Result, REPORTED by the owner on 2026-12-23, not verified in the cloud**: at `23b5ba9`, `IDENTICAL` on
359 objects, status 0, and the four checks the same, none *NOT READ*. The block above, whose last lines
were corrected after that (R-134, R-135), was then **run again complete, as `513d04a` prints it, with the
same verdict** (REPORTED the same day): R-134 and R-135 are confirmed, and the owner lifts M5's local
reserve (F-107). The comparator is the same in both.

As M4, with `rexglue-sdk-candidate-a` and `--expect candidate-a`, in a **third** tree, under the
authorisation F-096 gave and F-104 confirmed. Then the same scenes as M2's session R, judged the same way, **and compared
with M2's sessions**:

| Back-port | What a session can show | What it cannot |
|---|---|---|
| 0104 (`87bf97d2`) | whether the haze (`BUG-003a`) and, **judged apart**, the blur and depth of field (`BUG-003b`, F-102) change on the same scenes, with the gamma setting at its default. Compared with M2's session **R**; session G is no yardstick, the effect of its setting having stayed undetermined (F-098). **Vulkan only**: its D3D12 half is validated with the Windows validation after LOT-06 (owner decision of 2026-12-13, F-097) | that the haze is *only* this; anything about D3D12 |
| 0105 (`4c26323f`) | whether the `BaseHeap::Release failed` lines change in number, and what 0102 says about the ones that remain | the line's absence over one session is not a resolution of `BUG-008` |
| 0106 (`48846eeb`) | see M6 | — |

---

## M6 — Arbitrage 10: the shared-memory names, with its own validation

**Before the first session of the M5 build — M3-D's first, if M3-D comes first** — read-only: `ls -l /dev/shm | grep xenia_memory`. **Names of the
old form `xenia_memory_<ticks>` are not touched by 0106**: any left by earlier crashes are still
removed **by hand**, as under arbitrage 15 (b), and that rule stays in force for every build
without 0106 — the milestone and the current candidate included.

| Step | Expected |
|---|---|
| while an M5 session runs | exactly one `xenia_memory_<pid>_<16 hex>` whose `<pid>` is the game's process |
| after a normal close | none of the new form for that process |
| after a forced end of an M5 session (only if one happens on its own — **never provoked** without the owner's authorisation) | the name stays; **at the next M5 start it is removed**, and only it |
| any time | an old-form name, or a name with another prefix, is never removed. **A new-form name left by any other program built on this SDK whose process is dead is removed too**: the prefix is the SDK's, not the game's |

**What 0106 removes, exactly** (reserve R-43): only a name of the exact form
`xenia_memory_<pid>_<16 lowercase hex digits>` — `<pid>` decimal, without sign or leading zero, at
most ten digits, greater than zero, and nothing after the sixteen digits — and only when
`kill(<pid>, 0)` answers `ESRCH` (no such process). A live process, or any other answer
(`EPERM` for another user's process included), keeps the name. A removal the system refuses is
skipped and the others go on. The SDK suite tests the name forms, the reading of `kill`'s answer
(0, `ESRCH`, `EPERM`, `EINVAL`), and the selection and the refusals with an injected probe and
remover; the real `kill` and `shm_unlink` are exercised only on this process's own name.

**Limits**: the process id is read in the **PID namespace** of the process doing the removal: a
name made by a process in another namespace (a container, a sandbox) names an id that means
something else here, so it may be taken for dead and removed while in use, or kept for a live
stranger. And a **reused PID** keeps a dead process's name until that new process ends too. Neither
case is one this project has (one instance, one namespace); both are recorded, and documented in
the patch's header.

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
