# Reproducibility: three notions, what each has measured, and the complete rebuild

Written 2026-12-07 for LOT-05B (`docs/DECISIONS.md` F-036). The milestone
`first-playable-match-linux-20261207` is the project's functional reference (F-031), and the
question this document prepares is whether **the same executable can be produced again from nothing
but its recorded inputs**.

That question has not been answered. Two neighbouring ones have, and an earlier text of mine
(F-028) set all three in one table as if they were one. They are kept apart here, and each is
called by its own name everywhere in this repository.

## 0. Where things stand

| | Notion | Measured? | By what |
|---|---|---|---|
| 1 | **Reproducibility of the SDK** — one derivation, built twice, the same bytes | **yes, on one machine** | `nix build --rebuild` (F-014) |
| | … across machines, the eleven-patch SDK | **yes, on four machines**: three on 2026-12-07, and the owner's on 2026-12-08, built there from source (F-048). The same content hash | the CI step that prints it (§2), and one command on the owner's side |
| | … across machines, the ten-patch SDK — the milestone's | **yes, on four machines** — three on 2026-12-07, and **the owner's, the one the milestone was built on, on 2026-12-08** (F-045): the same content hash | §2 — the `sdk-ten` job, and one command on the owner's side |
| 2 | **Stability of an incremental generation** — a second generator run in the same tree writes nothing | **yes, once** | `0 written, 702 unchanged, 0 deleted` (F-028) |
| 3 | **Complete reproducibility of the executable** — a new tree from the recorded inputs gives the same generated code and the same three binaries | **yes, measured on 2026-12-08, and the answer is no: `DIVERGENCE`** (F-046). The same functions, each with the same code; distributed differently among the files of the second module; one binary of three identical | `tools/rebuild_milestone.py` on the owner's machine (§4.7), and a read-only comparison of the two trees |

**1 and 2 do not add up to 3**, and no sentence in this repository may say they do.

## 1. Why the three are different questions

| What could differ between two builds | Would 1 see it? | Would 2 see it? | Would 3 see it? |
|---|---|---|---|
| the SDK's own compilation is not deterministic | **yes** | no | yes |
| the generator's output depends on what an earlier run left in the tree | no | **no** — the second run is *compared with* what the first left | **yes** |
| the generator's output depends on the absolute path of the tree, or on the order a filesystem lists files | no | no — same tree, same path | **yes** |
| the game's compilation embeds a path, a timestamp or a build id | no | no — nothing was compiled twice | **yes** |
| an input was used that the record does not name (an uncommitted change, a file outside the fingerprint) | no | no | **yes** |

Notion 2 is a statement about the generator being idempotent **in place**. It is useful — an
unstable generator would rebuild 91 637 functions on every configure — and it says nothing about a
second tree, because no second tree existed.

## 2. Notion 1 — the SDK

**Measured on one machine** (F-014): with the normalised verdict list installed instead of ctest's
timing-bearing logs, `nix build .#rexglue-sdk --rebuild` returned 0 on the owner's machine on
2026-12-06, for the derivation that is now called `rexglue-sdk-ten`. F-014 said then, and it still
holds, that this is **not** a claim across machines or across nixpkgs revisions.

**A second machine, 2026-12-07.** The three SDKs were built from nothing in a cloud container that
had never held any of them. Their store paths are input-addressed, so equal paths are expected and
prove only that the derivations are the same; the content hash is the measurement:

| Attribute | Store path | Content hash (`narHash`) | Size |
|---|---|---|---|
| `rexglue-sdk-nine` | `/nix/store/9ylvyfp6zyz7a7ybv28yjpymvc1nwrly-rexglue-sdk-0.10.1-nine` | `sha256-KXsGJ9Q9VA2/8vIuWtvCKjE2ITiZqWJ2Zb2SVAuh77s=` | 104 968 400 |
| `rexglue-sdk-ten` | `/nix/store/l8k5skhgg30vvdnm26pyl28z7msr19jd-rexglue-sdk-0.10.1` | `sha256-8fjZIJ/DHw5QI5ymYBc+V4gk67pf3qInt/79dRcMA2Q=` | 104 968 016 |
| `rexglue-sdk` (eleven) | `/nix/store/wdj0wmbh3l62fyc9zcnpin99b95q31p0-rexglue-sdk-0.10.1-eleven` | `sha256-4QwKQL9Wbd8nCtI/QLZwBjy90TQ4nF5MmorHh3iUtHA=` | 104 979 528 |

