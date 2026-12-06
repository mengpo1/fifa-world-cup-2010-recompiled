# The third port, and what it changes

`RamiChaaben8/Fifa_World_Cup_2010_PC_Port` at `7ca2bea8` (2026-11-04), **MIT**, read on 2026-12-06.
Nothing of theirs was run; `NOTES.md` is 7 029 lines and `NOTES_archive.md` 850, and the
configuration, patches and tools were read as text. Attribution is kept wherever their work is used.

Three measurements of our own copy were made with **upstream CalinGraphics' tools** (BSD-3) during
this study. They are the reason the study matters, and they are in §2.

## 1. The reference edition is now fully identified

**Read**, from `NOTES.md` §Game Identity and §Modules. This project publishes what CalinGraphics
never did:

| | Reference edition | Ours |
|---|---|---|
| Title ID | `454108E4` | `454108E4` |
| Media ID | **`24473D52`** | `6CCD3565` |
| Version | **0.0.0.2** | **0.0.0.3** |
| Region | PAL | PAL |
| `default.xex` SHA-256 | `d0df5465…337d` | `DCE08CE3…E287` |
| `fifadllzf.xex` SHA-256 | `462676f9…905d` | `788474D3…6485` |

**The two hashes it publishes are character for character CalinGraphics' expected values.** So the
owner's report is confirmed from the source, and the two projects are built from **the same disc**.

That gives the answer the whole of LOT-01 was circling: **our copy is version 0.0.0.3 of the same
PAL release, and theirs is 0.0.0.2.** Not another region, not another SKU — a later build of the
same game. Everything measured follows from it.

### 1.1 The geometry, module by module

This project also publishes the load and `.text` geometry and both entry points, which lets our
copy be compared field by field. **Measured** with `tools/check_edition.py`, extended for this
study to read the entry point:

| | Reference 0.0.0.2 | Ours 0.0.0.3 | |
|---|---|---|---|
| `default.xex` load / size | `0x82000000` / `0x1F0000` | same | **identical** |
| `default.xex` `.text` / size | `0x82050000` / `0x11067C` | same | **identical** |
| `default.xex` entry point | `0x820FB900` | `0x820FB900` | **identical** |
| `fifadllzf.xex` load / size | `0x82300000` / `0x1850000` | same | identical |
| `fifadllzf.xex` `.text` / size | `0x82650000` / `0x1288DB4` | `0x82650000` / **`0x1288DD4`** | **+0x20** |
| `fifadllzf.xex` entry point | `0x82832840` | **`0x82833420`** | **+0xBE0** |

So the loader module did not change between the two builds, and the game module grew by **32 bytes
of code** with its entry point moved by **0xBE0**.

That also explains the two drifts measured in `LOT-01_EXECUTABLE_COMPARISON.md` §3.5 — `+0x600` in
one neighbourhood and `+0x20` for a branch into the import thunks. The net growth is `+0x20`, so
between those two points there are both insertions and removals. The displacement is **not
monotonic**, which is why no global shift could ever be found.

**The hashes differ while the geometry is identical** because the Media ID and the version live in
the XEX header, and the security info's digests and signature cover it. Two otherwise identical
modules with different Media IDs cannot have the same hash.

## 2. The adaptation method, demonstrated rather than estimated

This is the part that changes the project's plan.

### 2.1 The SDK already reads the game's own function table

**Read**, in the pinned SDK: `phase_register.cpp` logs *"added {} functions from PDATA"* and
`ctx.scan.pdataSizes[beginAddr] = size`, and `phase_discover.cpp` uses those sizes. This project
decoded the same table by hand — `.pdata` at RVA `0x2D6000`, **58 601** big-endian
`RUNTIME_FUNCTION` entries, `begin + ((info >> 8) & 0x3FFFFF) * 4` — and used it to audit their 291
overrides.

So function starts and sizes are **not** what has to be re-derived: the image carries them and the
SDK consumes them. What has to be re-derived is the residue, exactly as CalinGraphics'
`find_code_pointers.py` states it: *"Virtual methods, callbacks and small helpers often have no
`.pdata` entry and are never the target of a direct call, so static analysis misses them."*

