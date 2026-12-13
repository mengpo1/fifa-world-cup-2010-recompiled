# The A-candidate's patches (LOT-05C)

Six patches applied **after** the eleven of `patches/rexglue-sdk/`, on the pinned SDK `bd833a2`
(v0.10.1). They are the owner's arbitrages 2, 3, 4 and 10 of LOT-05C-A
(`docs/LOT-05C-A_SDK_STUDY.md` §13; recorded in `docs/DECISIONS.md` F-093), carried out in
`docs/LOT-05C-B_IMPLEMENTATION.md` and F-094. Each patch file starts with its own description; the
diff follows it.

| | Patch | What it does | Why | Anomaly it is meant to inform |
|---|---|---|---|---|
| 0101 | `report-the-first-unclaimed-fault-once-with-its-context` | when no handler claims a SIGSEGV/SIGILL, records **once** — in the signal handler, async-signal-safely — the host PC, its module and file offset, the faulting address, up to 16 words of host stack (only from a readable mapping holding the stack pointer, never past its end; none in doubt — reserve R-41), the guest thread's id, `lr`, `ctr` and `r0`–`r31`; writes it to stderr at once, and to the log from the vsync thread later; counts every unclaimed fault. **The handler still returns and the instruction is still re-executed**: the existing behaviour and thresholds are unchanged (arbitrage 4) | arbitrage 2 (diagnostic 1), 4 | `BUG-007` |
| 0102 | `report-the-context-of-a-refused-heap-release` | keeps the existing `BaseHeap::Release failed …` line, then adds: the region the address falls in, its state and protection, the guest thread and `lr`, and the host call chain (module + offset); full detail for the first 64 refusals, a count every 1 000 after | arbitrage 2 (diagnostic 2) | `BUG-008` |
| 0103 | `count-the-silence-the-audio-callback-splices-in` | counts, in SDL's audio callback, the chunks of silence inserted when the guest has not supplied a buffer, apart from the silence before the first real buffer; logs a line at most every 5 s and only if silence was spliced, and totals at shutdown | arbitrage 2 (diagnostic 3) | `BUG-001` |
| 0104 | `decode-gamma-on-an-8888-to-gamma-render-target-transfer` | back-port of upstream **`87bf97d2`**: the condition that chooses the gamma conversion on an ownership transfer between an 8888 and a gamma render target was inverted (`!=` → `==`), Vulkan and Direct3D 12 | arbitrage 3 | `BUG-003` (hypothesis) |
| 0105 | `stop-freeing-title-owned-apcs-after-delivery` | back-port of upstream **`4c26323f`**: an APC queued by the title lives in the title's memory; the pin freed it with the system heap after delivery. SDK-queued APCs are unaffected | arbitrage 3 | `BUG-008` (hypothesis) |
| 0106 | `remove-shared-memory-names-left-by-dead-processes` | back-port of the substance of upstream **`48846eeb`**: on Linux the guest memory's shared-memory name carries the process id (`xenia_memory_<pid>_<16 hex>`), and at start-up the names of **exactly** that form (decimal pid without sign or leading zero, exactly 16 lowercase hex digits, nothing after) whose process is known to be dead (`kill` answers `ESRCH`) are removed; a live process or any other answer keeps the name, and a refused removal stops nothing (reserve R-43). Windows keeps the pin's name. **Names of the pin's old form are never touched**. Limits: PID namespaces and PID reuse, in the header | arbitrage 10 | the `/dev/shm` residue (arbitrage 15 (b)) |

## The rules these patches keep

* **Only `src/` (never `src/codegen/`) and `tests/`.** No installed header, no code-generation
  template, nothing of the code generator, so the game's generated **text** cannot change.
  `tools/check_candidate_a.py patches` refuses anything else, in CI. Identical generated text is
  not by itself identical compiled code (reserve R-45): that also depends on the compiler, its
  flags and the headers it reads, and M4 checks it on the objects (`tools/compare_object_code.py`).
* **Each patch applies alone on the eleven-patch tree and in sequence**, so a single diagnostic
  can be dropped without rewriting the others.
* **0101, 0102, 0103 and 0106 carry their own tests** in the SDK's suite (fourteen in all: five for 0101, three for 0102, two for 0103, four for 0106; 0104 and
  0105 have none: `87bf97d2` came without a test, and `4c26323f`'s test is built on a kernel test
  fixture, `KernelFixture`, that the pin does not have, so it was not ported), required by name in the
  derivation's check phase.
* **The signal-handler code calls nothing outside an allow-list** of async-signal-safe functions
  (`tools/check_candidate_a.py objects`, run on the compiled objects in the derivation).

## Two builds

| Flake attribute | Patches | Use |
|---|---|---|
| `rexglue-sdk-candidate-a-diag` | 0101–0103 | the diagnostics alone: a session that changes nothing but what is reported |
| `rexglue-sdk-candidate-a` | 0101–0106 | the diagnostics and the three back-ports |

Neither is the default, neither replaces the eleven-patch SDK, and neither is used by the port until
the owner builds a candidate with one on their machine (`docs/LOT-05C-B_LOCAL_MANDATES.md`). The
nine-, ten- and eleven-patch builds keep their store paths (`tools/check_sdk_variant.py --evaluate`,
`tools/check_candidate_a.py evaluate`).

## Not here: the experimental patch

`patches/rexglue-sdk-experimental/0201-…` (the EDRAM wrap setting, after camillerobin) is **not**
part of this candidate: the candidate's builds refuse a source that carries it
(`tools/check_candidate_a.py source`). It has its own build, `rexglue-sdk-experimental-edram`; see
that folder's README.

## Licence and attribution

The back-ports come from ReXGlue (BSD 3-Clause, the same licence as the SDK). 0104 is adapted from
`87bf97d2`, 0105 from `4c26323f`, 0106 from `48846eeb`; each patch names its upstream commit. The
three diagnostics are this project's own and are not upstream changes.