These are properties of public inputs — the pin, the patches, this repository — and hold nothing of
the game.

**The comparison is the owner's to make**, because the other half of it is on their machine:

```bash
nix path-info --json /nix/store/l8k5skhgg30vvdnm26pyl28z7msr19jd-rexglue-sdk-0.10.1
```

| `narHash` on the owner's machine | What it means |
|---|---|
| equal to the one above | the ten-patch SDK is bit-identical on two machines: the cross-machine measurement the eleven-patch SDK already has (below), made for the SDK the milestone names, which can then be rebuilt elsewhere |
| different | the SDK is reproducible on each machine and **not** between them. The milestone is unaffected — it names its own store path — but a collected path could then not be recovered by rebuilding elsewhere, which is the reason for arbitrage 8 of the roadmap |
| the path is not there any more | it was garbage-collected. `nix build .#rexglue-sdk-ten` rebuilds it; whether to the same bytes is exactly what F-014 measured on that machine |

**The eleven-patch SDK, built twice on that second machine.** `nix build .#rexglue-sdk --rebuild`
returned 0 there on 2026-12-07, with no determinism complaint: the derivation that carries 0011 and
its five tests is bit-reproducible on that machine, as the ten-patch one was on the owner's. Its
store path is the one of the commit that introduced this document; unlike the two references it is
expected to move whenever a patch or a check is added, and nothing records it as fixed.

**The eleven-patch SDK, across machines — measured 2026-12-07.** Every CI run builds this SDK from
nothing on a GitHub-hosted runner, a machine that is none of the above. A step of the workflow,
*The content hash of the SDK built here, beside the one recorded*, prints the content hash of what
the runner built beside the one in the table. Its first two runs, on two distinct runners:

| Machine | System image, Nix | Content hash of `rexglue-sdk` (eleven) |
|---|---|---|
| the cloud container of the table above | Ubuntu 24.04, Nix 2.34.6 | `sha256-4QwKQL9Wbd8nCtI/QLZwBjy90TQ4nF5MmorHh3iUtHA=` |
| CI runner, `push` run | `ubuntu-26.04`, Nix 2.22.1 | the same |
| CI runner, `pull_request` run | `ubuntu-26.04`, Nix 2.22.1 | the same |

That is notion 1 measured across machines, for this SDK. What it does and does not cover:

* three x86-64 machines, all of them hosted virtual machines, two versions of Nix, one revision of
  nixpkgs (the one `flake.lock` pins). Not another architecture, not another nixpkgs;
* the **eleven**-patch SDK. The ten-patch SDK — the one the milestone's binaries name — has its own
  job since 2026-12-07 (below);
* the SDK. Nothing about the game's generated code or its binaries: notions 2 and 3 are untouched.

The step reports and does not gate. The owner decided on 2026-12-07 that it stays so for now
(arbitrage 12, F-040): a property is required after it has been observed for a while, and the
observation has only begun. It reads the recorded hash from the table above, on the line that carries the store path:
when the path moves — any change to a patch or to a check the build runs — it finds no recorded
hash, says there is nothing to compare, and the table is to be re-measured. A hash it cannot read
fails the step.

**The ten-patch SDK, across machines — a job since 2026-12-07** (arbitrage 11, F-040). The workflow
has a second job, `sdk-ten`, which builds `rexglue-sdk-ten` from nothing on a hosted runner, checks
by its own record that it is the ten-patch SDK, and prints its content hash beside the one in the
table above. It reports and does not gate, like the step for the eleven-patch SDK. What it can
establish is that the SDK the milestone names has the same bytes on machines that are not the
owner's; the owner's machine remains the owner's command, above, and the two answers are separate
lines of the same measurement.