### 2.2 Re-deriving it, measured

`tools/xeximage.py` and `tools/find_code_pointers.py` are upstream's, BSD-3, and they run on Linux
once `tools/lzxdec/lzxdec.c` is built against the libmspack the SDK already vendors. Both were run
on **our own** modules, writing only into the private environment:

| | Upstream's configuration | Re-derived from our copy | Overlap |
|---|---|---|---|
| `default_pointers.toml` | 659 entries | **659 entries** | **659 — every one, nothing missing, nothing extra** |
| `fifadllzf_pointers.toml` | 17 024 entries | 17 025 entries | **5 360 (31 %)**; 11 664 only theirs, 11 665 only ours |

**`default.xex`'s configuration transfers exactly**, and now non-circularly: the tool derived those
659 addresses from our image without ever seeing their file. **`fifadllzf.xex`'s does not** — 69 % of
it is theirs and not ours.

**It took 1.4 seconds.**

> **Correction.** `LOT-01_EXECUTABLE_COMPARISON.md` §5.1 priced re-deriving at *"days to weeks"*,
> carried over from the technical referential's own audit. For the pointer configuration that
> estimate is wrong by orders of magnitude: it is one command per module. The cost of adaptation is
> **not** in finding the pointers.

### 2.3 Where the real cost is, and one hole

What a re-derived configuration still needs, and what each costs:

| | Item | State for our copy |
|---|---|---|
| code pointers | 659 + 17 025 | **done**, 1.4 s, above |
| `function_table_base` | a value chosen to miss both images and both tables | upstream reasons it out in a comment; the same reasoning applies |
| `setjmp` / `longjmp` | **not found** | see below |
| the autofix residue | 13 entries in upstream's configuration | unknown until a generation runs; this is the real unknown |
| the boot fix's hook address | `sub_82CBD7E0` in their edition | lands **336 bytes inside** a function in ours; must be re-found |

**The hole: `setjmp`/`longjmp`.** Upstream's `find_setjmp.py` finds **no candidate** in our
`fifadllzf.xex`, and their declared `0x8283C680` holds `7D3BE02E` in our image — not a prologue.
Relaxing the heuristic to drop its predecessor rule still finds nothing. Upstream says why it
matters: *"Without these, a longjmp returns to the wrong place and the game carries on down the
error path (skipping init steps)."* So this is a named, specific gap in any configuration we
re-derive, and it is **not** solved by running their tools.

## 3. The convergence that matters: a stale vertex buffer

**Independently reached by this project, on Direct3D 12**, as its last open lead on a HUD that stops
being drawn (`NOTES.md`, *Open: per-draw geometry, and the vertex upload path*):

> `D3D12CommandProcessor::IssueDraw` calls `SharedMemory::RequestRange` for a vertex buffer **only
> when its address or size changed** … A missed invalidation keeps a stale copy on the host.

That is **the same defect** as F-015, which this project's study found on the **Vulkan** side of the
same SDK, and upstream's `cf75b89` fixes **both** command processors in one commit, after both
projects' pins.

Their symptom is worth stating precisely, because it is the shape we fear: the HUD's draw state,
shader, texture, blend state, render target and resolve chain are **byte-for-byte identical**
between a working frame and a broken one, the pause menu drawn from the same shader and the same
texture renders perfectly, and the failure is **cumulative across a session** rather than tied to a
match index. Identical state, geometry absent.

**What this does and does not establish.** It establishes that two projects, independently, on two
renderers, on the same SDK era and the same game, arrived at the same caching mechanism. It does
**not** establish that this is the cause of their HUD problem — their own notes keep it as a lead —
nor that it would cause anything in our build. But F-015 is no longer a backport proposed on a code
reading alone, and that is a material change to its case.

Two cautions of theirs worth adopting outright:

