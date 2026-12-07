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
| | … across machines, the eleven-patch SDK | **yes, on three machines** (2026-12-07): the same content hash | the CI step that prints it (§2) |
| | … across machines, the ten-patch SDK — the milestone's | **not yet**: a second machine has built it; the two results have not been compared | §2 — one command on the owner's side |
| 2 | **Stability of an incremental generation** — a second generator run in the same tree writes nothing | **yes, once** | `0 written, 702 unchanged, 0 deleted` (F-028) |
| 3 | **Complete reproducibility of the executable** — a new tree from the recorded inputs gives the same generated code and the same three binaries | **no** | `tools/rebuild_milestone.py`, prepared, run on synthetic data only (§4) |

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
* the **eleven**-patch SDK. The ten-patch SDK — the one the milestone's binaries name — is evaluated
  by CI and not built there; for it the comparison above is still the owner's to make;
* the SDK. Nothing about the game's generated code or its binaries: notions 2 and 3 are untouched.

The step reports and does not gate, and whether it should is left to the owner (arbitrage 12 of the
roadmap). It reads the recorded hash from the table above, on the line that carries the store path:
when the path moves — any change to a patch or to a check the build runs — it finds no recorded
hash, says there is nothing to compare, and the table is to be re-measured. A hash it cannot read
fails the step.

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

Nothing below writes to the milestone. `W` is a new folder under the private root; it must not
exist, and it may be deleted afterwards. It needs room for a second generated tree and a second
build.

```bash
export M="$WC2010_PRIVATE_DIR/milestones-fifawc10/first-playable-match-linux-20261207"
export W="$WC2010_PRIVATE_DIR/rebuild-$(date +%Y%m%d-%H%M)"
```

**Step 1 — check, and nothing else.** Reads the manifest, verifies the milestone against it,
identifies the SDK, finds the commit, reports the toolchain. Writes nothing anywhere.

```bash
nix build .#rexglue-sdk-ten --out-link "$WC2010_PRIVATE_DIR/gcroots/rexglue-sdk-ten"
```

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" --steps check
```

The `--out-link` is deliberate: it makes the ten-patch SDK a garbage-collection root (arbitrage 8).
If the check reports a mismatch, **stop there**: a milestone that no longer matches its own manifest
is a finding to report before anything is built.

**Step 2 — prepare the pristine tree.**

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" \
        --image "$WC2010_PRIVATE_DIR/iso/<your>.iso" --steps prepare
```

**Step 3 — generate, build and compare, from the milestone commit's own shell.**

```bash
nix develop "path:$W/repo" --command \
    python3 tools/rebuild_milestone.py --milestone "$M" --work "$W" --steps generate,build,compare
```

If the milestone was built from another shell, use that one instead; the cache comparison of step 3
will say whether the compilers agree. The generation took about 130 s the first time and the build
considerably longer.

**Step 4 — only if step 3 reports binaries that differ *and* embedded paths.** Start again in a new
folder, with the tree shown to the compiler at its original path:

```bash
export W2="$WC2010_PRIVATE_DIR/rebuild-samepath-$(date +%Y%m%d-%H%M)"
```

```bash
python3 tools/rebuild_milestone.py --milestone "$M" --work "$W2" \
        --image "$WC2010_PRIVATE_DIR/iso/<your>.iso" --steps prepare \
        --same-path --original-root "$WC2010_PRIVATE_DIR"
```

```bash
nix develop "path:$W2/repo" --command \
    python3 tools/rebuild_milestone.py --milestone "$M" --work "$W2" --steps generate,build,compare
```

`--same-path` runs the generator and the build inside a mount namespace (bubblewrap) in which `W2`
appears at the original private root. **Inside that namespace the original tree and the milestone
are hidden, not changed**; outside it nothing moves. It needs `bwrap` on the path.

Each run appends to `W/REBUILD_REPORT.md`. That report names private paths and hashes and **stays
private**; what comes back to this repository is the verdict, in words.

### 4.5 Reading the verdict

| Generated code | Binaries, at another path | Binaries, at the same path | What it means |
|---|---|---|---|
| equal | equal | — | **the executable is completely reproducible, and independent of its path.** Notion 3, measured |
| equal | differ, paths embedded | equal | reproducible **given its path**. Worth recording as such; a path-independent build is then a possible improvement, not a defect |
| equal | differ | differ | the generation reproduces and the compilation does not. The per-section report says where; an unnamed input (§5) or a non-deterministic step is the suspect |
| differ | — | — | the generated code itself does not reproduce from the recorded inputs. Stop: the milestone's inputs are not fully recorded, and that is the finding |

Any of the four is a result. **Only the first two rows may be reported as "reproducible"**, and the
second only with its condition attached.

### 4.6 What protects the milestone

- every file of the milestone is opened for reading only;
- a work folder inside the milestone, or holding it, is refused, and so is one inside the
  repository;
- before the first step the tool records every path, size, mode and SHA-256 of the milestone, and
  compares after the last, **including when a step fails**; any difference is reported as
  `THE MILESTONE CHANGED` and fails the run whatever else succeeded;
- a work folder that already exists is refused, and so are an existing `generated/` and an existing
  `build/` — a second run in the same tree would measure notion 2 again.

### 4.7 What has been verified about the tool, and what has not

**Verified**: `tools/test_rebuild_milestone.py` builds a synthetic repository, a synthetic milestone
with a manifest in the real format, a stand-in SDK, generator, CMake and bubblewrap, and minimal ELF
files. It checks that an honest rebuild at another path is recognised; that a generator writing
something else, a module of another edition, the eleven-patch SDK offered for a ten-patch milestone,
an unknown SDK that merely has the reference's name, a milestone file that is not what its manifest
hashes, a file the manifest does not list and a commit the repository does not have are each
reported; that a write into the milestone by a tool the run started is caught; that a build which
embeds its path differs at another path and matches at the original one inside a namespace; and
that the refusals of §4.6 hold. The mount-namespace arguments were also run once against the real
bubblewrap (0.13.1), on synthetic data.

**Not verified**: the tool has **never run on the real milestone**, the real generator or the real
build. The format it parses was taken from the milestone's manifest as recorded in the session that
created it; if the file differs from that record, step 1 will stop on it, which is what step 1 is
for.

## 5. What the milestone's record leaves undetermined

Found while preparing the rebuild. None of it says the milestone is wrong.

| | What the record says | What it does not settle |
|---|---|---|
| The number of generated files | *343 output files* (the generator's log); *700* (the two stamps, 45 + 655); *702 unchanged* (the second run); *704* (the fingerprint, 49 + 655) | which files each count includes. A fresh generation counted four ways settles it |
| The fingerprint's coverage | it walks the two module folders | files the generator writes beside them — a top-level CMake fragment among them — are build inputs outside the fingerprint |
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