Its first runs, on 2026-12-07 — each a build from nothing, in about twelve minutes, with the test
run of the milestone's SDK: 1 677 tests, 1 668 passed, the five known failures, 4 skipped:

| Machine | System image | Content hash of `rexglue-sdk-ten` |
|---|---|---|
| the cloud container of the table above | Ubuntu 24.04 | `sha256-8fjZIJ/DHw5QI5ymYBc+V4gk67pf3qInt/79dRcMA2Q=` |
| CI runner, `push` run | `ubuntu-26.04` | the same |
| CI runner, `pull_request` run | `ubuntu-26.04` | the same |
| **the owner's machine**, where the milestone was built | — | **not read yet** |

So the ten-patch SDK is bit-identical on three x86-64 machines, as the eleven-patch one is. **That
is not yet a statement about the milestone**: its binaries were linked against the copy of that
store path on the owner's machine, and only the owner's command says whether that copy has these
bytes. If it has, a collected path can be recovered by rebuilding it anywhere; if it has not, the
root of arbitrage 8 is all that keeps it.

**A build of the SDK can also fail without anything having changed** (F-042). The pinned SDK's own
suite has a race between test cases that share a temporary file; it failed one CI build in
thirty-one. Such a build is refused by the test-run check and produces no SDK at all, so it cannot
put different bytes behind a store path: every hash above comes from a complete, accepted run. The
remedy is to build again — **once, by hand**, after the log has shown that it is this defect and
nothing else: the owner's rule (arbitrage 13, F-044, amended by F-105, which says what the log must
show). On the owner's machine the second build is the same command with `--cores 1`: same store path,
one test at a time. Nothing builds again by itself, the five expected failures are not extended to
cover it, and no patch is applied for it today; one is decided for the A-candidate line's next
voluntary change. How often it happens,
why, and what each correction would do to the store paths: `docs/F-042_TEST_RELIABILITY_STUDY.md`.

**Which SDK a path is** is never read from its name. `python3 tools/check_sdk_variant.py --sdk PATH
--expect ten` decides from evidence, and `--evaluate` checks that the flake still evaluates to the
two recorded reference paths (F-034).

## 3. Notion 2 — the incremental generation

**Measured once** (F-028), on 2026-12-07, in the tree the milestone was built from: a second run of
`rexglue codegen` on unchanged inputs reported `0 written, 702 unchanged, 0 deleted` in 134 s.

What it shows: on that day, in that tree, at that path, the generator regenerated every file it
compared to the same bytes. What it does not show is in §1. One caution about the figure itself:
`702` is the generator's count of files *it compared*, and it does not agree with the three other
counts recorded for the same state (§5).

**What the complete rebuild added (F-046): an incremental generation is not only stable, it
remembers.** The generator keeps, beside the code, the list of which function goes in which file,
and reads it back on the next run. A tree that was generated, reconfigured and generated again
carries the distribution of its first generation; a new tree does not. That is why notion 2,
measured, never implied notion 3.

## 4. Notion 3 — the complete rebuild, prepared

### 4.1 What goes in

| Input | Where it is | Public? | How the rebuild takes it |
|---|---|---|---|
| The two game modules, `default.xex` and `fifadllzf.xex` | staged from the owner's disc image | **private** | `--image ISO` stages them again with `tools/stage_edition.py` as exported from the milestone's commit; `--modules DIR` copies them. Either way their SHA-256 must be the manifest's |
| The repository at the milestone's commit, `1f5f9fe` | this repository | public | `git archive` of that commit into the work folder — never the checkout, so nothing uncommitted can leak in |
| The private configuration: the code generator's manifest, the pointer and option files, the two host fixes | the milestone's `config/` | **private** | copied out of the milestone, each file checked against the manifest's hash first |
| The SDK | `/nix/store/l8k5…-rexglue-sdk-0.10.1` | public derivation | must be the path the manifest names **and** be identified as the ten-patch reference |
| The toolchain: generator, build type, compilers | recorded in the milestone's `bin/CMakeCache.txt` | — | read from that cache and passed to CMake unchanged; a recorded compiler that no longer exists is reported |