1. At `log_level = "info"` the GPU resource path is **uninstrumented**, so *"log silence is not
   evidence that the path is correct."* Our first-launch protocol reads counters, and this says what
   their absence means.
2. A config file that fails to parse is **silently ignored**: `LoadConfig` logs the error before
   logging is initialised, so nothing reaches any log. They lost a run to a `\U` escape in a Windows
   path. Our protocol already reads the settings back from the app's own log line rather than
   assuming the file took effect — this is why that matters.

## 4. The graphics settings: the two projects disagree

| | CalinGraphics | RamiChaaben8 |
|---|---|---|
| `gpu_allow_invalid_fetch_constants` | **true**, set by the app | not mentioned |
| `execute_unclipped_draw_vs_on_cpu` | **true**, set by the app | **false**, set in the config file |
| Renderer | Direct3D 12 | Direct3D 12 |

They are opposite on one of the two settings the owner authorised. Reading their notes dissolves most
of the contradiction: the run that was supposed to test `false` **never applied it**, because the
config file did not parse (§3, caution 2), so *"H1 was never tested"* in their own words. Their
`false` is a hypothesis under test, not a measured conclusion.

**Consequence for us:** CalinGraphics' `true`/`true` stands as the only values any project has
actually run, and the comparative trial of `docs/GRAPHICS_SETTINGS.md` §4 is the right way to settle
it — with the settings read back from the log, not assumed.

## 5. The 291 overrides, and what they are worth

**Read.** Their `fifadllzf_overrides.toml` carries **291** entries (not 292 — the figure in the
mandate is one too many, and their own audit says 291 twice). They are **function boundary
overrides** — a start and an exclusive end — not the same object as CalinGraphics' 17 024 *code
pointers*, and they were obtained by a different method: a runtime one. The SDK logs
`INVALID INDIRECT CALL: target=… LR=… CTR=…`, and an override is added at the target.

Their audit of all 291 is the most rigorous piece of work in the corpus, and its results are
transferable as **method**, not as addresses:

| Finding | Entries |
|---|---|
| last instruction is a hard terminator (`bctr` 138, `b` 91, `blr` 60) | 289 |
| conditional return (`beqlr cr6`) — the truncation class | 2 |
| clean boundary at `end` | 210 |
| next word is code but not a registered start, nothing branches to it | 67 |
| **split extents**: an interior conditional branch targets `end`, which is a registered function | **10** |
| adjustor-thunk tails | 2 |

**Their value to us is zero as data and high as method.** As data: every key is an address in the
0.0.0.2 image, and §2.2 measured that 69 % of that module's addresses do not transfer. As method,
three things are worth copying:

1. **Audit a boundary by decoding its last word.** A start without a terminator at `end` is a
   candidate truncation, and that is checkable statically, in bulk, from `.pdata`.
2. **The `beqlr` trap.** A conditional return is *not* a terminator: the fall-through is real code.
   Their two genuine truncations were exactly that, and the generated body stopped at
   `if (ctx.cr6.eq) return;`. Any tool we write to validate boundaries must treat `bclr` with
   `BO != 20` as a non-terminator.
3. **A split extent is not a semantic loss** when the branch is explicit: codegen emits a tail call
   to the registered body. Their 10 split extents are config-incomplete, not broken. That is the
   distinction the technical referential never drew, and it is why 5 373 seeds looked survivable.

## 6. The multi-region claim is false, and unchecked

**Read**, `README.md`: *"Your own ISO of 2010 FIFA World Cup South Africa (Xbox 360, **any
region**)"*.

Nothing in `Launcher.ps1` or the installer computes or compares a hash of the ISO or of either
module — **no validation at all**, unlike CalinGraphics' launcher, which refuses a differing copy by
design.

Yet the same project pins Media ID `0x24473D52` and version `0.0.0.2` in its notes, and its 291
overrides are addresses decoded from that exact image.

And §2.2 measures the consequence: a different **version** of the **same region** already shares
only **31 %** of the game module's pointer configuration. A different region cannot do better.

