# Building the Linux port, start to finish

The procedure that produced the first Linux executable for an edition other than upstream's, on
2026-12-06. It assumes a copy of the game you own and a NixOS or Nix-enabled machine.

That executable became the milestone `first-playable-match-linux-20261207`, the project's functional
reference (`docs/DECISIONS.md` F-031). **This page is for a new build.** Rebuilding the milestone
itself is another procedure, with another SDK: `docs/REPRODUCIBILITY.md` §4.

**Nothing of the game ever enters this repository.** The disc image, the extracted modules, the
configuration derived from them, the generated C++ and the build all live under
`$WC2010_PRIVATE_DIR`. `tools/check_no_game_data.py` proves the repository is clean; it does not
police your disk.

## 0. The one trap, and how this procedure avoids it

`nix build` leaves a symlink called `result`, and this repository builds **three** SDKs from the
same pin. Whichever you built last owns `result`, and a host built against the wrong one links,
runs, and silently lacks a patch.

| Attribute | Patches | For |
|---|---|---|
| `.#rexglue-sdk` | 0001–0011 | **a new build** — this page |
| `.#rexglue-sdk-ten` | 0001–0010 | the milestone, and only the milestone |
| `.#rexglue-sdk-nine` | 0001–0009 | comparing the effect of 0010 |

**So `result` is never used below**, and neither is a name. Every step takes the store path
explicitly, and the path is checked against evidence before anything is built on it:

```bash
SDK=$(nix build .#rexglue-sdk --no-link --print-out-paths | tail -1)
```

```bash
python3 tools/check_sdk_variant.py --sdk "$SDK" --expect eleven
```

The check reads the patch set the SDK itself records, or, for the two reference builds, compares
the real path with the ones in `nix/reference-sdk.json`. It does not look at the name: the ten-patch
build is called plain `rexglue-sdk-0.10.1`, so a test on a suffix cannot tell it from anything
(F-034).

This is not hypothetical: the first configure of 2026-12-06 found `rexglue-sdk-0.10.1-nine`,
reported it in its output, and exited 0. This page then guarded against it by refusing a path
ending in `-nine` — a check that the third build made worthless.

## 1. The edition

```bash
python3 tools/stage_edition.py --image "$WC2010_PRIVATE_DIR/iso/<your>.iso" \
                               --into  "$WC2010_PRIVATE_DIR/game"
```

It names the game partition, extracts `default.xex` and `fifadllzf.xex` at the sizes the image
declares, and prints the title id, media id, version, load geometry, entry points and both SHA-256
with a verdict against the edition upstream was built from.

**Either verdict is usable.** A match means upstream's `pc/config/` applies as it stands. A mismatch
means §2.

## 2. The configuration, for an edition that is not upstream's

Build the LZX decompressor once, against the libmspack the SDK already vendors:

```bash
SRC=$(nix eval --raw .#rexglue-sdk.src)
M=$SRC/thirdparty/libmspack/libmspack/mspack
clang -O2 -I "$M" -I "$SRC/thirdparty/libmspack/libmspack" -o lzxdec \
      tools/lzxdec/lzxdec.c "$M/lzxd.c" "$M/system.c"
export LZXDEC=$PWD/lzxdec
```

Then re-derive the code pointers with upstream's own tools, which need `cryptography`:

```bash
python3 tools/find_code_pointers.py "$GAME/default.xex"   config/default_pointers.toml
python3 tools/find_code_pointers.py "$GAME/fifadllzf.xex" config/fifadllzf_pointers.toml
```

**1.4 seconds for both.** What the SDK reads from the image itself — every function start and size in
`.pdata`, 58 602 entries in our edition — is not re-derived and never needs to be.

What is **not** produced by a tool, and what each costs, is in `docs/DECISIONS.md` F-017, F-022 and
F-023: `setjmp`/`longjmp`, `function_table_base`, the host-side hook addresses, and the residue of
functions the compiler emitted with no `.pdata` record.

## 3. The private build tree

The SDK's CMake integration re-runs codegen from the manifest **in the source directory**, so the
source directory cannot be this repository: its manifest is upstream's and names upstream's paths.
A private `pc` solves it without touching anything here:

```
$WC2010_PRIVATE_DIR/fifawc10-ours/
  VERSION                     -> <repo>/VERSION
  pc/CMakeLists.txt           -> <repo>/pc/CMakeLists.txt
  pc/CMakePresets.json        -> <repo>/pc/CMakePresets.json
  pc/src                      -> <repo>/pc/src
  pc/res                      -> <repo>/pc/res
  pc/fixes/                      ours: the hooks name our edition's addresses
  pc/fifawc10_manifest.toml      ours, a REAL file (see below)
  pc/config                   -> ../config
  pc/generated                -> ../generated
  config/                        ours: the configuration files of our edition
  generated/                     empty to begin with — and it must exist (see below)
```

**The folder `generated/` must exist before the first generation.** The generator writes to
`generated/<module>` beside the manifest, that is through the link `pc/generated`; it makes the
module's folder and not the link's target. On a link that leads nowhere it stops, after two minutes
of work, with `cannot create directories: File exists [generated/default]` (F-045).

**The manifest must be a real file, not a symlink.** ReXGlue resolves every path in it relative to
the directory the manifest is *in*, which for a symlink is the link's directory and not the target's.
A symlinked manifest sent `../game` to the wrong place and the generator reported the entry point
XEX as missing.

## 4. Generate

```bash
cd "$WC2010_PRIVATE_DIR/fifawc10-ours/pc"
$SDK/bin/rexglue codegen --log-level=debug --log-file=../logs/codegen.log fifawc10_manifest.toml
```

Read the log before anything else. What our first three runs reported, in order:

| Run | Outcome |
|---|---|
| 1 | **failed**: 9 unresolved tail branches |
| 2 | succeeded, but left `cannot seal (1 unresolved)` and an `Unresolved b target` in the Write phase — which would have surfaced as an undeclared label at **compile** time |
| 3 | clean: 0 unresolved, 0 pending, 86 884 + 4 753 functions over 343 files, 132 s |

**Do not add a seed to make a run pass.** Each of those ten targets was analysed first, and the
criteria to apply are in `docs/DECISIONS.md` F-024. A seed that silences a diagnostic without an
analysis is how the technical referential reached 5 373 of them.

## 5. Build

```bash
cmake -S "$PRIV/fifawc10-ours/pc" -B "$PRIV/fifawc10-ours/build" -G Ninja \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=clang++ \
      -Drexglue_DIR=$SDK/lib/cmake/rexglue
cmake --build "$PRIV/fifawc10-ours/build" --parallel $(nproc)
```

Then check what a zero exit code does not tell you:

```bash
ldd -r build/fifawc10 | grep 'undefined symbol'
```

```bash
LD_LIBRARY_PATH=build ldd -r build/libfifawc10_fifadllzf.so | grep 'undefined symbol'
```

Both must print nothing. The variable in the second command is for `ldd` alone, so that it can
resolve the module's own dependencies while inspecting it; it is not how the game is started.

On our first link they printed `__imp__sub_82CBD7E0` and
`__imp__sub_829655A8` — upstream's two host-side hooks, at addresses that do not exist in our
edition. The linker caught what would otherwise have failed at load time.

## 6. What it produced, for the record

| | |
|---|---|
| `fifawc10` | 9 747 912 bytes |
| `libfifawc10_fifadllzf.so` | 170 451 776 bytes |
| `librexgpu-xenos.so` | 6 687 144 bytes |
| undefined symbols | **0** in both |

## 7. Before running it

**How the module gets loaded depends on the SDK**, and this is the one place where a new build
differs from the milestone:

| Built against | The runtime looks for the game module | So the launch needs |
|---|---|---|
| eleven patches | at `<folder of the executable>/libfifawc10_fifadllzf.so`, and nowhere else (F-032) | nothing: no link, no `LD_LIBRARY_PATH` |
| ten patches — the milestone | under the bare name `fifawc10_fifadllzf`, through the dynamic loader's own search | route A: a link of that name beside the executable, and `LD_LIBRARY_PATH` for the game process only (F-029) |

A build against the eleven-patch SDK has been launched that way twice, on the owner's machine, on
2026-12-08 and 09 — Trial 0 of `docs/LOT-05B_VALIDATION.md` (F-049, F-050): both times the running
process had no `LD_LIBRARY_PATH` and had mapped the module from the folder of its executable, and
the second trial is passed by the owner's statement. One machine; the campaign of that document is
what follows.

`docs/LOT-02_PROTOCOL.md` §2bis is the launch protocol, and it needs the owner. The configuration
file is prepared at `$PRIV/fifawc10-ours/userdata/fifawc10.toml`; it sets `game_data_root` and
**deliberately does not set the two graphics settings**, because the app applies them itself only
when the file has not, and the first thing to read in the log is the line it prints afterwards
(`docs/GRAPHICS_SETTINGS.md` §1).