`host-fifawc10.toml`, the runtime configuration, is in the milestone and is **not** an input of the
build; it is left where it is.

**One input the record does not name: the shell.** The compiler ran inside some environment, and
under Nix an environment adds flags of its own. The milestone's record gives the compiler's path
and not the shell it was started from. If that was `nix develop`, the faithful environment is the
development shell **of the milestone's commit**, not of the current branch — whose shell now
carries the eleven-patch SDK. The procedure below uses the exported commit for that reason.

### 4.2 What comes out, and what it is compared with

| Output | Compared with |
|---|---|
| the generated C++ of each module | the manifest's two fingerprints, computed by the same algorithm — every file in path order, `codegen.stamp` excluded — and file counts |
| what the generator writes **outside** the two module folders | listed, because the fingerprint does not cover it (§5) |
| `fifawc10`, `libfifawc10_fifadllzf.so`, `librexgpu-xenos.so` | the manifest's three SHA-256 |
| the CMake cache of the new build | the milestone's, key by key |

When a binary differs, the tool does not stop at "different": it reports how many bytes differ and
in which ELF sections, and counts how often the original private path is embedded in the
milestone's binary. That last number is what tells a path effect from a real one.

### 4.3 What the binaries depend on

Listed by the same run, from the milestone's own binaries and without executing them: each one's
`RUNPATH` and `NEEDED` entries, the store paths they name and whether each is still present, and
the garbage-collection roots that keep the SDK alive. A binary that names a store path nothing
roots is one `nix-collect-garbage` away from not starting.

### 4.4 The procedure, on the owner's machine

Nothing below writes to the milestone, and **nothing below is started without the owner**: the
mandate of 2026-12-07 is *"Aucun lancement sans ma disponibilité"*. `W` is a new folder under the
private root; it must not exist, and it may be deleted afterwards. It needs room for a second
generated tree and a second build. Every command is run from a checkout of this branch.

**In the owner's order of eight operations** (F-044; the table is in `docs/ROADMAP.md`):

| Operation | Here |
|---|---|
| 1 — protect the ten-patch SDK | step 0, the lasting root |
| 2 — compare its content hash | the `nix path-info` command of §2, and its table |
| 3 — verify the confinement and the milestone's integrity | step 0, bubblewrap, then step 1 |
| 4 — rebuild the ten-patch milestone | steps 2 and 3, and step 4 if step 3 calls for it |

None of them starts before the owner has confirmed availability.

```bash
export M="$WC2010_PRIVATE_DIR/milestones-fifawc10/first-playable-match-linux-20261207"
export W="$WC2010_PRIVATE_DIR/rebuild-$(date +%Y%m%d-%H%M)"
```

**Step 0 — two things the run needs. Neither touches the milestone.**

*A lasting root for the ten-patch SDK* (arbitrage 8, F-040). The milestone's binaries name that
store path, and until something roots it one `nix-collect-garbage` removes it. The command builds
nothing: it registers a root for the path that is already there, and creates the folder of the link
if it has to.

```bash
nix-store --realise /nix/store/l8k5skhgg30vvdnm26pyl28z7msr19jd-rexglue-sdk-0.10.1 \
          --add-root "$WC2010_PRIVATE_DIR/gcroots/rexglue-sdk-ten"
```

```bash
nix-store --query --roots /nix/store/l8k5skhgg30vvdnm26pyl28z7msr19jd-rexglue-sdk-0.10.1
```

The second command lists what keeps the path; the link just made must be in it. If the first one
answers that the path *is required, but there is no substituter that can build it*, the path has
already been collected: `nix build .#rexglue-sdk-ten --out-link
"$WC2010_PRIVATE_DIR/gcroots/rexglue-sdk-ten"` builds it again and roots it, and whether it came
back with the same bytes is the comparison of §2. The link must stay where it is: removing it
removes the root.