**So the claim is unsupported as written, and nothing in the project would catch a user who took it
at face value.** A build would compile and then misbehave in ways indistinguishable from game bugs.
The lesson for this fork is the opposite of the claim: **an address-keyed configuration needs the
hash gate CalinGraphics has**, and `tools/check_edition.py` is ours.

## 7. Convergent, and edition- or SDK-specific

| | Convergent across projects | Specific |
|---|---|---|
| SDK era | all three in **v0.10.x**: CalinGraphics `bd833a2` (= v0.10.1), RamiChaaben8 `0.10.0.2-dev`, ours the same pin as CalinGraphics | RamiChaaben8's earlier releases used 0.3.3, and its `rexglue-local-changes.patch` is against a tree whose layout is `include/rex/graphics/…` |
| The stale vertex-buffer range | **both projects, two renderers** (§3) | the fix is upstream's `cf75b89`, after both pins |
| `0x8211A170` in `default.xex` | **both**: CalinGraphics' only `default.toml` seed, and RamiChaaben8's first *"has no blocks"* warning | — |
| `default.xex` | identical geometry, identical entry point, and its 659 pointers re-derive exactly from our copy | — |
| The 64-bit argument truncation | RamiChaaben8 found it in the marshaller; CalinGraphics works around the symptom in `0008` | **absent from v0.11.0**, which is gabarited on the argument size |
| Function boundaries | `.pdata` is authoritative and the SDK reads it | every address is per-edition |
| `fifadllzf.xex` addresses | — | **per-edition**: 31 % overlap between 0.0.0.2 and 0.0.0.3 |
| Graphics settings | both ship Direct3D 12 | they disagree on `execute_unclipped_draw_vs_on_cpu`, and one side never tested its value (§4) |
| Method for indirect calls | both end up enumerating targets | CalinGraphics statically (`find_code_pointers.py`), RamiChaaben8 at runtime (`INVALID INDIRECT CALL`) |

## 8. Does CalinGraphics remain the best base?

**Yes, and this study strengthens it rather than weakening it.** Judged on what matters for a first
playable match on Linux:

| | CalinGraphics | RamiChaaben8 |
|---|---|---|
| Does it reach a match? | **yes**, 60 fps, released | **yes**, reaches gameplay, with open HUD and crash work |
| Host code to port | **16 files, 3 touching a Windows API** | a PowerShell launcher, an installer, `XContentInstaller`, stubs, overrides; much larger surface |
| SDK patches | **8**, small and local | a large `rexglue-local-changes.patch` against a differently laid-out tree, plus ~24 per-file round patches |
| Configuration method | **static tools that we have just run successfully** | runtime-driven overrides, which need the game running to grow |
| Validates the copy | **yes**, by hash | **no** (§6) |
| Licence | BSD-3 | MIT |
| Build | one `build.ps1`, already reproduced under Nix | PowerShell installer chain |
| Documentation | terse | **exceptional** — 7 879 lines of measured, verified-or-inferred notes |

RamiChaaben8's value to this project is **not** as a base. It is as the **reference edition's
identity** (§1), as the **method** for auditing boundaries (§5), as the **independent corroboration**
of F-015 (§3), and as two cautions about trusting logs and config files. All four are now folded in.

**No change of reference project is proposed.** Nothing is integrated from either project blindly:
§5 takes method and not addresses, and F-015 remains prepared and unregistered pending the owner.

## 9. What this study does not establish

- That our 0.0.0.3 copy can be made to work. §2.2 re-derives the pointer configuration; the autofix
  residue, `setjmp`/`longjmp` and the boot-fix hook address are open (§2.3).
- That the 31 % overlap is a measure of *incompatibility*. It measures that **their list is not
  ours**; the finder is a heuristic over vtables and `lis`/`addi` pairs, and two images legitimately
  yield different sets.
- That the stale vertex-buffer cache causes anything, in either project or ours (§3).
- Anything about their 291 overrides' correctness for their own edition beyond what their audit
  claims, which was read and not re-verified.