*Bubblewrap* (reserves R-12 and R-13, F-039). The milestone is read-only by permission bits its
own owner set, which stops an accident and not a program: any command running as that user can
lift them. So the tool confines everything it starts, and for that it needs a `bwrap` that is
allowed to create a user namespace on this machine. Which one depends on the machine, and CI runs
the tool's tests with both:

```bash
export BWRAP="$(command -v bwrap)"
```

```bash
export BWRAP="$(nix build --inputs-from . nixpkgs#bubblewrap --no-link --print-out-paths)/bin/bwrap"
```

The first is the machine's own, when it has one; the second is the one of the nixpkgs revision
`flake.lock` pins, for a machine that has none. **They are not interchangeable everywhere**,
measured on a hosted runner on 2026-12-07: a distribution that restricts unprivileged user
namespaces through AppArmor — recent Ubuntu does — makes an exception for its own `/usr/bin/bwrap`
and refuses a bubblewrap from the Nix store with *setting up uid map: Permission denied*. NixOS has
no such restriction by default. Nothing has to be guessed: step 1 says which case this machine is in before
anything is built, because a confinement that cannot be set up stops the run there, with
bubblewrap's own message, as `CANNOT CONCLUDE`. **Do not lift a system restriction to get past
it** without deciding to. The other `bwrap` is the first thing to try. A read-only mount of the
milestone is the alternative: the tool accepts it as protection and then needs no bubblewrap for a
rebuild at another path — but a mount is the owner's to make, and the tool makes none.

**Step 1 — check, and nothing else.** Reads the manifest, verifies the milestone against it,
identifies the SDK, finds the commit, reports the toolchain, says how the milestone is protected
and whether the SDK has a lasting root. Writes nothing anywhere.

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" --bwrap "$BWRAP" --steps check
```

It ends with `VERDICT: PARTIAL SUCCESS` when all is well — nothing differs and nothing has been
rebuilt yet (§4.5). If it ends with `DIVERGENCE`, **stop there**: a milestone that no longer matches
its own manifest is a finding to report before anything is built. If it ends with `CANNOT
CONCLUDE`, the line says what stopped it; a confinement that cannot be set up is one such case,
and the tool does not go on without it.

**Step 2 — prepare the pristine tree.**

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" --bwrap "$BWRAP" \
        --image "$WC2010_PRIVATE_DIR/iso/<your>.iso" --steps prepare
```

**Step 3 — generate, build and compare, from the milestone commit's own shell.**

```bash
nix develop "path:$W/repo" --command \
    python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" --bwrap "$BWRAP" \
            --steps generate,build,compare
```

If the milestone was built from another shell, use that one instead; the cache comparison of step 3
will say whether the compilers agree. The generation took about 130 s the first time and the build
considerably longer.

Every invocation runs `check` again first, and steps 2 and 3 verify the tree they continue: the
modules and the configuration against the manifest, the exported repository, the links, the
generated code and the binaries against what the earlier step recorded, and the milestone against
the seal taken when the tree was prepared (reserve R-14). A tree that is not what its earlier steps
left is not continued; start a new one.

**Step 4 — only if step 3 ends with `CANNOT CONCLUDE` on binaries that differ while the milestone's
embed the original path.** Start again in a new folder, with the tree shown to the compiler at its
original path:

```bash
export W2="$WC2010_PRIVATE_DIR/rebuild-samepath-$(date +%Y%m%d-%H%M)"
```

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W2" --bwrap "$BWRAP" \
        --image "$WC2010_PRIVATE_DIR/iso/<your>.iso" --steps prepare \
        --same-path --original-root "$WC2010_PRIVATE_DIR"
```

```bash
nix develop "path:$W2/repo" --command \
    python3 tools/rebuild_milestone.py --milestone "$M" --work "$W2" --bwrap "$BWRAP" \
            --steps generate,build,compare
```

`--same-path` runs the generator and the build with `W2` appearing at the original private root.
**Inside the namespace the original tree and the milestone are hidden, not changed**; outside it
nothing moves. The tool creates nothing outside the work folder, so that place must already exist
as a directory; it must be the root the milestone's own build recorded, and may not be inside the
work folder or inside the milestone (reserve R-12). A tree prepared with `--same-path` stays so:
the later invocation need not repeat the flag, and may not contradict it.

Each run appends to `W/REBUILD_REPORT.md`. That report names private paths and hashes and **stays
private**; what comes back to this repository is the verdict, in words.

### 4.5 Reading the verdict

Every run ends with one line, `VERDICT: …`, and an exit status that says the same thing (reserve
R-15). There are four, and they are not degrees of one another:

| Verdict | Exit | It means | What may be said afterwards |
|---|---|---|---|
| **COMPLETE SUCCESS** | 0 | the five steps are done in this tree, the generated code and the three binaries are identical to the milestone's, and nothing was left unchecked | *the executable is completely reproducible* — independent of its path if the tree was at another path, **given its path** if it was prepared with `--same-path` |
| **PARTIAL SUCCESS** | 3 | everything this run did succeeded and matched, and it is not the whole answer: steps remain to be done in the tree, or a line is marked `NOT DONE` — the SDK has no lasting root, for instance | nothing about reproducibility yet. It is the normal end of steps 1 and 2 |
| **DIVERGENCE** | 1 | a difference is established: the generated code, a binary for which no path effect can be the cause, the milestone against its own manifest — or **the milestone changed**, which outranks every other outcome, including a stop | *does not reproduce*, with what differs; or, for a changed milestone, nothing until it is restored |
| **CANNOT CONCLUDE** | 2 | the run stopped — a refusal, a command that failed, a protection that could not be set up — or what it found does not settle the question: a binary differs at another path while the milestone's embeds the original one | nothing. For the embedded path, step 4 is what settles it |

How the outcomes of steps 3 and 4 combine:

| Generated code | Binaries, at another path | Binaries, at the same path | Verdicts | What it means |
|---|---|---|---|---|
| equal | equal | — | COMPLETE SUCCESS | **the executable is completely reproducible, and independent of its path.** Notion 3, measured |
| equal | differ, the milestone's embed the path | equal | CANNOT CONCLUDE, then COMPLETE SUCCESS | reproducible **given its path**. Worth recording as such; a path-independent build is then a possible improvement, not a defect |
| equal | differ, the milestone's embed the path | differ | CANNOT CONCLUDE, then DIVERGENCE | the generation reproduces and the compilation does not. The per-section report says where; an unnamed input (§5) or a non-deterministic step is the suspect |
| equal | differ, no path embedded | — | DIVERGENCE | the same, and no second run is needed to know it |
| differ | — | — | DIVERGENCE | the generated code itself does not reproduce from the recorded inputs. Stop: the milestone's inputs are not fully recorded, and that is the finding |

Any of these is a result. **Only the first two rows may be reported as "reproducible"**, and the
second only with its condition attached.

A candidate build (`--candidate`, `docs/LOT-05B_VALIDATION.md`) ends with the same four verdicts
and they mean less: its `COMPLETE SUCCESS` says that the candidate was built from the milestone's
inputs and that its generated code is the milestone's. It says nothing of the milestone's
reproducibility, and nothing of whether the candidate runs. **Since F-046 that verdict cannot be
reached**: no pristine tree gives the milestone's fingerprints. A candidate run is expected to end
`DIVERGENCE` on exactly the two generated folders, and its generated code is judged by
`tools/compare_generated_trees.py` against the pristine ten-patch rebuild instead (F-047,
`docs/LOT-05B_VALIDATION.md` §1).

### 4.6 What protects the milestone

The tool never writes to the milestone and never changes it in order to protect it — not a mode
bit, not a mount. What it does instead:

- every file of the milestone is opened for reading only;
- a work folder inside the milestone, or holding it, is refused, and so is one inside the
  repository;
- **it does not go on unless the milestone is effectively protected from what it starts**
  (reserve R-13). Protection is one of three things, and the run says which: a read-only mount;
  permissions that deny this user and that this user cannot lift — the files are someone else's
  and the user is not root; or, failing both, confinement. Permission bits set by the same user
  are **not** counted as protection. No protection and no bubblewrap: the run stops, and says that
  it does not change the milestone to protect it;
- **confined, a command can write to the work folder and to nothing else** (reserve R-12): the
  whole file system is read-only there, all capabilities are dropped, and the one writable place
  is the work folder — at its own path, or with `--same-path` at the original root. Staging, the
  generator, the configuration and the build all run that way;
- **the confinement is tested before it is trusted.** Before anything is started, a probe runs
  inside it and must report, from the inside, that no entry of the milestone can be written, that
  places outside the work folder cannot be written either, and that what appears at the work
  folder's place is the work folder. A bubblewrap that runs commands without confining them is
  caught by that probe;
- with `--same-path`, the destination of the mount is checked before any namespace exists: it
  must already be a directory, it must be the root the milestone's build recorded, and it may not
  be inside the work folder, inside the milestone, or over the SDK, the interpreter or bubblewrap
  itself. Nothing is created outside the work folder to make a mount possible;
- before the first step the tool records every path, size, mode and SHA-256 of the milestone, and
  compares after the last, **including when a step fails**; any difference is reported as
  `THE MILESTONE CHANGED` and decides the verdict whatever else succeeded. A tree continued in a
  later invocation also compares the milestone with the seal taken when the tree was prepared;
- a work folder that already exists is refused for `prepare`, and so are an existing `generated/`
  and an existing `build/` — a second run in the same tree would measure notion 2 again.

The confinement prevents; the seal notices. Neither replaces the other: the seal is what catches a
change made by something this run did not start.

### 4.7 What has been verified about the tool, and what has not

**Verified, on synthetic data**: `tools/test_rebuild_milestone.py` builds a synthetic repository, a
synthetic milestone with a manifest in the real format, a stand-in SDK, generator and CMake, and
minimal ELF files. **Bubblewrap is not a stand-in: the tests run the real one**, fail rather than
skip where there is none, and CI runs them twice — with the runner's own bubblewrap and with the
pinned one, the two that step 0 names. They check:

* the four verdicts and their exit statuses, each reached by its own case, and their precedence: a
  changed milestone outranks a stop, a stop outranks a mismatch found before it;
* that an honest rebuild at another path is recognised; that a generator writing something else, a
  module of another edition, the eleven-patch SDK offered for a ten-patch milestone, an unknown SDK
  that merely has the reference's name, a milestone file that is not what its manifest hashes, a
  file the manifest does not list and a commit the repository does not have are each reported;
* R-12: a tool the run starts **cannot** write into the milestone, beside it, or anywhere outside
  the work folder — the write fails with *Read-only file system* — and can write inside it; a
  `--same-path` destination that is relative, is `/`, is written with `..`, does not exist, is not
  the recorded root, is inside the milestone or would hide the SDK is refused each time, and
  nothing is created there; shown at an empty directory that exists, the tree is rebuilt and that
  directory is still empty outside the namespace;
* R-13: a writable milestone with no bubblewrap, with one that does not start, and with an
  impostor that runs commands unconfined, each stop the run before anything is started, and the
  milestone's modes are afterwards what they were; a milestone on a read-only mount is accepted as
  protected; which permissions count is decided by a function tested case by case;
* R-14: a module, a configuration file, a host fix, the exported repository, a link, the generated
  code or a binary changed between two invocations each stop the continuation, and so do another
  SDK, a `--same-path` that the tree was not prepared with, and a milestone changed in between;
* a build that embeds its path cannot be concluded at another path, matches at the original one
  inside the namespace, and diverges there when it really differs.

**Verified with real tools, without the game**: inside the same confinement, the real code
generator of the SDK starts and answers as it does outside, and a real CMake, Ninja and Clang
configure and build a small consumer of the eleven-patch SDK, with the build tree as the only
writable place. That shows the confinement does not break the toolchain; it shows nothing about
this game's generation or build.

**Not verified**: the tool has **never run on the real milestone**, the real generation or the real
build of the game, and has never been run on the owner's machine: how the milestone is found
protected there, whether unprivileged user namespaces are available there, and how long a confined
build takes are all unknown until step 1 says so. The format it parses was taken from the
milestone's manifest as recorded in the session that created it; if the file differs from that
record, step 1 will stop on it, which is what step 1 is for.

**The first real run, 2026-12-08 (F-045).** On the owner's machine, step 0 and step 1 gave what
they are for: bubblewrap confines there, the milestone matches its manifest, it is **not** protected
by its own permission bits and was accepted through the confinement. Step 2 staged from the image
the two modules the manifest hashes. Step 3 stopped in the generator after about 120 s — *cannot
create directories: File exists [generated/default]* — and the run ended `CANNOT CONCLUDE`, the
milestone untouched. The cause was in this tool: it made the link `pc/generated` and not the folder
the link leads to, and the stand-in generator of the tests wrote beside the link instead of through
it, so no test could see it. Both are corrected. **Nothing has been learnt yet about the generated
code or the binaries.**

**The second real run, the same day (F-046).** With the tool corrected, the generation (154 s) and
the build (299 s) ended without error, the continued tree was verified again before each step, and
the comparison ended **`DIVERGENCE`**: both module folders differ from the recorded fingerprints,
two binaries are `UNSETTLED` on an embedded path, the third is identical, the milestone untouched.
The tool did what it is for; what it cannot do is say *what* differs inside a folder whose
fingerprint differs — that was read by hand, and is in F-046. `tools/compare_generated_trees.py` now does that reading
(F-047): files, then functions, and one of four verdicts.

**This is what the owner calls the reserves' operational validation** (F-044): R-12 to R-15 are
taken as treated after review of the code, and they are not reported as closed before the
procedure of §4.4 has run on the real milestone and its result is recorded here.

## 5. What the milestone's record leaves undetermined

Found while preparing the rebuild. None of it says the milestone is wrong.

| | What the record says | What it does not settle |
|---|---|---|
| The number of generated files | *343 output files* (the generator's log); *700* (the two stamps, 45 + 655); *702 unchanged* (the second run); *704* (the fingerprint, 49 + 655) | **settled for three of them (F-046)**: the first module's stamp lists 45 files and four more are written beside it — `codegen.build.stamp`, `codegen.d`, `dll_targets.cmake` and `module_registry.cpp`; the second module's 655 are all in its stamp. *343* is still not accounted for |
| The fingerprint's coverage | it walks the two module folders | files the generator writes beside them — a top-level CMake fragment among them — are build inputs outside the fingerprint. **And it covers too much (F-046)**: `codegen.d` and `codegen.build.stamp`, which hold the tree's absolute path and a digest of the run, so the first module's fingerprint cannot be matched at another path |
| **The history of the tree** | nothing | **the input the record lacks (F-046).** `codegen.partition.json`, which the generator writes and reads back, decides which file each function is in; the milestone's came from a generation made before a configuration change. The milestone holds fingerprints of the generated code, not the code nor this file |
| The repository state | commit `1f5f9fe`, *"tree 2 change(s)"* | which two. Between that commit and the next, the files that changed are two documents, the then-prepared patch 0011 and its test: none is an input of the game's build or of the ten-patch SDK. The rebuild uses the bare commit; equal binaries clear the question |
| The manifest itself | rewritten once, to replace the stamp hashes with the fingerprints (F-028), before the owner's formal validation | nothing further: since F-031 the milestone is not written to |
| The build's shell | the compiler's path, in the CMake cache | the environment it ran in (§4.1) |

## 6. Rules that come out of this

1. **Each notion is named when it is claimed.** "Reproducible" alone is not a statement this project
   makes any more; it is the SDK, or an incremental generation, or the executable.
2. **A rebuild is judged against the milestone, never the other way round.** If they differ, the
   milestone stays what it is and the difference is what gets explained.
3. **The milestone is never modified** — not to fix its manifest, not to add what its record lacks.
   What is missing from the record is written here.
4. **A verdict is reported whatever it is.** "It does not reproduce" closes part C of LOT-05B as
   surely as "it does".
