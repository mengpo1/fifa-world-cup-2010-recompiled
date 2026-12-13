> **Annex C of the LOT-05C-A dossier** (`docs/LOT-05C-A_SDK_STUDY.md`). A working annex prepared by a read-only research pass over public sources on 2026-12-13; the items the dossier relies on were re-read by its author (dossier §2). Local paths of the study environment are elided as `scratchpad/…`. **No statement here closes or attributes any anomaly.**

# LOT-05C-A — upstream ReXGlue SDK, bd833a2 .. origin/development (0e2b759a): codegen, input, platform, API

Read-only study. Clone: `scratchpad/ext/rexglue-sdk`. Range: `git log --no-merges bd833a2..origin/development`
= **675 non-merge commits** (the brief's "~614" is `bd833a2..v0.14.0`; development adds 61 more).
v0.14.0 is not an ancestor of origin/development only because of the release merge commits; no
non-merge commit of v0.14.0 is missing from development (`rev-list --no-merges origin/development..v0.14.0` = 0).

First containing tag was computed by successive ranges (`bd833a2..v0.11.0`, `v0.11.0..v0.12.0`, …,
`v0.14.0..origin/development` = "dev(untagged)"). Counts: v0.11.0 334, v0.12.0 100, v0.13.0 104,
v0.13.1 3, v0.14.0 73, dev 61. Note: ~20 commits dated 2026-09-28..10-01 (before bd833a2's own date)
are **not** ancestors of bd833a2: they came from a long-running branch merged later.

Notation: **ESTABLISHED** = read in source/diff at the cited revision. **HYPOTHESIS** = inference not
verified. No statement below says that anything fixes a BUG; at most "bears on mechanism X, a lead for BUG-00N".
Our app files read: `pc/src/*.{h,cpp}`, `pc/fixes/*.cpp`, `pc/CMakeLists.txt`, `pc/fifawc10_manifest.toml`,
`pc/config/*.toml`, `nix/rexglue-sdk.nix`, `patches/rexglue-sdk/README.md`, patch 0003 and 0011.

---

## 0. Headline findings

1. **ESTABLISHED — the lowering of `lwarx`/`ldarx`/`stwcx.`/`stdcx.` and of `sync`/`lwsync`/`eieio` is
   unchanged in substance from bd833a2 to origin/development.** `lwarx` is still a plain non-atomic
   load into `ctx.reserved` (dev `src/codegen/builder/memory.cpp:59-69`), `stwcx.` still a
   `std::atomic<T>::compare_exchange_strong(..., acq_rel, acquire)` against the reserved *value*
   (`memory.cpp:72-86`). Only spelling changed (`uint32_t` → `u32`, commit **36624ca1**, 2026-10-09,
   v0.11.0). `sync`/`eieio` → `seq_cst` fence, `lwsync` → `acq_rel` fence (dev `builder/system.cpp:73-88`),
   identical to bd833a2. **`isync` still has no builder** in development: binutils' table now decodes
   it (`thirdparty/disasm/ppc-inst.h:779 PPC_INST_ISYNC`, via **5c81126d**) but it is absent from the
   dispatch table, so it would emit `REX_UNIMPLEMENTED` (dev `instruction_dispatch.cpp:566-577`), as at
   the pin. **No upstream commit in the range changes the reservation emulation (no address-keyed
   reservation, no reservation invalidation on plain stores, no ABA protection).** Migrating would not
   change H3/H6's lowering.

2. **ESTABLISHED — CONTRADICTION with BUG-007_DIAGNOSIS §3ter/R-31 that must be resolved first.**
   At **bd833a2**, the template that generates `<project>_pch.h`
   (`resources/templates/codegen/pch_h.inja:313-335`, blob `68274d2`, the exact base that our patch
   0003 applies to) defines the "global lock" as a **real process-wide recursive mutex plus a counter**:
   ```
   #define REX_CHECK_GLOBAL_LOCK() ([&]() -> u64 { auto lock_ = rex::thread::global_critical_region::AcquireDirect();
                                     return ppc_global_lock_count_().load() ? 0 : 0x8000; }())
   #define REX_ENTER_GLOBAL_LOCK() do { rex::thread::global_critical_region::mutex().lock(); ppc_global_lock_count_().fetch_add(1); } while (0)
   #define REX_LEAVE_GLOBAL_LOCK() do { auto old_count_ = ppc_global_lock_count_().fetch_sub(1); assert(...); rex::thread::global_critical_region::mutex().unlock(); } while (0)
   ```
   The form quoted in §3ter — `#define REX_ENTER_GLOBAL_LOCK() (ctx.msr &= ~static_cast<u32>(0x8000))`
   — **does not exist at bd833a2**. Upstream history of that macro (`git log -G"define REX_ENTER_GLOBAL_LOCK"`):
   - bd833a2: recursive mutex + counter (above);
   - **a07615e0** (2026-10-01, v0.11.0): `rex::platform::InterruptMask::Disable()/Enable()` (from **bc4d43e6**);
   - **ded3f1e7** (2026-10-02, v0.11.0): `(ctx.msr &= ~u32(0x8000))`, `REX_LEAVE_GLOBAL_LOCK() ((void)0)`;
   - **efcd130d** (2026-10-18, v0.11.0): `~static_cast<u32>(0x8000)` — the exact text §3ter quotes.
   Likewise the generated `lwarx` line §3ter quotes, `ctx.reserved.u32 = *(u32*)REX_RAW_ADDR(ea);`, uses
   the `u32` spelling introduced by **36624ca1**; the pin's builder emits `*(uint32_t*)REX_RAW_ADDR(...)`
   and `std::atomic<uint32_t>` (`bd833a2:src/codegen/builders/memory.cpp:209,214`).
   **So the generated tree that §3ter read (`private/generated/default/wc2010_pch.h`, project name
   `wc2010`, while our manifest names the project `fifawc10`) carries two independent fingerprints of a
   codegen at or after efcd130d (v0.11.0 or later), not of bd833a2.** I could not read that private tree.
   HYPOTHESES, none verified: (a) the candidate's generated code was produced by a newer `rexglue`
   binary than the pinned SDK (e.g. another installation on PATH, or a tree generated elsewhere); (b) the
   quote in §3ter was taken from another tree than the one actually built; (c) a mechanism I have not
   found rewrites the template. **Consequence**: if the shipped build is really bd833a2 codegen, then
   `mtmsrd r13` regions are serialised process-wide by `global_critical_region` (and also against SDK
   code that takes that same mutex: `kernel_state.cpp`, `function_dispatcher.cpp`, `entry_table.cpp`,
   `xboxkrnl_modules.cpp`, `xboxkrnl_threading.cpp:1184,1206`, and the access-violation path whose callback
   takes `global_lock_locked_once`), and R-31's "excludes nothing" would be false for that build; if the
   shipped build is post-v0.11 codegen, then the binaries were not built from the pinned codegen and
   the "pin" is not what runs. **Either way something in the BUG-007 record is wrong.** Cheapest check:
   `grep -n "GLOBAL_LOCK\|global_critical_region" <generated>/<project>_pch.h` and
   `grep -c "uint32_t\*)REX_RAW_ADDR" <generated>/*.cpp` in the tree that produced the running binaries;
   and compare the generated tree's header with the template of the SDK store path the binary links.

3. **ESTABLISHED — upstream ended the repeat mechanism of BUG-007 (not its cause).** At bd833a2,
   `ExceptionHandlerCallback` (`src/core/exception_handler_posix.cpp`, end of function) simply returns
   when no handler claims the fault, so the faulting instruction re-executes (the established loop).
   **1f2fabaf** (2026-10-01, v0.11.0) adds `ForwardUnclaimed()` (chain to the previous handler or
   `SIG_DFL`), **506e6a41** (same day) adds core crash reporting for every fault kind, and **b0b39a81**
   (2026-11-02, v0.11.0) records a thread-local `GuestFault` and `DescribeCrashAddress()` (dev
   `src/kernel/memory.cpp:155-221`) that prints "unhandled title read of 0x…", the guest address and the
   guest thread id/name, while `crash.cpp:102,233` prints the host `pc`. Upstream now **dies once with a
   report containing the host PC** instead of looping. This is exactly the datum BUG-007 §5 lists as
   missing. Backport: small in principle at the pin (forward unclaimed signal + log `ex.pc()`), but the
   upstream code sits on the rewritten `rexbase` crash layer; a hand-written equivalent is
   **easy (≈30 lines)**, a literal backport **hard**. This changes observability, not the first fault.

4. **ESTABLISHED — a codegen correctness fix that is a plausible lead for H1/H4 (uninitialised or
   stale guest memory): d8dbcd56** (2026-11-25, v0.12.0) "clear the 128-byte cache line on a plain
   dcbz". At bd833a2 `build_dcbz` (`src/codegen/builders/system.cpp:162-170`) emits
   `ea = (rA + rB) & ~31; memset(REX_RAW_ADDR(ea), 0, 32);` — **32 bytes**, while Xenon's cache line
   is 128 and the commit says *"titles clear buffers with plain dcbz stepping 0x80"*. If our title zeroes
   structures that way, 96 of every 128 bytes are left with their previous contents: zero on a freshly
   committed page, stale on a recycled one — which matches "zero only sometimes" in reverse and can
   leave a stale or null pointer field. HYPOTHESIS; verify by counting
   `memset((void*)REX_RAW_ADDR(ea), 0, 32)` in the generated tree. Backport: **trivial** (one builder
   line), but it forces a regeneration of all generated .cpp (no TOML change).

5. **ESTABLISHED — migration cost is a rewrite of the app layer and a full regeneration.** Every
   SDK API our app uses is gone in development: `rex::ReXApp`, `REX_DEFINE_APP`, `REXCVAR_DEFINE_BOOL`,
   `REXCVAR_GET`, `rex::cvar::{LoadConfig,HasNonDefaultValue,SetFlagByName,GetFlagByName}`,
   `OnConfigurePaths/OnPreSetup/OnCreateDialogs/OnPostSetup`, `rex::PathConfig`, `rex::RuntimeConfig`,
   `REX_KERNEL_MEMORY()`, `runtime()->file_system()->RegisterSymbolicLink` (0 occurrences at dev for
   each; counts at pin 1…337). Replaced by `rex::app::App`/`TitleApp` + `REX_TITLE_APP`/`REX_TITLE_APP_MAIN`
   (**71851734**, **8aea9e17**), `REX_SETTING` settings with dotted names (**6bcd7f05**, **20157132**),
   module system (`REX_SERVES/REX_NEEDS` **fcc64b31**, `REX_UI/REX_INPUT/...` **a7ab7c5a**), CMake
   `find_package(rexglue 0.15.0)` + `rexglue_project` (**351bc94d**, **0c497709**). Our two patches with
   upstream equivalents (0003 function_table_base → **55ef3ecc**; 0011 LoadNamed → **20157132/cf76aa0a**)
   would be dropped; 0004/0006 (precise vblank, `frame_rate_limit`, `VdSwapCount`) have no direct upstream
   equivalent (`frame_rate_limit` and `VdSwapCount` absent at dev; `gpu.vblank_rate` **62b2c3f9** is
   a different knob). The **codegen TOML keys we use are all still accepted** (see §3).

---

## 1. (a) Codegen — detailed entries relevant to BUG-007 and to regeneration

For each: hash · date · subject · first tag · files · mechanism · old behaviour at bd833a2 · consequence · backport.

### 1.1 Reservation / barriers / MSR

| Item | ESTABLISHED |
|---|---|
| **lwarx/ldarx** | bd833a2 `src/codegen/builders/helpers.h:276-287` `emitAtomicLoadReserve`: `ea=rA+rB; ctx.reserved.uN = *(uintN_t*)REX_RAW_ADDR(ea); rD = bswap(reserved)`. Dev `src/codegen/builder/memory.cpp:59-69` identical except `uN` spelling and `ctx.Reserved()` which may be a local when `reserved_as_local` is set (that option exists at both; our `codegen_options.toml` does not set it). |
| **stwcx./stdcx.** | bd833a2 `helpers.h:300-313`, dev `memory.cpp:72-86`: `cr0.lt=0; cr0.gt=0; cr0.eq = atomic<T>*(RAW(ea))->compare_exchange_strong(reserved, bswap(rS), acq_rel, acquire)`. **cr0.so is not set from XER[SO] in either.** On failure `compare_exchange_strong` writes the current memory value into `reserved` — same at both. |
| **sync / lwsync / eieio** | unchanged: seq_cst / acq_rel / seq_cst fences (bd833a2 `builders/system.cpp:34,44,54`; dev `builder/system.cpp:73-88`). |
| **isync** | no builder at either; dev decoder knows it (`PPC_INST_ISYNC`=777), dispatch miss → `REX_UNIMPLEMENTED(addr,"isync")` at runtime. |
| **docs** | dev `docs/site/pages/codegen/codegen-pipeline.md:205`: *"The macros REX_CHECK_GLOBAL_LOCK, REX_ENTER_GLOBAL_LOCK and REX_LEAVE_GLOBAL_LOCK … read and write this bit. They take no lock."* — upstream's deliberate model. |

| Commit | Date | Subject | Tag | Files | Mechanism | At bd833a2 | Consequence for us | Backport |
|---|---|---|---|---|---|---|---|---|
| **bc4d43e6** | 10-01 | feat(platform): add ranked mutexes … and an interrupt mask | v0.11.0 | include/rex/platform mutex/interrupt mask (6 files) | introduces `InterruptMask` used by a07615e0 | absent | prerequisite only | n/a |
| **a07615e0** | 10-01 | refactor(kernel)!: replace the XObject classes with a handle table and KernelThread | v0.11.0 | 122 files incl. `resources/templates/codegen/pch_h.inja` | global lock macros: recursive `global_critical_region` mutex → `InterruptMask::Disable/Enable` | mutex form present | if migrated, the `mtmsrd r13` regions stop being mutually exclusive across threads (see §0.2) | not a candidate |
| **ded3f1e7** | 10-02 | feat(kernel): add DPC dispatch, Ke mutants, timers and interrupts | v0.11.0 | 65 files incl. pch template | macros become `ctx.msr` bit only; LEAVE = no-op | mutex form present | same; this is the form §3ter quotes | n/a |
| **efcd130d** | 10-18 | refactor: use named casts … | v0.11.0 | 96 files | spelling `static_cast<u32>(0x8000)` — exact text of §3ter | — | fingerprint (§0.2) | n/a |
| **e5b48481** | 11-03 | fix(codegen): mask mtmsrd to the EE and RI bits | v0.11.0 | `include/rex/ppc/context.h`, `src/codegen/builder/system.cpp`, `tests/ppc/asm/instr_mtmsrd.s` | `ctx.msr = (rS & 0x8002) | (msr & ~0x8002)` | bd833a2 `builders/system.cpp:330` uses mask **0x8020** (EE + IR) | changes generated text of every mtmsrd; MSR bit 0x20 no longer writable, RI (0x2) writable. No effect on exclusion. | trivial, regenerates |
| **36624ca1** | 10-09 | refactor: use rex types in place of std types | v0.11.0 | many | `uint32_t` → `u32` in emitted code | `uint32_t` | fingerprint (§0.2); cosmetic | n/a |

### 1.2 Codegen correctness fixes that change generated values (possible leads, all HYPOTHESIS as to relevance)

| Commit | Date | Subject | Tag | Files (non-test) | Mechanism / old behaviour at bd833a2 (ESTABLISHED where stated) | Relevance | Backport |
|---|---|---|---|---|---|---|---|
| **d8dbcd56** | 11-25 | fix(codegen): clear the 128-byte cache line on a plain dcbz | v0.12.0 | `src/codegen/builder/system.cpp` | pin clears 32 B aligned to 32; Xenon clears 128 B (§0.4) | lead for H1/H4 (stale/uninitialised fields) and possibly other memory-content anomalies | trivial; regen |
| **02a002f8** | 11-10 | fix(codegen): set CA from the sign when srad and sraw shift out every bit | v0.11.0 | `builder/logical.cpp` | CA wrong for negative source shifted ≥64/32 (commit text) | arithmetic edge; low | easy; regen |
| **c9f19382** | 11-10 | fix(codegen): saturate fctid and fctidz at exactly 2^63 | v0.11.0 | `builder/floating_point.cpp` | 2^63 converted to 0x8000…0 instead of 0x7FFF… | FPU edge | easy |
| **ab61f2e6** | 11-10 | fix(codegen): set both vcmpbfp bounds bits for NaN and keep CR6 bit 0 clear | v0.11.0 | vector builder | VMX compare edge | VMX/graphics math | easy |
| 77bbb7d3, 80c6aba8, 750d5597, 57b701b5, 6de395a7, dc3b7351, 23a625ed, 95f546eb, c901aa7f | 10-07..11-21 | VMX/FPU fixes (vsl lane shift, AltiVec decode, vpkd3d128, vupkd3d128, fctiwz, vpkpx, vmaddfp/vnmsubfp rounding, mtvscr/mfvscr, VSCR SAT, estimate instructions, vmaxuw) | v0.11.0/v0.12.0 | codegen builders, `include/rex/ppc/*` | numeric correctness; vmaxuw/vpkpx/mtvscr were unimplemented at pin (would trap; BUG-007 §3ter found 0 traps, so not used by our generated code) | leads only for numeric/graphics anomalies, not for a null read | medium each (depends on 5c81126d builder layout) |
| **66660e55** / **d8a93be7** / e007b1d6 / 6069ba19 | 10-15 / 11-21 / 10-10 / 10-20 | VSCR NJ at thread start; masked FP control word at context start; ARM64 FPCR rounding read-back; ARM64 flush mask FZ only | v0.11.0/v0.12.0 | runtime/ppc | host FP environment per guest thread | denormal/rounding behaviour; ARM64 ones matter for LOT-06 | easy-medium |
| **e8f302da**, **0c304f32** | 10-30, 11-21 | copy v14..v31 through ctx around register-sharing calls; keep r0/r11/r12 in ctx across a call to a register-sharing function | v0.11.0, v0.12.0 | `function_graph.cpp`, `builder/context.cpp` | with `*_as_local`, a callee that shares registers could see stale values at pin (commit text) | **relevant to us because `ctr_as_local/xer_as_local/cr_as_local` are enabled** — but these fixes concern r0/r11/r12/v14-v31, i.e. `non_volatile_as_local`/`non_argument_as_local`, which we do **not** enable. HYPOTHESIS: low relevance | medium |
| **43c2983d** | 12-01 | forget the FP mode after a mid function hook call | v0.13.0 | `builder/context.cpp` | FP mode cache after midasm hook | we use `REX_HOOK_RAW`, not midasm hooks; low | easy |
| **cc04cca2** | 11-25 | treat a thunk that only branches to setjmp or longjmp as that function | v0.12.0 | builder context | setjmp/longjmp via thunk | we set `setjmp_address/longjmp_address` directly (fifadllzf.toml); relevant if Lua error path goes through a thunk; HYPOTHESIS | easy |
| **48eafbbc** | 10-09 | fix(ppc): read 64-bit export arguments as a whole | v0.11.0 | shim/function headers, xboxkrnl_threading | 64-bit args to exports read as two halves at pin | kernel calls with 64-bit args (timeouts); low/unknown | medium |
| **3bfd774c**, **fa6b73b3** | 10-08, 10-18 | run host calls into recompiled code on the thread's own registers; follow the PPC calling convention for host calls | v0.11.0 | `include/rex/ppc/function.h`, `hook.h`, `stack.h`, function_dispatcher, xboxkrnl_threading | at pin a host→guest call builds a **fresh `PPCContext{}`** copying only r1 (−0x70), r13, fpscr (ESTABLISHED from the removed `CallFrame`/auto-isolating call code) | callbacks into guest (thread start, APC, DPC, timers, notification/XAM callbacks) run with zeroed other registers incl. `msr`, `reserved`; HYPOTHESIS: a lead for start-up faults in callback paths, unverified | hard (runtime rewrite) |
| **5b5165b1** | 10-09 | compare generated register values as u64 | v0.11.0 | test template only | test harness | none at runtime | n/a |

### 1.3 Function detection, jump tables, boundaries, .pdata, data scan

| Commit | Date | Subject | Tag | Mechanism | At bd833a2 | Consequence | Backport |
|---|---|---|---|---|---|---|---|
| **5c81126d** | 10-15 | refactor(codegen): decode instructions with the binutils table and select builders by opcode | v0.11.0 | replaces the hand-written decoder (`codegen/ppc/opcode.cpp`) by binutils' table; builders keyed by `PPC_INST_*` | old decoder; `function_scanner.cpp:1244` emitted undecodable words as comments | every generated file changes; decode coverage differs → BUG-007 §3ter's "dropped without a trap" case (c) changes | not a backport, it is the migration |
| **11742bf4** | 10-15 | stop block discovery at the entry of another known function | v0.11.0 | scanner stops at known entries | pin could run a function body into the next function | boundaries change; could make our `autofix` seeds partly redundant | medium |
| **223c8e8d** | 10-13 | remove the late jump table pass and the unused scanners | v0.11.0 | −975 lines of scanner | pin has late pass | jump-table detection changes | n/a |
| **e9c1a0f6** | 10-17 | fix jump tables, noreturn calls, function ends and funclet saves | v0.11.0 | 31 files incl. `include/rex/ppc/pdata.h` | several mis-detections at pin | could change control flow of switch statements; HYPOTHESIS lead for H3 only if a mis-detected table is on the start-up path | hard |
| **a86428b0** | 10-17 | register code that no function reaches and size import thunks by shape | v0.11.0 | gap fill + millicode | unreached code not registered at pin | indirect calls to unregistered code fail at pin; our `*_pointers.toml` (17k entries from `find_code_pointers.py`) compensates | hard |
| **32195385** | 11-21 | find and name every copy of the millicode helpers | v0.12.0 | savegpr/restgpr copies | — | boundaries | medium |
| **5da3f0aa** | 11-04 | remove the data region scan and the data_region_threshold setting | v0.11.0 | key removed | key exists at pin | we don't use the key | n/a |
| **5f7e1d4b, 7d8175ef, aeaeaddb, ee8bbf4f** | 12-08 | jump table bound from the branch before the dispatch; only `mtspr CTR` as the mtctr; shifted halfword tables read 2 bytes/entry; index register writes from the decoder | **development only** (in no release; corrected after the independent review — an earlier version said v0.14.0) | `function_scanner.cpp` | **wrong bound / wrong entry width at pin** for these patterns (commit texts) | a wrongly sized halfword table would dispatch to wrong targets: HYPOTHESIS lead for H3 if present in our binary | medium (scanner code diverged) |
| **36ec388c** | 11-26 | warn about functions that read non volatile registers their caller set | v0.12.0 | diagnostic | — | would print warnings at codegen; useful diagnostic for our boundaries | n/a |
| **55dd9b0b** | 10-25 | perf: forward stack stores, fuse vector stores and tail call functions | v0.11.0 | options `forward_stack_stores` etc.; templates change | — | opt-in; changes generated code if enabled | n/a |
| **9740cacf** | 10-24 | choose fast or exact vector math per instruction | v0.11.0 | `vector_math` table in TOML | — | optional key | n/a |
| eae80aa3, 5732df8b | 11-26 | multi-threaded body generation; index pending functions | v0.12.0 | speed | — | faster codegen | n/a |

### 1.4 Manifest / configuration format (does a migration force changes to `pc/fifawc10_manifest.toml` and `pc/config/*.toml`?)

ESTABLISHED: every key our files use is in dev's `src/codegen/config_keys.cpp`: `name, sdk_version, game_root, includes, guest_path, file_path, out_directory_path, ctr_as_local, xer_as_local, cr_as_local, function_table_base, setjmp_address, longjmp_address, functions{name}`. Keys removed since the pin (`data_region_threshold`, `large_function_threshold`, `max_jump_extension`, `indirect_calls`, `rexcrt`) are not used by us. So **no forced TOML edit**; but:

| Commit | Date | Subject | Tag | Consequence |
|---|---|---|---|---|
| **55ef3ecc** | 11-25 | feat(codegen): place a binary's function table with function_table_base | v0.12.0 | upstream equivalent of our patch 0003 (same key name). Patch 0003 can be dropped on migration; the runtime layout code differs (HYPOTHESIS: same semantics, to verify) |
| **1ed1f08c** | 10-16 | apply top level manifest keys to every binary and match DLL imports by name | v0.11.0 | top-level keys now apply to entrypoint and modules; we pass options by `includes` per binary, so no conflict expected |
| **84e0e45d** | 10-24 | warn about unknown and mistyped manifest keys | v0.11.0 | codegen will flag stale keys; ours are all known |
| f80b0e80 | 10-11 | name the manifest module path key and test the manifest loader | v0.11.0 | `guest_path` naming; ours already uses it |
| a336aff0, 6ab8d392, 72a1790b | 10-24, 11-15, 10-24 | remove unused analysis settings and REX_MEMORY_SIZE; keep two settings for generated code; multi-config presets | v0.11.0/v0.12.0 | generated `rexglue.cmake` / presets differ; our `pc/CMakePresets.json` probably must be regenerated (HYPOTHESIS) |
| **8080d38e**, **2737103a**, **c2cc6aef** | 12-09 | write the section digest of each binary into its PPCImage; read the section digest of an XEX/game executable; **refuse a game executable whose section digest differs from the recompiled code** | dev(untagged) | runtime refuses a mismatching `default.xex`/`fifadllzf.xex`. Our users supply their own disc/ISO (patch 0005 path): a different revision of the game would be refused instead of running. ESTABLISHED in subject; behaviour with our two-binary layout HYPOTHESIS |
| **576ec3d3, 40c7f18c, e8b02711, 445a8a53** | 12-10 | one generated tree per variant; hooks/host calls bound to the selected variant; named guest addresses per variant; select the variant module by section digest | dev(untagged) | variants are opt-in; generated tree layout (`generated/<variant>/…`) and hook binding change (`REX_HOOK_RAW` still exists at dev: 17 occurrences) |
| d98cd270 | 11-08 | rename the image config the title defines to kPPCImageConfig | v0.11.0 | our `Fifawc10App::Create` passes `PPCImageConfig` → rename |
| bcc3e9d5 | 12-09 | discover project manifests and allow init without an existing XEX | dev | tooling only |
| manifest `sdk_version` | — | dev `manifest.cpp:402-417` rewrites `[project].sdk_version` after each run | our manifest line `sdk_version = "0.10.0"` would be rewritten by codegen (file modified in place) |

**Would a migration force a new generation?** ESTABLISHED: yes — builder spellings (36624ca1), decoder (5c81126d), templates (pch, `_stack_access.inja`, `REX_PHYSICAL_OFFSET_IN_CODE`), section digest and module/variant registration all change the generated tree, and dev refuses modules from another SDK build (**6f7c95e2**, v0.11.0). The `[functions]` seed lists in `pc/config/*_pointers.toml` and the `autofix` entries remain syntactically valid; whether they are still needed or now conflict with the new scanner (11742bf4, a86428b0) is HYPOTHESIS — must be re-run with `tools/autofix_codegen.py` and compared (`tools/compare_generated_trees.py`).

---

## 2. (b) Input — BUG-006

ESTABLISHED at bd833a2: `src/input/mnk/mnk_input_driver.cpp:26` `REXCVAR_DEFINE_BOOL(mnk_mode, false, …)`; keyboard/pad merge in `src/input/state_merge.cpp` `MergeInto` (OR of buttons, max of triggers, larger-magnitude stick, newest packet number).
ESTABLISHED at origin/development: `include/rex/hid/input_system.h:44` `REX_SETTING(bool, mnk_mode, false, "Keyboard and mouse act as a pad")` — **still off by default**; new settings `hid.drivers` ("sdl3"), `hid.shared_pads` (false, "Every pad feeds user 0"), `hid.background_input`, `hid.mnk_mouse`, `hid.mnk_passthrough`; aliases map our flat names `mnk_mode`→`hid.mnk_mode`, `keybind_*`→`hid.keybind_*` (`src/base/settings/aliases.cpp:161-191`). Merge logic `src/hid/merge.cpp` `MergeInto` is the **same algorithm** (OR buttons, max triggers, larger magnitude) minus packet numbers; radial deadzones added. The keyboard pad (`src/hid/keyboard_mouse_pad.cpp`) now ignores key-down while unfocused (`:447,495,526`), releases on `kFocusLost` (`:534`), and `IsEnabled()` = `mnk_mode || mnk_passthrough` (`:245`).

| Commit | Date | Subject | Tag | Files | Mechanism | At bd833a2 | Consequence | Backport |
|---|---|---|---|---|---|---|---|---|
| 772e7fd3 | 10-03 | refactor: move audio and input into the rex-apu and rex-hid modules | v0.11.0 | many | module split | `src/input` | rename of everything input | n/a |
| 67d67343 | 10-06 | move the window and overlays into rex-ui-sdl3 and add key chords | v0.11.0 | ui | key chords | — | our `rex::ui::RegisterBind("bind_fps_counter","F2",…)` API changes (RegisterBind still exists, 3 refs at dev) | — |
| **8902706c** | 10-23 | feat(hid): add input bindings, key capture and pad info | v0.11.0 | 34 files | binding sets, key capture | flat keybind cvars | keybinds become a binding API | hard |
| a39939a7 | 10-13 | order input listeners in InputListenerList | v0.11.0 | ui | listener order | — | low | — |
| **ac2a4749** | 10-24 | scale the stick deadzone against the axis range | v0.11.0 | hid | deadzone scaling | different | pad feel | easy |
| **d6f1ddbe** | 11-02 | feat(hid): add the input system and its drivers | v0.11.0 | hid | new input system | — | the code BUG-006 would be tested on is entirely new | n/a |
| e15f4d2b, e0e6ed05, f160828d | 11-07, 11-08, 11-28 | VirtualKey vocabulary into rexbase; strong pad device id; EnumSet button masks | v0.11.0/v0.13.0 | hid/base | refactors | — | API only | — |
| **90888a9b** | 11-07 | fix(xam): take keystrokes from any user and from the devices the flags select | v0.11.0 | `src/xam/xam_input.cpp`, `src/xam/input_convert.h`, hid | `XamInputGetKeystroke(Ex)` user/flags handling | at pin keystrokes restricted (commit subject) | bears on how a keyboard reaches the title through XAM keystroke APIs; lead for BUG-006 coexistence | medium |
| **6384603d** | 11-25 | fix(hid): return the pad state from the poll a read makes | v0.12.0 | `sdl3_input_driver.cpp` | stale state returned at pin (#615) | SDL driver differs at pin (`src/input/sdl`) | pad latency | medium |
| **8081f1ae** | 11-26 | feat(hid): add TakePadPresses so a pad press between two reads is kept | v0.12.0 | hid, keyboard_mouse_pad | short presses between polls kept | lost at pin (HYPOTHESIS by subject) | short key taps on keyboard pad | medium |
| **dd97ee1a**, **42e98412** | 11-27 | conflict mask for bindings; masks replace groups, shared bindings, FindConflicts | v0.13.0 | hid binding | conflicts between keybinds and UI keys | none at pin | relevant to F2/Fn hotkeys vs keyboard pad | hard |
| e6eb9e91 | 11-27 | let added dialogs claim exclusive input | v0.13.0 | ui | overlays can capture input | — | overlay/keyboard pad coexistence | — |
| **25de4457** | 12-02 | add hid.sdl.background_events to keep pads without focus (#711) | v0.13.0 | sdl3 driver | SDL background joystick events | — | pads keep working unfocused | easy |
| **c2ffbd0d** | 12-06 | add a setting for pad input while the window is not focused | v0.14.0 | hid input_system, aliases | `hid.background_input` replaces the SDL-specific setting | — | — | easy |
| **10f2325d** | 12-06 | keep the pointer position while the window is not focused | v0.14.0 | hid | mouse-to-stick | — | mnk_mouse | easy |
| **6899cb12** | 12-07 | let a modifier key alone be a key binding (#710) | v0.14.0 | hid | Shift/Ctrl alone bindable | not at pin | keybinds | easy |
| 67003f1e | 12-07 | select no input drivers in a tool run | v0.14.0 | hid | — | — | none | — |

HYPOTHESIS for BUG-006: upstream did not change the default (`mnk_mode` false) nor the merge semantics; it added focus gating and passthrough. A test of keyboard+pad coexistence on the pin remains necessary; migrating would move it onto entirely new code (`src/hid/*`), not fix the pin's.

---

## 3. (c) Platform — Linux, macOS/Apple Silicon, build, tests

### 3.1 Fault handling (repeat mechanism of BUG-007; arm64 macOS)

| Commit | Date | Subject | Tag | Files | Mechanism | At bd833a2 | Consequence | Backport |
|---|---|---|---|---|---|---|---|---|
| **1f2fabaf** | 10-01 | refactor(mmio)!: classify MMIO at recompile time and remove the runtime MMIO handler | v0.11.0 | `src/codegen/mmio_analysis.h`, `src/core/exception_handler_posix.cpp`, `src/core/mmio.cpp`, −`src/runtime/mmio_handler.cpp` (515 lines), `xmemory.cpp` | MMIO decided at codegen; unclaimed signal forwarded (`ForwardUnclaimed`) | pin: runtime MMIO handler decodes the faulting host instruction; unclaimed fault → plain `return` (loop) | ends the infinite re-execution; changes generated code for MMIO accesses; new manifest `mmio` key | hard (MMIO part), easy (forwarding part) |
| **506e6a41** | 10-01 | feat(core): report crashes from core for every kind of fault | v0.11.0 | `crash_report.h`, `crash_win.cpp`, `seh_posix.cpp`, `runtime.cpp`, `xmemory.cpp` (−93) | crash report | pin: AV callback logs "Unhandled guest access violation" | prints pc | medium |
| **b0b39a81** | 11-02 | feat(kernel): add TitleRuntime … | v0.11.0 | many | `GuestFault`, `DescribeCrashAddress` (guest addr, guest thread name) | — | the report BUG-007 lacks | hard (architecture) |
| **cc1856f9** | 10-09 | fix(platform): fix POSIX SEH scopes, suspend signals, alertable waits and mapped memory | v0.11.0 | 39 files | POSIX SEH emulation, suspend signals, mapped memory | defects present at pin (subject); exact list not itemised here | bears on POSIX thread suspension (cf. d48a36c already studied) and SEH | hard |
| **8b1933da** | 11-29 | fix(base): decode macOS faults from the exception state without reading a pc that cannot be fetched | v0.13.0 | `exception_handler_posix.cpp` | uses `__es.__esr/__far` on arm64 macOS; avoids reading an unfetchable pc | pin reads `*pc` to classify load/store on arm64 when no ESR | **LOT-06 critical**: on Apple Silicon the pin's classifier may fault inside the handler (instruction abort) | easy-medium (self-contained) |
| ded24d4d | 10-21 | stop reading the process map on page commits and write watch faults | v0.11.0 | core memory | perf of write-watch faults | /proc/self/maps parsing at pin | perf | medium |

### 3.2 Guest memory mapping, page size, MAP_FIXED

| Commit | Date | Subject | Tag | Mechanism | At bd833a2 (ESTABLISHED) | Consequence |
|---|---|---|---|---|---|---|
| **a2f7fc18** | 11-05 | keep the 0x1000 offset of the 0xE0000000 view on 4 KiB hosts | v0.11.0 | maps the physical offset in the view on 4K hosts | pin: `REX_PHYS_HOST_OFFSET(addr)` unconditionally adds 0x1000 in generated code (`pch_h.inja:128`) and `xmemory.h:43` | the pin's approach works on 16K pages already; dev makes it a build option |
| **10acc0da** | 11-07 | decide the 0xE0000000 offset from the host page size at build time | v0.11.0 | CMake `REX_PHYSICAL_OFFSET_IN_CODE` (ON for macOS arm64), runtime check of page size vs build | — | the generated pch now `#error`s without the define; generated code differs between Linux x86-64 and macOS arm64 (HYPOTHESIS: same generated tree cannot serve both hosts without the define) |
| **8757a9ad**, **1f03b900** | 11-06, 11-07 | read the access of every guest page in a larger host page; unprotect a watched host page by the access of every guest page in it | v0.11.0 | 4K guest pages inside 16K host pages | pin assumes one guest page per host page for protection decisions (subject) | **LOT-06**: write-watch (GPU texture invalidation) and protection on 16K hosts; also bears on spurious access violations on macOS |
| 29512765 | 11-29 | test(gpu): expect one whole page upload for a 4 KiB range on hosts with 16 KiB pages | v0.13.0 | test | — | — |
| **d95d9091** | 10-20 | refuse a misplaced fixed mapping on older Linux kernels | v0.11.0 | `AcceptFixedMapping`: if `MAP_FIXED_NOREPLACE` was ignored (kernel < 4.17) and mmap landed elsewhere, unmap and fail | pin `memory_posix.cpp:287-301` uses `MAP_FIXED_NOREPLACE` when defined, `MAP_FIXED` on macOS | Linux ≥ 4.17 unaffected (our kernel is 6.x); macOS path unchanged |
| dabe9043, 48846eeb, **c26ba914** | 10-10, 10-15, 12-01 | own ReX mapping per process; remove shm names left by dead processes; **unlink the shm name at creation on macOS** | v0.11.0/v0.13.0 | `shm_open` names (31-char limit on macOS hashed) | pin keeps named shm objects | stale `/dev/shm` objects after a crash (Linux) and name collisions (macOS) |
| b726cdd1 | 09-30 | remove the leftover JIT code, the save state code and the bump allocator | v0.11.0 | `MAP_JIT` remains for code mapping in both | — | JIT-less already at pin in practice |

### 3.3 Dynamic loading (compare with our patch 0011)

ESTABLISHED: upstream `DynamicLibrary::LoadNamed` (introduced in **20157132**, 11-01, v0.11.0; folder search in **cf76aa0a**, 11-11, v0.11.0; dev `src/base/library_name.cpp:27-70`) maps `name` → `lib<name>.so` / `lib<name>.dylib` / `<name>.dll`, searches **the folder of the rexbase library (dladdr) first, then the executable's folder**, and hands dlopen an **absolute path** (falling back to `<library folder>/<file>` if not found). `ModuleFileName` appends a build postfix (`d` Debug, `rd` RelWithDebInfo). Our 0011: exe folder only, refuses names with separators, no postfix. Same function name and the same "absolute path, no LD_LIBRARY_PATH" property; differences: library-folder precedence and the postfix (HYPOTHESIS: a Nix RelWithDebInfo build would look for `lib<name>rd.so`). **5bb891c7** (10-15, v0.11.0, "load recompiled DLLs by platform name, one module at a time", #421/#443/#454) is the upstream origin of the platform-name logic. 0011 would be dropped on migration; its five tests have no upstream counterpart.

### 3.4 Toolchain, CMake, packaging (Linux/Nix, macOS)

| Commit | Date | Subject | Tag | Consequence |
|---|---|---|---|---|
| 157be0e7, d41ae191 | 10-10, 10-15 | build with libc++; clock conversion trait on every libc++ | v0.11.0 | Apple clang/libc++ readiness (LOT-06) |
| **df45fc20**, **725e176e** | 10-10, 10-16 | build and run the SDK and its unit tests on macOS; build the POSIX core and tests on macOS | v0.11.0 | **first macOS buildability**; the pin was never built on macOS by upstream (HYPOTHESIS from subject) |
| **48ab1733** | 11-07 | require AppleClang 17 and default the macOS deployment target to 13.3 | v0.11.0 | LOT-06 toolchain floor |
| **64305994**, 5f06b92f, bb768224, 26f9a5cf, **8dc22742** | 11-07 … 12-05 | Vulkan/VMA/loader/MoltenVK from the Vulkan SDK; VMA component for mac; Vulkan loader in macOS package; install MoltenVK from target; select the MoltenVK dylib (#723) | v0.11.0…v0.13.1 | the MoltenVK path LOT-06 needs exists only after these |
| 4677f75c | 10-15 | use SIMDe for SIMD on every architecture | v0.11.0 | NEON via SIMDe for arm64 (pin: check `bd833a2` uses its own x86 intrinsics in places — HYPOTHESIS) |
| 37149d6a | 11-21 | order the host tick read against the tick sequence on ARM64 | v0.12.0 | arm64 memory-ordering fix in the clock (LOT-06) |
| 9185dbc9 | 12-03 | keep the caller's priority when it yields on macOS (#679) | v0.13.0 | macOS scheduling |
| 2b168be0 | 10-29 | preserve on-disk names in macOS file stats | v0.11.0 | case-insensitive APFS |
| **cf76aa0a** | 11-11 | build Linux packages against libstdc++ 13 and install libraries to lib | v0.11.0 | install layout changes (lib/), interacts with Nix derivation and patch 0011 |
| df21a403, **92a734bb** | 11-07, 12-05 | link with lld where the large code model is used; **medium code model on Linux x86-64** (#626) | v0.11.0, v0.14.0 | huge generated .so (our fifadllzf module); relocation overflow avoidance; Nix toolchain must provide lld |
| 5cc99173 | 11-15 | use the matching GCC install for Clang without a flag | v0.12.0 | Nix clang + libstdc++ selection |
| 9553afc1 | 10-09 | compile with warnings as errors and remove the MSVC only branches | v0.11.0 | our app code must compile warning-free under the SDK's flags (HYPOTHESIS, depends on whether flags propagate) |
| 4b3254da | 10-24 | ship SDL3 as a shared library | v0.11.0 | runtime lib list in Nix (`runtimeLibraries`) |
| a795de17, **1481965a** | 10-05, 10-16 | dashes in SDK binary names, GPU host API at runtime; rename SDK libraries, split Xenos module per host API | v0.11.0 | our `rexglue_setup_target(fifawc10 GPU_PLUGINS xenos)` and `librexgpu-xenos.so` names change |
| **351bc94d** | 11-11 | set a project up with find_package and rexglue_project | v0.11.0 | `include(generated/rexglue.cmake)` model replaced |
| 0cb09186, 61b0e51c, 917139a0, b891ff20, 2f5e28d7, ba3e2d87 | 10-23..12-07 | rebuild codegen output when inputs change; regenerate only when codegen changes it; no absolute paths in init; stop configure of a project including generated/rexglue.cmake; tests out of default target; install mtime | v0.11.0..v0.14.0 | build-system migration items |
| 1acd4d28 | 12-04 | disable Tracy crash handler on non-Windows (#720) | v0.13.0 | signal handler interplay on POSIX |
| 92d46161, 6e31745f, df6e7582, 1e492a8c, c9621efc | 11-05..12-03 | settings rename/aliases | v0.11.0..v0.13.0 | see §4 |

### 3.5 Test suite (the five expected Linux failures and F-042)

| Item | Commit | Date | Tag | ESTABLISHED |
|---|---|---|---|---|
| depfile backslash test ("Depfile escapes characters make treats as syntax", `tests/unit/codegen/output_stamp_test.cpp`) | **b9318cab** "test(codegen): fix backslash escaping in the depfile test" | 09-30 | v0.11.0 | 2-line test fix; test-only |
| four chrono tests (`from_sys then to_sys round-trips…`, `calendar recomposition…`, `calendar decomposition: NT epoch (1601-01-01)`, `calendar recomposition: known dates…`) | **420e9ecd** "fix(kernel): match XDK thread, mutant and file behavior and add stack guard pages and TLS" | 10-02 | v0.11.0 | `include/rex/chrono/chrono.h`: `NtSystemClock::to_sys` now returns `sys_time<100ns duration>` instead of casting to `system_clock::time_point` (ns on libstdc++, which overflows for 1601). **This is production code, not only a test**: any FILETIME→system_clock conversion before 1678 overflows at the pin (HYPOTHESIS: only reached with NT-epoch-like values). Tests moved to `tests/unit/base/chrono_test.cpp` |
| **F-042** race (`OpenExisting write-only handle writes at the requested offset`, shared `rexglue_filesystem_test_<counter>.bin`) | **ae240769** (09-30, v0.11.0) removes the counter-named file; **32d2c0c8** (10-02, v0.11.0) introduces per-case `TempFolder` with a `std::random_device` name (`tests/temp_folder.h:39-44`) | | v0.11.0 | test now `tests/unit/filesystem/host_file_test.cpp:99`; per-process random folder removes the cross-process collision (HYPOTHESIS: collision probability 2^-32 per pair). Backport: easy (test-only) but forbidden by Arbitrage 13 |
| test-suite timing assumptions | 7518a6ed, ce86f371, 796d9db6, b25227b5, d72a25d1, 4d1aff7f (TSan clean) | 11-18..12-11 | v0.12.0..dev | upstream removed wall-time assumptions — relevant to CI flakiness generally |

---

## 4. (d) API / breaking changes our app would have to follow

ESTABLISHED (symbol counts pin → dev in `include/ src/ resources/`): `class ReXApp` 1→0, `REX_DEFINE_APP` 6→0,
`REXCVAR_DEFINE_BOOL` 104→0, `REXCVAR_GET` 337→0, `HasNonDefaultValue` 11→0, `SetFlagByName` 15→0,
`RegisterSymbolicLink` 8→0, `REX_KERNEL_MEMORY` 107→0, `OnConfigurePaths/OnPreSetup/OnCreateDialogs` 5/5/6→0,
`LoadConfig` 6→2; kept: `REX_HOOK_RAW` 12→17, `REX_EXTERN` 9→12, `TranslateVirtual` 207→271,
`RegisterBind` 7→3, `AchievementNotificationDialog` 13→5, `GetSnapshotCounter` 18→4, `GetExecutableFolder` 6→12.
`VdSwapCount` and `frame_rate_limit` (our patch 0006) 0 at both pin-upstream and dev.

| Our usage (file) | Upstream change (commit, tag) | Migration action |
|---|---|---|
| `class Fifawc10App : public rex::ReXApp`, `REX_DEFINE_APP` (`fifawc10_app.h`, `main.cpp`) | **71851734** feat!: replace ReXApp with rex::App and TitleApp (v0.11.0); **8aea9e17** rexapp owns lifecycle; `REX_TITLE_APP(_MAIN)` (`include/rex/app/title_app.h:180,210`); 3fb2f3cb OnStop, 2e70d747 OnTitleUnload, 646ab239/6bcd7f05 rex::Init | rewrite the app class and main |
| `OnConfigurePaths(rex::PathConfig&)`, `game_data_root/user_data_root/cache_root` | settings `title.game_root`, `app.user_root`, `app.cache_root` (aliases `paths.*`); bare `game_data_root/user_data_root/cache_root` **retired** (`aliases.cpp:237` → ""), **df6e7582** (v0.13.0); command-line `--game_data_root` still mapped (`src/app/command_line.cpp:28`) | rewrite path setup; the launcher-written `fifawc10.toml` keys must be renamed |
| `rex::cvar::SetFlagByName("execute_unclipped_draw_vs_on_cpu")`, `"gpu_allow_invalid_fetch_constants"` | settings `gpu.xenos.execute_unclipped_draw_vs_on_cpu`, `gpu.xenos.allow_invalid_fetch_constants`; aliases exist only from `xenos.*` names, **not** from the bare/`gpu_` names we use | rename in code and in user configs |
| `REXCVAR_DEFINE_BOOL(show_fps …)` (`fps_overlay.cpp`) | `REX_SETTING` in a settings struct (**6bcd7f05**, **20157132**, **8ba401c0** thread model, **db6835d4**, **300b558a** save only changed settings, **c9621efc**) | rewrite |
| `rex::ui::RegisterBind("bind_fps_counter","F2",…)`, `ImGuiDrawer`, `AchievementNotificationDialog` override | UI module (**adcfb164**, 67d67343, e6eb9e91, 6a7c8436); binds `ui.bind.*` | rewrite overlay hooks |
| `runtime()->file_system()->RegisterSymbolicLink("fifadllzf.xex","game:\\fifadllzf.xex")` | filesystem rebuilt on layered mounts (**26545410**, **4b75f4ef**, 9b562519, 9bbd10c0); **4dd9c9c1** "find a recompiled module named through the game partition path" (v0.12.0) and patch 0002's purpose may be covered — HYPOTHESIS | re-evaluate patch 0002 and the symlink |
| `REX_KERNEL_MEMORY()->TranslateVirtual<…>` (`pc/fixes/*.cpp`) | **c680b3b6**/**13175cbc** checked guest memory, **26cd19ee** `REX_GUEST_PTR`/`REX_GUEST_LOAD` | rewrite two hook files |
| `rex::perf::GetSnapshotCounter(CounterId::kFrameTimeUs/kDrawCalls)` | **71a2d5c3** per-frame counter CSV (dev) | adapt |
| `rexglue_setup_target(fifawc10 GPU_PLUGINS xenos)`, `include(generated/rexglue.cmake)` | **351bc94d** `find_package` + `rexglue_project`; **0c497709** API floor/version 0.15.0 (dev; `find_package(rexglue 0.15.0 REQUIRED CONFIG)`); **1481965a**, **a795de17** library renames | rewrite `pc/CMakeLists.txt` |
| module system | **fcc64b31** `rex::Module` + `REX_SERVES/REX_NEEDS`, **47ca3c8d** order by needs, **7c22a5c4** `REX_AFTER_MODULE`, **a7ab7c5a** `REX_UI/REX_INPUT/REX_GRAPHICS/REX_AUDIO/REX_FILES`, **f490093f** recompiled code loaded through a module, **9cdb7979/a40b6280** reload above core (all dev, untagged) | the dev API is moving daily (12 commits on 12-11/12-12); a migration target **v0.14.0** would avoid the untagged module-system churn |
| `PPCImageConfig` | **d98cd270** renamed `kPPCImageConfig` (v0.11.0) | rename |

**Migration cost (HYPOTHESIS, from the above)**: patches 0003 and 0011 superseded; 0002 possibly superseded
(4dd9c9c1); 0005 (disc image root) superseded by **f24653ae**/**9b562519** "accept/mount a disc image as the
game" (v0.13.0/v0.14.0); 0009 (`71275d34`) and 0010 (`cf75b896`) are upstream commits already in v0.11.0;
0001, 0004, 0006, 0007, 0008 need re-porting onto a rewritten tree. App layer: full rewrite of ~250 lines
(`fifawc10_app.h`, `main.cpp`, `fps_overlay.cpp`, `perf_log.cpp`, two hook files, `CMakeLists.txt`) plus the
launcher's config keys. Codegen: full regeneration, TOML files unchanged in syntax.

---

## 5. Adjacent items outside (a)-(d) noticed while reading (for the kernel/xam reviewer)

| Commit | Date | Subject | Tag | ESTABLISHED at bd833a2 | Lead for |
|---|---|---|---|---|---|
| **a04d6fcf** | 11-17 | fix(kernel): keep the critical section lock count as a big endian word | v0.12.0 | `xboxkrnl_rtl.cpp:334` `int32_t lock_count` (host-endian) updated with `rex::thread::atomic_inc/dec/cas` in guest memory: the guest sees the value byte-swapped (−1 and 0 are endian-invariant, 1 becomes 0x01000000) | HYPOTHESIS: any title code that reads or `lwarx`/`stwcx.`es a CS lock count directly disagrees with the kernel's view; bears on H3/H8 (BUG-007) |
| **4c26323f** | 10-10 | fix(runtime): stop freeing guest APCs after they are delivered | v0.11.0 | `src/system/xthread.cpp:733-824` calls `SystemHeapFree(apc_ptr)` on delivered APCs whose kernel routine is not the dummy | HYPOTHESIS: freeing a title-owned KAPC through the system heap is a candidate for BUG-008 ("BaseHeap::Release failed because address is not a region start") and for a later use-after-free |
| c0070f84 | 10-09 | fix: use atomics for overlapped results, spinlock owners and GPU completion words | v0.11.0 | non-atomic host writes to guest words shared with guest code (subject) | memory ordering between host and guest (BUG-007 H3 family) |

---

## 6. Method and limits

- All "at bd833a2" facts come from `git show bd833a2:<path>` in the clone; all "dev" facts from `origin/development` (0e2b759a).
- Categories in the table (A codegen, B input, C platform/build/tests, D API) were assigned by a path/subject classifier, then the starred rows (`**`) were read individually. Rows marked `-` touch only GPU/kernel/XAM/APU/filesystem internals and docs. A starred row is read; an unstarred in-scope row was classified but not read line by line.
- I could not read the private generated tree, so §0.2 states a contradiction between two documents, not which one is right.
- Not done: building anything, running tests, reading every GPU/kernel commit (other reports cover them).

---

## 7. Exhaustive table — all 675 commits, grouped by first containing tag

Columns: `#` order in `git log --reverse`; `cat` = A/B/C/D or `-` (out of scope); `**` = read in detail (sections above); `files` = number of files touched.

### v0.11.0 (249 in scope / 334 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 1 | 646ab239 | 2026-09-28 | ACD | feat(core): add the module loader and load the Xenos GPU plugin through rex::Init | 44 |
| 2 | 6bcd7f05 | 2026-09-29 | ABCD ** | feat(core): add the cvar registry and register Config structs through rex::Init | 177 |
| 3 | 71851734 | 2026-09-30 | ABCD ** | feat!: replace ReXApp with rex::App and TitleApp and fix shutdown and relaunch | 224 |
| 4 | a027590e | 2026-09-30 | ABCD | refactor: merge the root and platform namespaces and rename the profiling macros | 183 |
| 5 | 70e34cc1 | 2026-09-30 | C | refactor(gpu): move the Xenos description into rex::xenos | 64 |
| 6 | 2a85be41 | 2026-09-30 | ACD | feat!: split rexcore.dll out of rexruntime | 107 |
| 7 | b726cdd1 | 2026-09-30 | CD ** | refactor!: remove the leftover JIT code, the save state code and the bump allocator | 51 |
| 8 | e8499c42 | 2026-09-30 | C | feat(core): add container descriptions, host file helpers and a flag enum trait | 25 |
| 9 | ae240769 | 2026-09-30 | ABCD ** | feat(filesystem)!: move the filesystem into rexfilesystem.dll and switch the kernel to it | 145 |
| 10 | bc4d43e6 | 2026-10-01 | C ** | feat(platform): add ranked mutexes with a debug lock order check and an interrupt mask | 6 |
| 11 | 2f54d4c0 | 2026-09-30 | C | feat(ui): add a console model with saved history, completion help and undocking | 18 |
| 12 | f1ac0c9d | 2026-09-30 | ABCD | feat(log)!: replace spdlog with the core logger | 232 |
| 13 | b9318cab | 2026-09-30 | AC ** | test(codegen): fix backslash escaping in the depfile test | 1 |
| 14 | 99745357 | 2026-09-30 | ACD | refactor(kernel)!: replace the crt layer with a shim registry and checked export tables | 100 |
| 15 | a07615e0 | 2026-10-01 | ABCD ** | refactor(kernel)!: replace the XObject classes with a handle table and KernelThread | 122 |
| 16 | b75ca552 | 2026-10-01 | ABCD | refactor(runtime)!: replace KernelState with runtime interfaces owned by Runtime | 296 |
| 17 | bd752001 | 2026-10-01 | AC | perf(runtime): speed up address translation and add MemoryView | 10 |
| 18 | 35291b43 | 2026-10-01 | C | refactor(audio): run the XMA decoder on a std::jthread | 5 |
| 19 | 1f2fabaf | 2026-10-01 | ACD ** | refactor(mmio)!: classify MMIO at recompile time and remove the runtime MMIO handler | 35 |
| 20 | d632b464 | 2026-10-01 | ACD | refactor(filesystem)!: parse XEX images in core and shrink XexModule | 21 |
| 21 | 506e6a41 | 2026-10-01 | CD ** | feat(core): report crashes from core for every kind of fault | 23 |
| 22 | ded3f1e7 | 2026-10-02 | ACD ** | feat(kernel): add DPC dispatch, Ke mutants, timers and interrupts | 65 |
| 23 | 23cf91e0 | 2026-10-02 | C | feat(memory): add a title memory budget and keep the XEX heap intact on load | 11 |
| 24 | 420e9ecd | 2026-10-02 | AC ** | fix(kernel): match XDK thread, mutant and file behavior and add stack guard pages and TLS | 76 |
| 25 | bc621846 | 2026-10-05 | C | fix(runtime): read content data file names within the 42 character field | 3 |
| 26 | b2363014 | 2026-10-04 | ABCD | refactor(core): return Result from lookups and use be_ aliases | 58 |
| 27 | 32d2c0c8 | 2026-10-02 | CD ** | fix(filesystem): match NT behavior for wildcards, rename, exclusive create and flush | 35 |
| 28 | b025c4a8 | 2026-10-02 | C | feat(xam): allocate XamAlloc and enumerator memory from a title workspace | 18 |
| 29 | a795de17 | 2026-10-05 | ABCD ** | build: use dashes in SDK binary names and pick the GPU host API at runtime | 97 |
| 30 | cdd4afb9 | 2026-10-03 | BC | refactor(gpu): split the register table and host code into separate modules | 463 |
| 31 | 772e7fd3 | 2026-10-03 | BC ** | refactor: move audio and input into the rex-apu and rex-hid modules | 134 |
| 32 | 83fe5039 | 2026-10-04 | C | feat(gpu): add a null GPU to the runtime and a null host path to rex-gpu-xenos | 22 |
| 33 | 104a7052 | 2026-10-06 | AC | refactor(core): export only marked symbols and rewrite the timer queue | 139 |
| 34 | 67d67343 | 2026-10-06 | ABC ** | refactor(ui): move the window and overlays into rex-ui-sdl3 and add key chords | 141 |
| 35 | 824c95dc | 2026-10-06 | C | refactor(core): replace utfcpp with a UTF codec in core | 12 |
| 36 | 5b679377 | 2026-10-07 | AC | refactor: replace fmt with std::format | 73 |
| 37 | d61deac4 | 2026-10-07 | ABCD | refactor: apply the clang-tidy modernize checks | 679 |
| 38 | 77bbb7d3 | 2026-10-07 | A | fix(ppc): shift vsl lanes by a runtime count on every architecture | 2 |
| 39 | 3bfd774c | 2026-10-08 | AC ** | fix(runtime): run host calls into recompiled code on the thread's own registers | 16 |
| 40 | 3ed27f37 | 2026-10-09 | C | fix(gpu): fix command processor and vsync threading, type 0 headers and Linux builds | 17 |
| 41 | 2666f951 | 2026-10-09 | AC | feat(runtime): stop guest threads on request and fix thread teardown order | 70 |
| 42 | 993e9dc1 | 2026-10-09 | C | test: report failed assertions on guest threads from the main thread | 24 |
| 43 | e64978c0 | 2026-10-09 | ABC | fix(core): initialize missing fields and compare RtlCompareStringN lengths | 59 |
| 44 | 5bcc0101 | 2026-10-09 | C | fix(xam): return the enumeration items that fit the buffer the title passes | 4 |
| 45 | cc1856f9 | 2026-10-09 | AC ** | fix(platform): fix POSIX SEH scopes, suspend signals, alertable waits and mapped memory | 39 |
| 46 | c0070f84 | 2026-10-09 | C ** | fix: use atomics for overlapped results, spinlock owners and GPU completion words | 13 |
| 47 | d2432795 | 2026-10-09 | - | fix(core): write BitStream data in big endian and include cstddef | 3 |
| 48 | 426f7a4d | 2026-10-09 | A | refactor: remove unused code, shader bytecode and vendored sources | 29 |
| 49 | 48eafbbc | 2026-10-09 | A | fix(ppc): read 64-bit export arguments as a whole | 7 |
| 50 | 0134d550 | 2026-10-09 | C | feat(kernel): format XAM dates and times from a filetime on POSIX | 2 |
| 51 | 5b5165b1 | 2026-10-09 | A | fix(codegen): compare generated register values as u64 | 1 |
| 52 | 9553afc1 | 2026-10-09 | ABC | build: compile with warnings as errors and remove the MSVC only branches | 112 |
| 53 | f03efd19 | 2026-10-09 | - | feat(gpu): dump translated SPIR-V when dump_shaders is set | 4 |
| 54 | 24f61a97 | 2026-10-09 | ABCD | docs: add the copyright block and Doxygen documentation to every file | 777 |
| 55 | 4c26323f | 2026-10-10 | A ** | fix(runtime): stop freeing guest APCs after they are delivered | 18 |
| 56 | 36624ca1 | 2026-10-09 | ABC ** | refactor: use rex types in place of std types | 435 |
| 57 | ae083216 | 2026-10-10 | C | fix(gpu): fix D3D12 pipeline threads, cache insertion and render target depth | 16 |
| 58 | fdbdc7f4 | 2026-10-10 | AC | fix: reject out of range file dispositions, socket arguments and language ids | 11 |
| 59 | 157be0e7 | 2026-10-10 | ABCD | fix(core): build with libc++ | 59 |
| 60 | 27042873 | 2026-10-10 | C | test(kernel): wait for thread CPU time to build up before checking kernel time | 1 |
| 61 | df45fc20 | 2026-10-10 | AC | fix: build and run the SDK and its unit tests on macOS | 19 |
| 62 | e007b1d6 | 2026-10-10 | AC ** | fix(ppc): read the ARM64 FPCR rounding mode back as the matching PowerPC mode | 3 |
| 63 | 336f6bdd | 2026-10-10 | - | fix(runtime): unlink the KTHREAD of a thread that fails to launch | 3 |
| 64 | 42df464f | 2026-10-10 | - | fix(core): keep scaled relative waits negative and carry microseconds into seconds | 2 |
| 65 | 973fe888 | 2026-10-10 | - | fix(kernel): treat the character as unsigned in RtlUpperChar and RtlLowerChar | 2 |
| 66 | ce403aa2 | 2026-10-09 | AC | fix(kernel): check socket address lengths and use network byte order | 9 |
| 67 | abd17e87 | 2026-10-10 | C | fix(kernel): handle an empty playlist in the XMP app | 4 |
| 68 | dabe9043 | 2026-10-10 | C ** | fix(runtime): give every process its own ReX memory mapping | 6 |
| 69 | 5e0f4e59 | 2026-10-10 | ACD | fix: stop assertions, logging and teardown from throwing and report main exceptions | 140 |
| 70 | d0a28f4e | 2026-10-10 | C | fix(ui): parse 64-bit cvars at full width in the settings overlay | 4 |
| 71 | 6134fe24 | 2026-10-10 | - | fix(runtime): register an achievement batch all or none and report a rejected batch | 4 |
| 72 | 5a5aec5b | 2026-10-10 | - | fix(filesystem): close only a content's own files and match its root by whole path part | 2 |
| 73 | 4bbe7ef0 | 2026-10-10 | AC | fix: handle every ignored result and failed object lookup | 92 |
| 74 | 72f6f986 | 2026-10-10 | ABCD | refactor: size enums to their range and make every conversion explicit | 465 |
| 75 | 878765e9 | 2026-10-11 | AB | refactor: check the size of every guest layout struct at compile time | 33 |
| 76 | bcb05fea | 2026-10-11 | C | fix(kernel): lay out the processor control block and object header like the kernel | 4 |
| 77 | 653e7172 | 2026-10-11 | ABCD | refactor: rename value builders, kernel object names and macros | 467 |
| 78 | 94eb89dc | 2026-10-11 | AC | refactor(kernel): make the kernel object functions methods of their objects | 68 |
| 79 | f80b0e80 | 2026-10-11 | AC | refactor(codegen): name the manifest module path key and test the manifest loader | 8 |
| 80 | f9d9d454 | 2026-10-11 | A | feat(rexglue): read init template overrides from a directory | 3 |
| 81 | 64107f2f | 2026-10-11 | C | fix(runtime): fix ELF and XMA includes and free the loaded module with its object | 6 |
| 82 | 1dca6c87 | 2026-10-13 | C | fix(kernel): fix socket lifetimes, select set sizes and overlapped WSA receives | 13 |
| 83 | aec25767 | 2026-10-13 | C | fix(kernel): fix memory reset, root directory and event lookups | 16 |
| 84 | 9dc907a2 | 2026-10-13 | C | fix(xam): report missing content and bound the XDBF reader | 13 |
| 85 | a50fa821 | 2026-10-10 | C | fix(runtime): report QueueUserAPC failures and deliver queued APCs at waits | 11 |
| 86 | a5925a1c | 2026-10-13 | - | fix(core): initialize, lock and scale the tick clock without overflow | 3 |
| 87 | 750d5597 | 2026-10-13 | AC | fix(codegen): decode VMX loads and stores and return a defined analysis before seal | 8 |
| 88 | a6494c30 | 2026-10-13 | AC | fix(rexglue): run the init module without the init only options | 3 |
| 89 | a39939a7 | 2026-10-13 | C | refactor(ui): order input listeners in InputListenerList | 6 |
| 90 | 4ac26c09 | 2026-10-14 | ABCD | refactor: rename methods, accessors, constants, enumerators and hiding parameters | 724 |
| 91 | 0d5178cc | 2026-10-14 | - | fix(gpu): write the SV_SampleIndex semantic for sample rate memexport pixel shaders | 1 |
| 92 | 8f838214 | 2026-10-15 | C | fix(gpu): bind the Vulkan tessellation system constants correctly | 6 |
| 93 | cf75b896 | 2026-10-15 | - | fix(gpu): request the shared memory range when a vertex fetch goes out of sync | 4 |
| 94 | 95f546eb | 2026-10-14 | AC | feat(ppc): compute the estimate instructions exactly and run hardware tested cases | 23 |
| 95 | 57b701b5 | 2026-10-14 | A | fix(codegen): match hardware in vupkd3d128 and fctiwz and run all assembly tests | 6 |
| 96 | 6de395a7 | 2026-10-14 | AC | feat(codegen): add vpkpx and match hardware rounding in vmaddfp and vnmsubfp | 11 |
| 97 | dc3b7351 | 2026-10-14 | AC | feat(codegen): add mtvscr and mfvscr, set VSCR saturation and fix vmsum results | 20 |
| 98 | 23a625ed | 2026-10-15 | A | fix(codegen): saturate out of range vpkd3d128 fields and fix vB reads | 6 |
| 99 | 95159d25 | 2026-10-15 | C | fix(core): wait on POSIX objects without polling | 3 |
| 100 | 0bc00770 | 2026-10-15 | - | fix(runtime): run timer completion APCs from the dispatch thread and the timer queue | 3 |
| 101 | ac825b74 | 2026-10-15 | - | fix(runtime): give each enumerator body its own handle | 4 |
| 102 | ab7f1903 | 2026-10-15 | - | fix(runtime): reuse a user module thunk for the same caller and ordinal | 6 |
| 103 | 95bd047f | 2026-10-15 | - | fix(kernel): set overlapped WSA status after its data and add getsockopt and setsockopt | 7 |
| 104 | 4756b076 | 2026-10-15 | - | fix(xam): fix enumerate results, empty profile settings and XMP playback | 7 |
| 105 | c68a0842 | 2026-10-15 | C | fix(kernel): document the XeKeys console sign and verification exports | 3 |
| 106 | 6ab36718 | 2026-10-15 | - | fix(kernel): report the device type of the volume under a content root | 5 |
| 107 | 4677f75c | 2026-10-15 | C ** | refactor(core): use SIMDe for SIMD on every architecture | 10 |
| 108 | c7395903 | 2026-10-15 | C | fix(runtime): unload a recompiled module with the key it was loaded with | 7 |
| 109 | 2d6cdeb5 | 2026-10-15 | A | fix: find the entry XEX through the guest file system and keep host path case in init | 4 |
| 110 | 5bb891c7 | 2026-10-15 | AC ** | fix: load recompiled DLLs by platform name, one module at a time | 10 |
| 111 | f52b398e | 2026-10-15 | C | fix(gpu): attach to RenderDoc only if loaded and build the paint pipeline once per format | 6 |
| 112 | f9c5f1ca | 2026-10-15 | C | fix(cmake): copy the SDK shared libraries next to a Linux host | 1 |
| 113 | 80c6aba8 | 2026-10-15 | AC | fix(codegen): fix AltiVec decoding, vpkd3d128 packing and fctiw NaN results | 28 |
| 114 | 11742bf4 | 2026-10-15 | AC ** | fix(codegen): stop block discovery at the entry of another known function | 7 |
| 115 | 0272e2ed | 2026-10-15 | A | feat(runtime): zero the PE header pages of a module after its headers are parsed | 6 |
| 116 | 66660e55 | 2026-10-15 | A ** | fix(runtime): start every thread with VSCR NJ set like the hardware | 2 |
| 117 | 48846eeb | 2026-10-15 | C ** | fix(memory): remove shared memory names left behind by dead processes | 5 |
| 118 | 5c81126d | 2026-10-15 | AC ** | refactor(codegen): decode instructions with the binutils table and select builders by opcode | 22 |
| 119 | f064ce31 | 2026-10-15 | C | build: point MSPACK_DIR at the real sources, not the symlink tree | 1 |
| 120 | d41ae191 | 2026-10-15 | C | fix(core): provide the clock conversion trait on every libc++ | 1 |
| 121 | 71275d34 | 2026-10-15 | - | fix(gpu): use fetch_constant_word_3 for the exponent bias | 1 |
| 122 | 11539bc1 | 2026-10-15 | C | fix(gpu): skip render targets for draws whose depth test never passes | 9 |
| 123 | 1f58bea5 | 2026-10-16 | AC | feat(kernel): use ExCrypt for the XeCrypt exports and remove the vendored crypto sources | 60 |
| 124 | 099fafcd | 2026-10-16 | AC | fix(runtime): resolve user module imports by ordinal and decode the XEX image in host memory | 25 |
| 125 | 35b5502f | 2026-10-16 | A | feat(rexglue): build host code as an object library and optimize recompiled code in Debug | 6 |
| 126 | 9ddbc331 | 2026-10-16 | - | fix(core): keep the shutdown request and exit code in one value | 2 |
| 127 | ff015262 | 2026-10-13 | AC | test: merge the unit test binaries and share the test helpers | 130 |
| 128 | 1481965a | 2026-10-16 | ABCD ** | refactor(build): rename SDK libraries and split the Xenos module per host API | 116 |
| 129 | 1ed1f08c | 2026-10-16 | A ** | fix(codegen): apply top level manifest keys to every binary and match DLL imports by name | 10 |
| 130 | d90212b6 | 2026-10-16 | - | fix(ui): keep each ImGui drawer on its own context | 2 |
| 131 | 725e176e | 2026-10-16 | AC | fix(build): build the POSIX core and the unit tests on macOS | 7 |
| 132 | 23e79f9d | 2026-10-16 | ABCD | refactor: reorganize the public headers by what they own | 527 |
| 133 | 1da9e1ea | 2026-10-16 | C | feat(kernel): implement NetDll_getsockname and fix the net tests | 8 |
| 134 | e8e2fa69 | 2026-10-16 | C | fix(build): install and stage the PDB beside each runtime DLL and module | 3 |
| 135 | 6f7c95e2 | 2026-10-16 | CD | fix(runtime): refuse modules from another SDK build and skip unloaded importers | 11 |
| 136 | 6141731b | 2026-10-17 | AC | fix: find host files, content and mounts without regard to case | 28 |
| 137 | 07b6be0d | 2026-10-17 | C | fix(core): hold timed waits to their deadline and round timeouts up to milliseconds | 9 |
| 138 | 2a3b4dda | 2026-10-17 | D | feat(app): declare command line actions with REX_CLI_ACTION | 7 |
| 139 | a86428b0 | 2026-10-17 | A ** | fix(codegen): register code that no function reaches and size import thunks by shape | 15 |
| 140 | 0cedc9b8 | 2026-10-17 | ABCD | refactor: reuse shared helpers instead of local copies | 103 |
| 141 | 1306322b | 2026-10-17 | C | refactor(kernel): name the guest page sizes and reuse the kernel list and hash helpers | 28 |
| 142 | 1937b7e3 | 2026-10-17 | - | fix(kernel): check NT path characters in one function | 4 |
| 143 | e20291e3 | 2026-10-17 | - | fix(kernel): copy the byte length and respect a zero capacity in Rtl string copies | 2 |
| 144 | d05d8c06 | 2026-10-17 | C | fix(core): keep round_up of 0 at 0 and add round_up_nonzero | 22 |
| 145 | c273dd85 | 2026-10-17 | C | feat(runtime): add GuestAllocator and the title guest pool | 10 |
| 146 | 3afb0458 | 2026-10-17 | A | fix(core): report failed host file writes and keep invalid UTF-8 and UTF-16 bytes | 9 |
| 147 | ddcb8c7f | 2026-10-17 | ABCD | refactor: rename the XMA packet, known function, interface and xcontent headers by contents | 192 |
| 148 | de18ddb2 | 2026-10-17 | C | build: split rexglue_helpers.cmake into target, module and metadata files | 7 |
| 149 | e9c1a0f6 | 2026-10-17 | A ** | fix(codegen): fix jump tables, noreturn calls, function ends and funclet saves | 31 |
| 150 | bd46ded3 | 2026-10-17 | A | fix(kernel): end the title on a bug check and reject bad NtCreateTimer types | 14 |
| 151 | c7265dea | 2026-10-17 | - | fix(xam): show the message box in XamShowMessageBoxUIEx and add the stats enumerator | 6 |
| 152 | b04dc4f5 | 2026-10-17 | - | fix(kernel): limit the printf digit buffers and format counted strings like the CRT | 2 |
| 153 | 223c8e8d | 2026-10-13 | AC ** | refactor(codegen): remove the late jump table pass and the unused scanners | 11 |
| 154 | 02c4cb5f | 2026-10-17 | - | fix(runtime): treat an empty wait as signaled and keep affinity inside the six hardware threads | 5 |
| 155 | a7d3aeb5 | 2026-10-17 | - | fix(runtime): reject a malformed ELF, a bad XDBF block and a fake XMA context | 12 |
| 156 | f11c36bd | 2026-10-18 | - | fix(kernel): ignore thread name exceptions of another type and cut unterminated names | 2 |
| 157 | fa6b73b3 | 2026-10-18 | A ** | feat(runtime): follow the PPC calling convention for host calls into recompiled code | 27 |
| 158 | 86af3211 | 2026-10-18 | - | fix(kernel): convert Rtl strings like the console and print unsigned 64-bit printf values | 5 |
| 159 | d7b6c784 | 2026-10-18 | ABC | build(cmake): format and lint the SDK CMake files and pin the tool versions | 50 |
| 160 | f0f3b54d | 2026-10-18 | - | fix: set every bit of the middle blocks in SetRange | 2 |
| 161 | 925a88da | 2026-10-18 | A | fix(ppc): align the vector mask and shift tables to 16 bytes | 2 |
| 162 | 3906b753 | 2026-10-19 | ABCD | docs: document the public declarations with Doxygen | 469 |
| 163 | efcd130d | 2026-10-18 | ABCD ** | refactor: use named casts and make moves and key reads noexcept | 96 |
| 164 | 6069ba19 | 2026-10-20 | AC ** | fix(ppc): limit the ARM64 flush mask to FZ | 2 |
| 165 | fa241bfc | 2026-10-19 | ABCD | refactor: rename misleading public names | 626 |
| 166 | 1c4989df | 2026-10-19 | C | fix(scripts): go up three folders in the Get-ReXRoot fallback | 1 |
| 167 | 30eaa073 | 2026-10-19 | C | fix(gpu): fix D3D12 bindless samplers, depth handling and tiled addresses | 12 |
| 168 | 4065df8a | 2026-10-19 | AC | fix(tests): fail when a manifest does not load | 4 |
| 169 | d95d9091 | 2026-10-20 | C ** | fix(core): refuse a misplaced fixed mapping on older Linux kernels | 4 |
| 170 | 0d1fd9d4 | 2026-10-20 | C | fix: read unaligned fields through memcpy and add the UBSan option | 8 |
| 171 | ded24d4d | 2026-10-21 | C | fix(core): stop reading the process map on page commits and write watch faults | 6 |
| 172 | e2fb9fd9 | 2026-10-17 | - | fix(kernel): fail the memory exports for an address outside every heap | 4 |
| 173 | 0c04449b | 2026-10-21 | AC | feat(ppc): add StackFrame and REX_DETOUR for hooks that run their original | 19 |
| 174 | 728d8285 | 2026-10-22 | AC | feat(codegen): declare mid asm hooks in C++ | 51 |
| 175 | c680b3b6 | 2026-10-22 | AC | feat(runtime): add checked guest memory access, be_ptr resolution and guest globals | 14 |
| 176 | 1dd00e9f | 2026-10-22 | C | feat(platform): add Relaunch, host path helpers and a higher open file limit | 21 |
| 177 | ab60c537 | 2026-10-23 | C | feat(dbg): add Tracy plots, zones, frame marks and memory profiling macros | 4 |
| 178 | 99343fed | 2026-10-23 | C | feat(string): add wide string and Shift-JIS conversions | 7 |
| 179 | 53bfe5d8 | 2026-10-23 | C | feat(kernel): add math and DebugPrint shims and fix the wide string shims | 10 |
| 180 | 8902706c | 2026-10-23 | BC ** | feat(hid): add input bindings, key capture and pad info | 34 |
| 181 | b123ebfb | 2026-10-23 | AC | feat(runtime): map the host language and add the missing languages | 20 |
| 182 | c322b287 | 2026-10-23 | - | feat(log): format log messages in rexcore and keep run numbers after a prune | 4 |
| 183 | 9817b33c | 2026-10-23 | AC | build(tests): precompile the common headers and compile shared sources once | 4 |
| 184 | 0cb09186 | 2026-10-23 | AC | build: rebuild codegen output when its inputs change | 10 |
| 185 | 5fb8cc3f | 2026-10-23 | C | fix(xam): publish an overlapped receive and its event together through one helper | 8 |
| 186 | 72a1790b | 2026-10-24 | AC | feat(init): write multi config presets and per configuration recomp options | 13 |
| 187 | e4cb7490 | 2026-10-22 | C | build: install runtime files and modules beside the executables | 24 |
| 188 | 84e0e45d | 2026-10-24 | AC ** | feat(codegen): warn about unknown and mistyped manifest keys | 12 |
| 189 | ac3bdd94 | 2026-10-24 | AC | fix(cli): reject bad init project names and report recompile-tests failures | 7 |
| 190 | 48bc75b5 | 2026-10-24 | BD | fix(modules): order the module requirements and disconnect a failed GPU module | 11 |
| 191 | 46f069e4 | 2026-10-23 | CD | feat(cvar): report reads of unregistered cvars and config values no cvar received | 9 |
| 192 | c2c9526d | 2026-10-23 | - | feat(core): share one unwind between App and rex::Shutdown and add IsTitleLaunched | 12 |
| 193 | bea77ed2 | 2026-10-24 | - | fix(kernel): accept the DOS device prefix and open a symbolic link whatever the attributes | 3 |
| 194 | 259dba8d | 2026-10-24 | A | fix(codegen): reject conflicting midasm hooks and accept the macro spellings | 6 |
| 195 | e0ff7508 | 2026-10-24 | - | fix(runtime): read the content license from the header of the package owner | 3 |
| 196 | ac2a4749 | 2026-10-24 | B | fix(hid): scale the stick deadzone against the axis range | 3 |
| 197 | 48b522c6 | 2026-10-24 | - | fix(core): escape control characters in saved config strings | 2 |
| 198 | 7bc6e128 | 2026-10-24 | - | fix(runtime): end the title heap range below the system range | 3 |
| 199 | a336aff0 | 2026-10-24 | A ** | refactor(codegen): remove the unused analysis settings and REX_MEMORY_SIZE | 12 |
| 200 | db68c546 | 2026-10-24 | BC | refactor(runtime): move the status types into xstatus.h | 87 |
| 201 | 86034772 | 2026-10-24 | AD | feat(cli): add --modules and enforce cvar types, locks and init only | 10 |
| 202 | 91986995 | 2026-10-23 | ABCD | docs: document the remaining public members with Doxygen | 78 |
| 203 | 088cf07f | 2026-10-24 | ABC | feat(memory): add the host allocator and allocation profiling | 42 |
| 204 | 6baed0ea | 2026-10-24 | C | fix(ui): read overlay input capture from atomics and request a Vulkan window | 16 |
| 205 | 9f9a7784 | 2026-10-24 | D | fix(filesystem): read game_mount_flags when the standard mounts are made | 5 |
| 206 | 9740cacf | 2026-10-24 | A ** | feat(codegen): choose fast or exact vector math per instruction | 12 |
| 207 | 4b3254da | 2026-10-24 | C | build(sdl): ship SDL3 as a shared library | 4 |
| 208 | ecf56926 | 2026-10-25 | - | perf: wait for work instead of spinning in the Xenos workers and the null GPU | 4 |
| 209 | d72a25d1 | 2026-10-24 | AC | test: remove wall time checks, CMake script tests and redundant unit tests | 66 |
| 210 | 98eb5e3a | 2026-10-25 | AC | build: clean up the SDK CMake files | 18 |
| 211 | 55dd9b0b | 2026-10-25 | AC ** | perf(codegen): forward stack stores, fuse vector stores and tail call functions | 36 |
| 212 | 66b73123 | 2026-10-25 | A | perf(ppc): read the thread state and detour frame from the context | 6 |
| 213 | 5b033656 | 2026-10-25 | - | perf(memory): read page protection without the heap lock | 2 |
| 214 | 4d1aff7f | 2026-10-25 | C | fix: run the unit tests clean under ThreadSanitizer | 8 |
| 215 | 0f56cc33 | 2026-10-25 | AC | fix(codegen): format the disassembled operands by their text length | 6 |
| 216 | 13d0b061 | 2026-10-26 | - | fix(core): clear the process runtime at Shutdown and exit nonzero on startup failure | 5 |
| 217 | 9c1f41fd | 2026-10-26 | C | fix(build): skip the missing tag warning for a source tree without git | 1 |
| 218 | 773e3455 | 2026-10-27 | C | fix(core): initialize the clock globals at setup | 3 |
| 219 | 2b168be0 | 2026-10-29 | AC | fix(fs): preserve on-disk names in macOS file stats | 1 |
| 220 | e8f302da | 2026-10-30 | A ** | fix(codegen): copy v14 to v31 through ctx around register sharing calls | 2 |
| 221 | 8c4f27e8 | 2026-10-31 | - | fix(kernel): print an unknown printf conversion character | 2 |
| 222 | 9e49fe73 | 2026-10-31 | - | fix(kernel): lower Latin 1 capitals in RtlLowerChar | 2 |
| 223 | d0de6950 | 2026-10-31 | - | fix(kernel): match the console in the virtual memory and image header exports | 5 |
| 224 | 8f52fbbc | 2026-10-31 | - | fix(kernel): pick the highest set affinity bit and round TLS slots like the console | 6 |
| 225 | 4c31c2e9 | 2026-10-31 | - | fix(kernel): match the console in Ke timers, events, mutants and semaphores | 9 |
| 226 | afe43133 | 2026-10-31 | - | fix(kernel): fail object type mismatches and test only bit 31 in XSUCCEEDED | 6 |
| 227 | 20157132 | 2026-11-01 | CD ** | feat(base): add rexbase with modules, settings, logging and the platform layer | 295 |
| 228 | 9c8a2162 | 2026-11-01 | AC | refactor(ppc): split the ppc headers and add kernel hooks | 60 |
| 229 | 13175cbc | 2026-11-01 | - | feat(memory): add checked guest memory and mapped pointers | 9 |
| 230 | 77b1a8c6 | 2026-11-01 | C | refactor(filesystem): build the file system as rexfilesystem | 61 |
| 231 | b0b39a81 | 2026-11-02 | AC ** | feat(kernel): add TitleRuntime and serve kernel objects through the object table | 328 |
| 232 | 5ae338c2 | 2026-11-02 | C | feat(xam): build XAM as the rexxam module and install content packages | 85 |
| 233 | d6f1ddbe | 2026-11-02 | BC ** | feat(hid): add the input system and its drivers | 77 |
| 234 | f80eb587 | 2026-11-02 | C | feat(apu): add the audio system and its driver | 24 |
| 235 | 71d87f88 | 2026-11-02 | C | feat(gpu): add the graphics system and the Xenos drivers | 244 |
| 236 | adcfb164 | 2026-11-03 | C | feat(ui): add the UI system and the SDL3 UI driver | 129 |
| 237 | 8aea9e17 | 2026-11-03 | CD ** | feat(app): own the process lifecycle in rexapp | 14 |
| 238 | 73175d1d | 2026-11-03 | AC | refactor(codegen): build the recompiler and tool on the module libraries | 205 |
| 239 | e5b48481 | 2026-11-03 | A ** | fix(codegen): mask mtmsrd to the EE and RI bits | 3 |
| 240 | 15e5db88 | 2026-11-04 | A | fix(ppc): evaluate the REX_STUB_RETURN value once | 1 |
| 241 | 5da3f0aa | 2026-11-04 | A ** | refactor(codegen): remove the data region scan and the data_region_threshold setting | 8 |
| 242 | 22023c3c | 2026-11-04 | ABCD | build: give every library a precompiled header and verify the public headers | 42 |
| 243 | ca1432fa | 2026-11-04 | C | fix(kernel): keep the shim strtok position per guest thread | 7 |
| 244 | 6da0681b | 2026-11-04 | ABC | refactor(log): write the log through spdlog and give each category its own macros | 201 |
| 245 | f1bba984 | 2026-11-05 | - | fix(kernel): make XAudioGetSpeakerConfig follow the host channel count | 4 |
| 246 | a795c933 | 2026-11-05 | - | fix(kernel): return the operation status from file reads and writes | 2 |
| 247 | cdfedde0 | 2026-11-05 | C | build: install module libraries beside the executables | 6 |
| 248 | 4d6a19d5 | 2026-11-05 | A | fix(kernel): flag the stub shims and warn on a shim with no function | 4 |
| 249 | 56cad34b | 2026-11-05 | - | fix(memory): check the physical range before clearing write watches | 4 |
| 250 | a2f7fc18 | 2026-11-05 | AC ** | fix(memory): keep the 0x1000 offset of the 0xE0000000 view on 4 KiB hosts | 7 |
| 251 | 8ef45f5b | 2026-11-05 | - | feat(kernel): read a GuestVector element through a memory view | 2 |
| 252 | f3ae610c | 2026-11-05 | C | feat(platform): set the priority of the current thread | 5 |
| 253 | 6e31745f | 2026-11-05 | D ** | feat(settings): accept the old flat setting names | 5 |
| 254 | aef9457d | 2026-11-05 | - | feat(ui): add table, nav and rounding slots to the style | 3 |
| 255 | 52a1c386 | 2026-11-05 | AC | refactor(ppc): hold VSCR in one register type | 10 |
| 256 | 8cc7c7b2 | 2026-11-05 | - | fix(kernel): give every open its own handle and follow OBJ_OPENIF | 26 |
| 257 | a24434a2 | 2026-11-04 | ABCD | refactor: rename misleading names in the public API | 505 |
| 258 | 89b2b2da | 2026-11-06 | - | fix(kernel): give file, IO completion, link and notify objects a guest body | 27 |
| 259 | 58db52c2 | 2026-11-06 | - | fix(kernel): implement ObReferenceObject | 2 |
| 260 | 83a2e8d2 | 2026-11-06 | AC | test: remove duplicate and restating tests and merge small test files | 67 |
| 261 | 049e565e | 2026-10-23 | C | docs(site): add the documentation site | 51 |
| 262 | 7b2864b7 | 2026-11-06 | - | fix(core): check callability before constructibility | 1 |
| 263 | 8757a9ad | 2026-11-06 | - ** | fix(memory): read the access of every guest page in a larger host page | 1 |
| 264 | 63d5923b | 2026-11-06 | C | test(kernel): read exported names from Mach-O libraries | 1 |
| 265 | ced53775 | 2026-11-06 | C | test(gpu): bound the frame limit from above | 1 |
| 266 | 465a970a | 2026-11-06 | C | test(kernel): shorten the pinned wait timeout | 1 |
| 267 | eaa16cf6 | 2026-11-06 | AC | test(ppc): capture operands only on a mismatch | 2 |
| 268 | 9c792bba | 2026-11-07 | AC | test(kernel): check FP masking against the masked state of each host | 2 |
| 269 | 1f03b900 | 2026-11-07 | - ** | fix(memory): unprotect a watched host page by the access of every guest page in it | 4 |
| 270 | 2904bf1c | 2026-11-07 | - | fix(kernel): read XEX header fields as guest addresses in XamGetExecutionId and the workspace size | 6 |
| 271 | 1a285b95 | 2026-11-07 | - | fix(kernel): give each NtCreate object a console guest body that a Ke initializer rewrites in place | 19 |
| 272 | cc6f243c | 2026-11-07 | - | fix(kernel): order mutant release, acquire and reinitialization under one lock | 3 |
| 273 | e3bdbaad | 2026-11-07 | - | fix(kernel): initialize the file object body the console sets on open, with its event signaled | 3 |
| 274 | 64305994 | 2026-11-07 | C ** | build: take Vulkan, VMA, the loader and MoltenVK from the Vulkan SDK | 15 |
| 275 | 5d9f974f | 2026-11-07 | C | ci: install the LunarG Vulkan SDK, use Visual Studio Clang and Ubuntu 24.04, run macOS by hand | 4 |
| 276 | 48ab1733 | 2026-11-07 | C ** | build: require AppleClang 17 and default the macOS deployment target to 13.3 | 1 |
| 277 | 9a64c739 | 2026-11-07 | AC | test: set the CMake minimum in the script mode tests | 7 |
| 278 | 5e5f7361 | 2026-11-07 | - | fix(kernel): stop a spinning host worker only on the CheckStop condition | 4 |
| 279 | b61e88cc | 2026-11-07 | - | fix(gpu): queue ring buffer setup without waiting for the command processor | 3 |
| 280 | 3821d8a9 | 2026-11-07 | - | fix(kernel): wake a suspended thread when a stop is requested | 3 |
| 281 | 34f99234 | 2026-11-07 | - | fix(memory): map file views through placeholders on Windows | 1 |
| 282 | 10acc0da | 2026-11-07 | AC ** | fix(memory): decide the 0xE0000000 offset from the host page size at build time | 11 |
| 283 | 2c55fd88 | 2026-11-07 | - | fix(kernel): match the CRT results of the secure copy and compare shims | 3 |
| 284 | 7e5a31e8 | 2026-11-07 | - | fix(kernel): raise the shim heap minimum to 4 MiB and correct the fill shim descriptions | 5 |
| 285 | 993bfb43 | 2026-11-07 | - | fix(xam): store and compare FILETIME with the high word first | 2 |
| 286 | 5b8f1e5a | 2026-11-07 | - | fix(xam): create one directory level and set the last error on failure | 2 |
| 287 | 90888a9b | 2026-11-07 | B ** | fix(xam): take keystrokes from any user and from the devices the flags select | 9 |
| 288 | 75f15af4 | 2026-11-07 | - | fix(base): release a failed placeholder with size zero | 1 |
| 289 | 3a03761c | 2026-11-07 | - | fix(filesystem): report a missing or non folder parent as kPathNotFound | 5 |
| 290 | ba6b0b78 | 2026-11-07 | - | fix(kernel): return the console statuses for a missing file, folder, device and link | 10 |
| 291 | 652e4bcf | 2026-11-07 | - | fix(kernel): report no more files after the first directory query | 3 |
| 292 | 41259246 | 2026-11-07 | - | fix(xam): let XamAlloc with flags 0 use the title workspace | 2 |
| 293 | f305a281 | 2026-11-07 | - | fix(xam): return the console HRESULTs from XamAlloc and make XamFree return void | 6 |
| 294 | 36088f11 | 2026-11-07 | - | feat(xam): add XamAllocEx with the heap and physical paths | 7 |
| 295 | f224515e | 2026-11-07 | C | build: replace o1heap with TLSF in GuestAllocator and the shim heap | 16 |
| 296 | e00a720f | 2026-11-07 | C | feat(kernel): serve the title workspace from a best fit range allocator | 11 |
| 297 | 60f6d145 | 2026-11-07 | BD | refactor(base): move NativeWindow, IOverlayRenderer, IUIThread and AppInfo into rexbase | 31 |
| 298 | 8dee4525 | 2026-11-07 | A | refactor(base): move the path helpers into rex::string | 20 |
| 299 | 2d147ee7 | 2026-11-07 | - | refactor(kernel): forward declare the filesystem types in module.h and file_object.h | 11 |
| 300 | e15f4d2b | 2026-11-07 | BC | refactor(base): move the input key vocabulary into rexbase as rex::VirtualKey and friends | 46 |
| 301 | 8cae2f33 | 2026-11-07 | ACD | refactor(xbdm): serve the XBDM export bodies from the rexxbdm module | 31 |
| 302 | 1308505a | 2026-11-07 | C | refactor(kernel): keep TitleState, StateOf and Dispatcher out of the rexkernel exports | 8 |
| 303 | 21421dcc | 2026-11-07 | - | refactor(kernel): serve the five per title interfaces from the kernel module | 8 |
| 304 | b5a50d4c | 2026-11-07 | C | refactor(xam): take the five per title interfaces from the app factory | 11 |
| 305 | 982708bc | 2026-11-07 | AC | build: group the IDE target folders and create the header set targets only on request | 7 |
| 306 | 7147dd4b | 2026-11-07 | C | ci: build macOS on release tags and leave it out of the nightly | 3 |
| 307 | d255a8ea | 2026-11-07 | C | ci: install VMA and LLVM 20 for the Windows builds | 1 |
| 308 | df21a403 | 2026-11-07 | C ** | build: link with lld where the large code model is used | 3 |
| 309 | 9bb9bd36 | 2026-11-07 | C | ci: run the format and clang-tidy checks on a pull request by hand | 6 |
| 310 | 2fe071ce | 2026-11-07 | - | fix(kernel): log the processor core count warning once | 1 |
| 311 | 02b11a83 | 2026-11-08 | C | ci: update the GitHub actions to their current releases | 4 |
| 312 | 327130a7 | 2026-11-08 | - | docs: shorten the README and link the docs site | 1 |
| 313 | 39657701 | 2026-11-08 | - | docs(site): serve the docs at docs.rexglue.com | 1 |
| 314 | 718b81c1 | 2026-11-08 | C | scripts: run clang-tidy 22 through one script on every platform | 7 |
| 315 | e0e6ed05 | 2026-11-08 | B | refactor(hid): make the pad device id a strong integer type | 9 |
| 316 | 9e444390 | 2026-11-08 | - | refactor(filesystem): initialize every field of a mount entry at the call | 11 |
| 317 | baa260ed | 2026-11-08 | A | fix: make the static registrations non throwing | 15 |
| 318 | d98cd270 | 2026-11-08 | AD ** | refactor(codegen): rename the image config the title defines to kPPCImageConfig | 11 |
| 319 | 6dfce758 | 2026-11-08 | - | fix: stop the UI system without posting work to itself | 2 |
| 320 | 85e607f3 | 2026-11-08 | ABCD | fix: clear the clang-tidy findings | 107 |
| 321 | b81ec517 | 2026-11-08 | - | docs(site): move the contributing guide to the docs site | 24 |
| 322 | 2d51d257 | 2026-11-08 | C | ci: run the unit tests in the pull request checks and leave them out of the release builds | 3 |
| 323 | 9caee348 | 2026-11-09 | - | fix(ui): restore the calling thread's windows before the message box returns | 1 |
| 324 | a5341fda | 2026-11-09 | D | fix(settings): skip the change calls when a write keeps the value | 2 |
| 325 | 0b78fa33 | 2026-11-09 | C | fix(build): install shared libraries beside the executables on every platform | 2 |
| 326 | 59403716 | 2026-11-11 | - | docs: graine name change | 1 |
| 327 | cf76aa0a | 2026-11-11 | C ** | fix(build): build the Linux packages against libstdc++ 13 and install libraries to lib | 22 |
| 328 | 351bc94d | 2026-11-11 | ACD ** | build: set a project up with find_package and rexglue_project | 32 |
| 329 | c9f19382 | 2026-11-10 | A ** | fix(codegen): saturate fctid and fctidz at exactly 2^63 | 3 |
| 330 | 02a002f8 | 2026-11-10 | A ** | fix(codegen): set CA from the sign when srad and sraw shift out every bit | 3 |
| 331 | ab61f2e6 | 2026-11-10 | A ** | fix(codegen): set both vcmpbfp bounds bits for NaN and keep CR6 bit 0 clear | 2 |
| 332 | 6757b29b | 2026-11-14 | BCD | fix(base): load modules on their interface versions and raise the interfaces that changed | 24 |
| 333 | c5dc398d | 2026-11-14 | D | fix(app): end startup when a restart was requested before the drivers load | 4 |
| 334 | a3e1d826 | 2026-11-14 | D | fix(app): open the log file before startup ends on a restart request | 4 |

### v0.12.0 (54 in scope / 100 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 335 | 5f06b92f | 2026-11-14 | C | fix: add Vulkan VMA component for mac | 1 |
| 336 | 41adf70f | 2026-11-14 | C | test: keep SDL asserts from waiting on a dialog in the unit tests | 1 |
| 337 | f910cc2a | 2026-11-14 | - | fix(base): read the uncaught exception in the terminate handler without copying it | 5 |
| 338 | 61b0e51c | 2026-11-15 | AC | fix(cmake): regenerate a project's build only when codegen changes it | 6 |
| 339 | 917139a0 | 2026-11-15 | AC | fix(cmake): remove absolute paths from project init and register the installed SDK on every install | 23 |
| 340 | 03a76996 | 2026-11-15 | D | perf(base): resolve an interface only from the modules that list it | 5 |
| 341 | b891ff20 | 2026-11-15 | C | fix(cmake): stop the configure of a project that includes generated/rexglue.cmake | 4 |
| 342 | 2f5e28d7 | 2026-11-15 | C | build: exclude the unit tests from the default target and install | 5 |
| 343 | 6ab8d392 | 2026-11-15 | C ** | build: keep two settings for generated code and remove the per configuration ones | 3 |
| 344 | de7bcc04 | 2026-11-13 | C | build: pin the Vulkan headers and VMA as submodules | 10 |
| 345 | 5cc99173 | 2026-11-15 | C | build: use the matching GCC install for Clang without a flag | 4 |
| 346 | 92d46161 | 2026-11-15 | BD | refactor(base): rename SettingLife to SettingMode | 32 |
| 347 | 115171b4 | 2026-11-15 | ABC | docs: update docs for consistency across site and code | 47 |
| 348 | 93f853af | 2026-11-18 | - | fix(kernel): wait for every host thread before teardown frees guest memory | 8 |
| 349 | 4c29f92b | 2026-11-18 | C | fix(kernel): count title heap and pool pages against the title memory cap | 22 |
| 350 | 7c41a3c6 | 2026-11-16 | - | perf(base): count host allocations in per thread shards | 3 |
| 351 | ce511b35 | 2026-11-16 | AC | perf(base): warn once per stub site and format stub values only when logged | 7 |
| 352 | f28c65b4 | 2026-11-16 | - | perf(base): read the log level of a category inline | 4 |
| 353 | 00e5914a | 2026-11-16 | - | perf(base): read the guest clock scalar and frequency without the tick lock | 2 |
| 354 | 63c38c45 | 2026-11-16 | C | perf(base): compile ranked mutex rank calls out of release builds | 6 |
| 355 | c3b6e08c | 2026-11-17 | - | perf(base): read the guest tick count without the tick lock | 2 |
| 356 | 0dde5ed8 | 2026-11-17 | - | fix(base): log and count when the high resolution sleep timer fails | 3 |
| 357 | 769f8e9b | 2026-11-18 | AC | docs: add the third party licenses, install them, and distribute the rexglue tool under GPL 2.0 or later | 23 |
| 358 | a04d6fcf | 2026-11-17 | - ** | fix(kernel): keep the critical section lock count as a big endian word | 2 |
| 359 | a6fe8991 | 2026-11-17 | C | perf(kernel): resolve a registered kernel object without the identity lock | 9 |
| 360 | 65e491d8 | 2026-11-17 | C | perf(kernel): sample the thread kernel time once per millisecond | 6 |
| 361 | 67c435a1 | 2026-11-17 | C | perf(kernel): skip the DPC lock when the queue is empty | 5 |
| 362 | f043bab4 | 2026-11-17 | C | perf(kernel): return from DbgPrint before formatting when Dev is off | 3 |
| 363 | 8ba401c0 | 2026-11-18 | BD | fix(settings): give settings a thread model with batches, group watches and a fair change call | 26 |
| 364 | 0d647d38 | 2026-11-17 | D | perf(settings): take the watch list of a setting without copying it and call the first round without the queue | 2 |
| 365 | db6835d4 | 2026-11-18 | BD | fix(settings): call OnChange only after a change and return the current value, and call Bind at subscribe and after each change | 12 |
| 366 | b25227b5 | 2026-11-18 | C | fix(test): fix races and wrong expectations in the gpu ring, logger and clock tests | 3 |
| 367 | d7b0f77e | 2026-11-18 | C | test: time the benchmarks with resolved exports, shared threads and harness baselines | 17 |
| 368 | 29cdfce6 | 2026-11-18 | D | fix(app): load UI and audio drivers only when the program requires them | 17 |
| 369 | 1a8d4199 | 2026-11-18 | C | perf(kernel): hand a contended critical section to a spinning waiter | 8 |
| 370 | ccc231e9 | 2026-11-18 | - | perf(kernel): stop the critical section spin once waiters exist | 1 |
| 371 | 5762dc15 | 2026-11-20 | C | test: prove the wait benchmarks ran their case | 2 |
| 372 | b4dde823 | 2026-11-20 | C | perf(gpu): read dump_shaders only for an unanalyzed shader | 4 |
| 373 | e3ad982a | 2026-11-20 | - | perf(gpu): request a single shared memory range without a vector | 3 |
| 374 | 439979c8 | 2026-11-20 | D | refactor(settings): remove the unused group and list OnChange forms | 3 |
| 375 | 8a87d406 | 2026-11-20 | D | refactor(settings): return nothing from OnChange | 4 |
| 376 | 5a203230 | 2026-11-20 | D | refactor(settings): remove the unused watch thread deadlock detection | 3 |
| 377 | 73951e9a | 2026-11-20 | D | refactor(settings): queue pending changes in one list | 5 |
| 378 | 14934663 | 2026-11-20 | - | perf(base): read the guest tick count without a shared write | 2 |
| 379 | dbe1dfdd | 2026-11-21 | C | build(tests): build the alloc test module with unit_tests | 1 |
| 380 | 37149d6a | 2026-11-21 | C ** | fix(base): order the host tick read against the tick sequence on ARM64 | 1 |
| 381 | 52f7f5b7 | 2026-11-21 | C | build(tests): add the rextest_check_all and rextest_benchmark_all targets | 16 |
| 382 | 7a60e45c | 2026-11-21 | - | fix(kernel): end the thread from its own fiber when a created fiber deletes itself | 2 |
| 383 | 0c304f32 | 2026-11-21 | A ** | fix(codegen): keep r0, r11 and r12 in the context across a call to a register-sharing function | 3 |
| 384 | 6937495b | 2026-11-21 | C | fix(base): keep the calling thread's current fiber when another thread's fiber is destroyed | 3 |
| 385 | 56bebb0e | 2026-11-21 | - | fix(base): clamp the NT to steady clock conversion so early due times cannot overflow | 2 |
| 386 | d6315951 | 2026-11-21 | - | fix(kernel): log an exception RtlRaiseException does not handle | 2 |
| 387 | 7171f7bc | 2026-11-21 | - | fix(kernel): give XAM a title workspace that follows the current heap | 3 |
| 388 | ab7ed503 | 2026-11-21 | - | fix(xam): write the address in XNetXnAddrToInAddr | 2 |
| 389 | c901aa7f | 2026-11-21 | A | feat(codegen): implement the vmaxuw instruction | 4 |
| 390 | 32195385 | 2026-11-21 | A ** | fix(codegen): find and name every copy of the millicode helpers | 2 |
| 391 | f05a1259 | 2026-11-21 | - | fix(gpu): blend stacked texture layers from the first layer in the Vulkan translator | 1 |
| 392 | 7226fa5f | 2026-11-21 | - | fix(gpu): discard by the source stencil in Vulkan stencil bit transfers | 1 |
| 393 | 065a62e0 | 2026-11-21 | - | fix(ui): log pointer mode changes at debug level and name the mode | 1 |
| 394 | d8a93be7 | 2026-11-21 | A ** | fix(ppc): start every context with a masked floating point control word | 2 |
| 395 | cdc0d042 | 2026-11-21 | - | fix(gpu): flush shader storage without waiting for another write | 2 |
| 396 | bc845798 | 2026-11-21 | - | fix(gpu): publish the read pointer as soon as its write back is enabled | 2 |
| 397 | 36cd208e | 2026-11-21 | - | fix(gpu): keep a texture outdated when the CPU writes it before it is watched | 4 |
| 398 | 0ea9f3b8 | 2026-11-21 | - | fix(gpu): wait for Vulkan submission fences in chunks | 1 |
| 399 | 5ac3d9f1 | 2026-11-21 | - | fix(ui): apply numeric settings when editing ends in the settings overlay | 1 |
| 400 | 44b7fdc5 | 2026-11-22 | C | ci: install LLVM 22.1.8 for the Windows build | 1 |
| 401 | 033a8d8d | 2026-11-24 | - | docs: Xenos Helpers | 2 |
| 402 | a459c0f3 | 2026-11-24 | - | docs: CONTRIBUTING.md | 1 |
| 403 | 5b8e119e | 2026-11-22 | - | fix(kernel): keep the raw physical view writable when an alias page is protected | 2 |
| 404 | d9574f1d | 2026-11-22 | A | fix(codegen): count a vector operand as the destination slot in register effects | 2 |
| 405 | 5dc65e71 | 2026-11-25 | C | chore: add Graine as code owner of docs | 1 |
| 406 | f816a457 | 2026-11-25 | - | fix(xam): fail a receive on an unbound datagram socket with WSAEINVAL | 3 |
| 407 | e0add812 | 2026-11-25 | - | fix(xam): remap a bind to a privileged port to the port 10000 above it | 2 |
| 408 | 4dd9c9c1 | 2026-11-25 | - | fix(kernel): find a recompiled module named through the game partition path | 3 |
| 409 | d0f5fccd | 2026-11-25 | - | fix(gpu): estimate the extent of unclipped draws on the CPU by default | 2 |
| 410 | b5c771f9 | 2026-11-25 | - | fix(kernel): succeed when a title signs or verifies with the console key | 2 |
| 411 | d8dbcd56 | 2026-11-25 | A ** | fix(codegen): clear the 128-byte cache line on a plain dcbz | 2 |
| 412 | cc04cca2 | 2026-11-25 | A ** | fix(codegen): treat a thunk that only branches to setjmp or longjmp as that function | 4 |
| 413 | 55ef3ecc | 2026-11-25 | AC ** | feat(codegen): place a binary's function table with function_table_base | 21 |
| 414 | 1c62f2c9 | 2026-11-25 | - | feat(apu): add apu.force_stereo to fold to stereo in the SDK | 5 |
| 415 | 6384603d | 2026-11-25 | B ** | fix(hid): return the pad state from the poll a read makes | 2 |
| 416 | 3755349d | 2026-11-26 | - | fix(filesystem): keep a host file's size current after a write | 3 |
| 417 | 55b0e8cc | 2026-11-26 | - | fix(gpu): end a D3D12 submission without waiting for async pipeline creation | 2 |
| 418 | e1d16b60 | 2026-11-25 | - | fix(gpu): return the border color for stacked texture layers outside the stack | 3 |
| 419 | 8081f1ae | 2026-11-26 | B ** | feat(hid): add TakePadPresses so a pad press between two reads is kept | 12 |
| 420 | 52b37d0c | 2026-11-26 | - | fix(gpu): present without blocking the GPU queue when vsync is on | 4 |
| 421 | 62b2c3f9 | 2026-11-26 | - | feat(gpu): add gpu.vblank_rate to set the guest vblank rate | 6 |
| 422 | 902c0a44 | 2026-11-26 | - | fix(gpu): start a new Vulkan pass for a draw after an ownership transfer | 2 |
| 423 | c1e1eb3c | 2026-11-26 | - | fix(gpu): draw tessellated triangle strips and fans as lists | 3 |
| 424 | ec17bbf5 | 2026-11-26 | - | fix(ui): update the window state before listeners see the event | 3 |
| 425 | f4ed3d73 | 2026-11-26 | - | fix(apu): ignore an XMA loop end inside the packet header | 3 |
| 426 | b0e4e2e7 | 2026-11-26 | - | feat(gpu): add gpu.xenos.present_aspect to present at another aspect ratio | 8 |
| 427 | a7cae756 | 2026-11-26 | C | fix(base): keep POSIX wakeups from a signal and wait or a pulse | 2 |
| 428 | 36ec388c | 2026-11-26 | AC | feat(codegen): warn about functions that read non volatile registers their caller set | 13 |
| 429 | 5732df8b | 2026-11-26 | A | perf(codegen): index pending functions and absorbed gap fills by address | 5 |
| 430 | eae80aa3 | 2026-11-26 | A | perf(codegen): generate function bodies on several threads with a codegen --threads option | 10 |
| 431 | dd16b5f4 | 2026-11-27 | - | fix(kernel): return pending for asynchronous unbuffered file reads and writes | 9 |
| 432 | 47bf20b8 | 2026-11-27 | ACD | feat(kernel): log title debug text as whole lines through a public debug output | 36 |
| 433 | 8e53fff3 | 2026-11-27 | - | fix(kernel): continue the format string after a %n conversion | 3 |
| 434 | 80d48f47 | 2026-11-27 | - | fix(xam): convert resource locator names to host byte order | 2 |

### v0.13.0 (59 in scope / 104 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 435 | 18e45819 | 2026-11-27 | - | fix(gpu): wait for Vulkan presents before reusing a present semaphore or retiring a swapchain | 3 |
| 436 | e6eb9e91 | 2026-11-27 | B ** | feat(ui): let added dialogs claim exclusive input and add IsExclusiveInputActive | 11 |
| 437 | df6e7582 | 2026-11-27 | D ** | feat(settings): retire the old flat setting names of earlier SDKs | 2 |
| 438 | e551f930 | 2026-11-27 | D | feat(app): add GetCommandLine for the named command line values | 4 |
| 439 | dd97ee1a | 2026-11-27 | B ** | feat(hid): add a conflict mask to bindings | 5 |
| 440 | a08738e0 | 2026-11-27 | D | feat(settings): add a typed Set at a named layer | 3 |
| 441 | cdc279be | 2026-11-27 | A | feat(logging): add REXLOG_CAT_FIRST and WARN_FIRST to log the first hits of a site | 8 |
| 442 | 4b37110b | 2026-11-27 | C | feat(perf): add REX_PROFILE_PLOT_CONFIG to set a plot's format | 2 |
| 443 | f355a700 | 2026-11-27 | C | feat(platform): add GetPreferredLocales for the host locales without the UI driver | 23 |
| 444 | 41816f9e | 2026-11-27 | - | feat(xam): add GetLanguageForLocales with the languages a title accepts | 4 |
| 445 | 90f30894 | 2026-11-27 | D | fix(settings): check Allowed for every setting type | 4 |
| 446 | 42e98412 | 2026-11-27 | B ** | feat(hid): let conflict masks replace groups, add shared bindings and FindConflicts | 7 |
| 447 | a50ef05d | 2026-11-27 | - | fix(ui): show the allowed values of every setting type as a list in the settings overlay | 2 |
| 448 | a5594805 | 2026-11-27 | D | fix(app): warn on a refused or unknown setting and keep the earlier value | 17 |
| 449 | 20341d0e | 2026-11-27 | C | build(cmake): bump the SDK version to 0.13.0 | 3 |
| 450 | a1374fdf | 2026-11-27 | - | feat(kernel): add GetTitleExitReasonName for a lowercase name of each exit reason | 3 |
| 451 | 3fb2f3cb | 2026-11-28 | D | feat(app): let a title app override OnStop | 2 |
| 452 | 33b6c1c2 | 2026-11-22 | - | perf(gpu): write type 0 packets as a register range | 2 |
| 453 | f24653ae | 2026-11-22 | - | feat(filesystem): accept a disc image as the game root | 12 |
| 454 | 530adab3 | 2026-11-27 | - | fix(gpu): log an invalid texture fetch constant once, not per draw | 1 |
| 455 | eb30785c | 2026-11-28 | - | fix(xam): return the console language from XamGetLanguage | 4 |
| 456 | 1ee45303 | 2026-11-28 | - | fix(filesystem): run the whole delta list of a XEX header patch | 2 |
| 457 | b9211fe9 | 2026-11-28 | - | fix(gpu): unwatch a destroyed texture under the watch lock | 4 |
| 458 | 6661ef6b | 2026-11-28 | - | fix(gpu): give back faces their own stencil reference on D3D12 | 6 |
| 459 | 61f35e11 | 2026-11-14 | - | fix(base): check a pointer in the host allocator before freeing it in every build | 4 |
| 460 | e118973d | 2026-11-28 | D | refactor(base): find an interface only in the modules that list it | 12 |
| 461 | c71abdf2 | 2026-11-28 | C | refactor(kernel): fold the workspace range bookkeeping into WorkspaceHeap | 8 |
| 462 | c472de8b | 2026-11-28 | - | feat(gpu): let a backend act during a WAIT_REG_MEM memory wait | 2 |
| 463 | 9084ef28 | 2026-11-28 | C | test(kernel): add a heap lock cost benchmark | 2 |
| 464 | dda5fb10 | 2026-11-28 | C | feat(base): report logging while a leaf lock is held | 14 |
| 465 | 1660e618 | 2026-11-28 | - | refactor(kernel): log the critical section spin bound at trace level | 1 |
| 466 | 1e492a8c | 2026-11-28 | - | fix(base): resolve old names in the settings registry Find | 2 |
| 467 | 16a6ef49 | 2026-11-28 | C | test: print SDK log lines only for a failing test | 3 |
| 468 | 9a57a89a | 2026-11-28 | AC | fix(rexglue): show SDK log lines at warn and above by default | 6 |
| 469 | 0f0a5332 | 2026-11-28 | - | fix(xam): install content without holding the leaf lock | 4 |
| 470 | 81e184c1 | 2026-11-28 | B | fix: use the error code overloads of std::filesystem | 17 |
| 471 | ff0d0b20 | 2026-11-28 | - | fix(gpu): exempt vkQueueWaitIdle from the member naming check | 1 |
| 472 | c627174f | 2026-11-28 | BD | perf(base): cache REX_INTERFACE lookups per interface | 12 |
| 473 | 6a7c8436 | 2026-11-28 | C | feat(ui): show messages through the platform box when there is no window | 15 |
| 474 | b8066d5d | 2026-11-28 | - | feat(base): add rex::EnumSet for sets of index enum values | 2 |
| 475 | f12617ca | 2026-11-28 | - | refactor(base): size the EnumSet mask from numeric_limits | 1 |
| 476 | f160828d | 2026-11-28 | B | refactor(hid): use rex::EnumSet for pad button masks | 8 |
| 477 | bb768224 | 2026-11-29 | C | fix(build): include the Vulkan loader in the macOS package | 1 |
| 478 | 26f9a5cf | 2026-11-29 | C | fix(build): install MoltenVK from its target file on macOS | 1 |
| 479 | fa2aff15 | 2026-11-30 | C | test(kernel): benchmark a zero delay at the normal and below normal guest priorities | 2 |
| 480 | a114a9b6 | 2026-11-30 | C | fix(kernel): yield on a zero delay at normal guest priority instead of sleeping on POSIX hosts | 2 |
| 481 | 1266bae5 | 2026-11-29 | - | fix(kernel): keep all 64 bits of the NtRemoveIoCompletion timeout | 2 |
| 482 | 87460994 | 2026-11-29 | C | test(kernel): benchmark acquiring and releasing a guest read/write lock | 2 |
| 483 | a22bd975 | 2026-11-29 | - | fix(kernel): wake a waiting writer when the exclusive owner releases a read/write lock | 2 |
| 484 | 5cc6653e | 2026-11-29 | D | fix(settings): return the settings of unregistered owners to their defaults when a session ends | 5 |
| 485 | 7497716c | 2026-11-29 | A | fix(codegen): put the title paths back when a tool runtime ends or its open fails | 3 |
| 486 | ac97fd3b | 2026-11-29 | C | test(kernel): benchmark querying the protection and state of guest pages | 2 |
| 487 | 1d5997b1 | 2026-11-29 | A | fix(kernel): report the page of a queried address and no protection for reserved pages | 4 |
| 488 | 67116464 | 2026-11-29 | C | test(base): benchmark resolving a write fault on a watched page | 2 |
| 489 | 8b1933da | 2026-11-29 | C ** | fix(base): decode macOS faults from the exception state without reading a pc that cannot be fetched | 1 |
| 490 | bafe204c | 2026-11-29 | C | test(kernel): benchmark setting, resetting and pulsing a guest event | 2 |
| 491 | e2d2bee9 | 2026-11-29 | C | fix(kernel): return the previous signal state from the event set, reset and pulse exports | 9 |
| 492 | 2644fa63 | 2026-11-30 | C | feat(build): add warm up and priority options to the benchmark target | 4 |
| 493 | 29512765 | 2026-11-29 | C | test(gpu): expect one whole page upload for a 4 KiB range on hosts with 16 KiB pages | 1 |
| 494 | f2632b59 | 2026-11-30 | - | fix(ui): load achievement icons directly from title's XDBF if icon file doesn't exist | 3 |
| 495 | 25d79976 | 2026-12-01 | - | fix(xam): fix accept, FIONREAD and privileged port binds for title sockets (#692) | 3 |
| 496 | 3dfaf6d9 | 2026-12-01 | - | fix(kernel): return and limit thread suspend counts like the console (#695) | 6 |
| 497 | d027cc84 | 2026-12-01 | - | fix(kernel): report old protection as page flags and size baseless regions in pages (#696) | 2 |
| 498 | 5ecda96f | 2026-12-01 | C | test: stop settings, the fake UI and stub warnings leaking between tests (#698) | 9 |
| 499 | c26ba914 | 2026-12-01 | C ** | fix(base): unlink a file mapping's shared memory name at creation on macOS (#699) | 2 |
| 500 | 55dfbdd5 | 2026-12-01 | - | fix(kernel): silence a title's audio as soon as it starts terminating (#700) | 5 |
| 501 | 2c8e36eb | 2026-12-01 | B | fix: keep non-ASCII paths as UTF-8 on Windows (#673) | 17 |
| 502 | c49dae94 | 2026-12-01 | - | feat(kernel): Allocate host functions a runtime helper (#703) | 3 |
| 503 | 8c2e3519 | 2026-12-01 | - | feat(base): expose IsDeviceName in rex/platform/file.h | 3 |
| 504 | 85285a15 | 2026-12-01 | D | refactor(kernel): rename GuestVector to GuestStdVector | 2 |
| 505 | db52a295 | 2026-12-01 | - | feat(kernel): read title vectors that store an allocator first | 2 |
| 506 | 43c2983d | 2026-12-01 | A ** | fix(codegen): forget the FP mode after a mid function hook call | 3 |
| 507 | 4ef76e10 | 2026-12-01 | - | fix(kernel): accept a parenthesized type in REX_GUEST_GLOBAL | 2 |
| 508 | 0eec4fa7 | 2026-12-02 | - | fix(kernel): read NtOpenFile's arguments in order and ignore the attributes of a basic information set (#691) | 4 |
| 509 | 950b32f1 | 2026-12-02 | - | fix(base): export ThreadStop so a stop thrown outside rexbase is caught (#714) | 2 |
| 510 | e1201328 | 2026-12-02 | - | fix(ui): leave the window's aspect ratio alone when SetLimits keeps it (#713) | 1 |
| 511 | 36f6567f | 2026-12-02 | - | feat(ui): add a file dialog mode that picks one or more folders (#712) | 2 |
| 512 | c170d3fd | 2026-12-02 | - | fix(kernel): read the title's XMA_LOOP_DATA in XMASetLoopData (#707) | 3 |
| 513 | 65142223 | 2026-12-02 | - | fix(kernel): reject a wait for all that names an object twice (#694) | 4 |
| 514 | f6681467 | 2026-12-02 | C | fix(kernel): return previous counts from mutant and semaphores, and write timer state as one byte (#693) | 4 |
| 515 | 9fcb6234 | 2026-12-02 | C | test(net): skip the privileged port cases after the guest thread returns (#709) | 1 |
| 516 | 25de4457 | 2026-12-02 | B ** | feat(hid): add hid.sdl.background_events to keep pads without focus (#711) | 4 |
| 517 | 4e4396fe | 2026-12-02 | - | fix(gpu): back off between polls of a timed wait instead of sleeping its timeout | 1 |
| 518 | 56411295 | 2026-12-02 | - | feat(base): keep shader and pipeline caches under user_root by default | 4 |
| 519 | 189b0f1d | 2026-12-02 | - | fix(gpu): round transcendental shader results to 21 mantissa bits | 8 |
| 520 | 79f3f993 | 2026-12-02 | - | fix(gpu): scale integer num_format texture fetches to the guest range | 12 |
| 521 | 1e9fe168 | 2026-12-02 | - | fix(base): catch ThreadStop at the Windows thread entry and return its exit code | 1 |
| 522 | d8a4ee05 | 2026-12-02 | C | test(kernel): catch a stream failure in the title fixture destructor | 1 |
| 523 | 9185dbc9 | 2026-12-03 | C ** | perf(base): keep the caller's priority when it yields on macOS (#679) | 3 |
| 524 | ecadf2ac | 2026-12-03 | C | fix(base): write host files under a unique temporary name | 5 |
| 525 | 300b558a | 2026-12-03 | D | fix(base): save only the settings the player changed | 8 |
| 526 | e9542dc4 | 2026-12-03 | A | fix(base): deliver every setting change and check numbers exactly | 8 |
| 527 | c9621efc | 2026-12-03 | D | fix(base): resolve setting aliases one way and load config as one batch | 6 |
| 528 | 4499a382 | 2026-12-03 | D | fix(app): take the instance lock after the config loads | 4 |
| 529 | 3415c00d | 2026-12-03 | - | fix(ui): show save results and reset through Reset in the overlay | 2 |
| 530 | 111eba92 | 2026-12-03 | - | fix(xam): retry a refused package folder move | 2 |
| 531 | 75d4918b | 2026-12-03 | C | test(kernel): report a throwing guest body as a test failure | 3 |
| 532 | 2f9f23ec | 2026-12-03 | - | fix(xam): stub results for XNetLogonGetTitleID and XamUserGetAgeGroup to match an offline console (#697) | 2 |
| 533 | 600d3211 | 2026-12-03 | BD | chore(base): raise the audio, graphics, input and UI interface versions | 4 |
| 534 | 798e6c87 | 2026-12-03 | C | fix(base): flush to disk only in settings Save, not on every host file write | 5 |
| 535 | 4e38fc85 | 2026-12-03 | C | ci: take the release notes from the release pull request | 1 |
| 536 | 890687a8 | 2026-12-03 | - | docs: app.cache_root meaning clarification | 2 |
| 537 | 1acd4d28 | 2026-12-04 | C | fix(build): disable Tracy crash handler on non-Windows platforms (#720) | 1 |
| 538 | c6a2915b | 2026-12-03 | C | test: catch a settings reset failure in the title and console test destructors | 2 |

### v0.13.1 (3 in scope / 3 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 539 | 895e6dfd | 2026-12-04 | C | build: update ccache to 1.2.27 | 1 |
| 540 | e912788a | 2026-12-04 | C | cicd: add workflow dispatch to all builds | 5 |
| 541 | 8dc22742 | 2026-12-05 | C ** | fix(build): select the MoltenVK dylib on macOS (#723) | 1 |

### v0.14.0 (40 in scope / 73 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 542 | eb9d301e | 2026-12-06 | - | fix(gpu): fix packed vertex fetches and the loop stack in the shader interpreter (#725) | 3 |
| 543 | 469b8c82 | 2026-12-06 | - | fix(gpu): keep the guest viewport at negative window offsets and resolve below 32 bpp to the point's offset (#726) | 3 |
| 544 | b5186e29 | 2026-12-06 | - | fix(gpu): treat an undefined fetch opcode as invalid ucode (#727) | 3 |
| 545 | 87bf97d2 | 2026-12-06 | - | fix(gpu): decode gamma when an 8888 render target is transferred to a gamma one (#728) | 2 |
| 546 | bc57536e | 2026-12-04 | C | fix(gpu): write 1 or 0 as the result of SPIR-V kill instructions | 3 |
| 547 | 02f0093e | 2026-12-04 | - | fix(gpu): skip a SPIR-V loop with a count of 0 before pushing its loop stacks | 2 |
| 548 | 5888ccfc | 2026-12-04 | - | fix(gpu): read 0 for vertex fetch words outside the fetch constant's buffer | 2 |
| 549 | ad758465 | 2026-12-04 | - | fix(gpu): take guest sample 1 from host sample 3 for 2x MSAA on the fragment shader interlock path | 2 |
| 550 | 5e9b5c3a | 2026-12-04 | - | fix(gpu): begin the fragment shader interlock before the kill check | 2 |
| 551 | d6138745 | 2026-12-04 | - | fix(gpu): merge the interlock sample mask after the alpha test and alpha to coverage | 2 |
| 552 | a15e8cc1 | 2026-12-05 | C | fix(xam): implement disc swap kernel functions (#656) | 7 |
| 553 | d00b6e80 | 2026-12-05 | C | test(kernel): measure a contended critical section and an auto-reset handoff | 2 |
| 554 | c1c9dada | 2026-12-05 | C | test(kernel): hand a released critical section and an auto-reset signal to the queued waiter | 5 |
| 555 | 87730b18 | 2026-12-05 | C | test(kernel): start the owner before the waiters in the nonstop owner test | 1 |
| 556 | 85857452 | 2026-12-05 | C | fix(kernel): hand a released critical section and an auto-reset signal to the queued waiter | 6 |
| 557 | 4b75f4ef | 2026-12-05 | - | fix(filesystem): resolve a path through the longest matching mount and link | 4 |
| 558 | 5db99adf | 2026-12-05 | - | fix(kernel): return a failure status for every file error | 3 |
| 559 | 26545410 | 2026-12-05 | C | refactor(filesystem): build every mount from layers over one node tree | 23 |
| 560 | 9b562519 | 2026-12-05 | AC | feat(filesystem): mount a disc image or package as the game | 24 |
| 561 | b674adc1 | 2026-12-05 | C | feat(filesystem): lay ordered read only sources over a mount | 32 |
| 562 | 9549bb3a | 2026-12-05 | - | feat(filesystem): add and remove VFS overlays on a live mount | 9 |
| 563 | b9b8aaca | 2026-12-05 | C | feat(filesystem): take the writes of a read only game source in a write overlay | 30 |
| 564 | 9bbd10c0 | 2026-12-05 | CD | feat(filesystem): mount a project's file tree as the game | 31 |
| 565 | 92a734bb | 2026-12-05 | C ** | fix(build): use the medium code model on Linux x86-64 | 7 |
| 566 | 0d34ecf9 | 2026-12-06 | C | feat(filesystem): add a mount type that holds its files in host memory | 14 |
| 567 | 6ee998d0 | 2026-12-06 | - | feat(filesystem): mount Partition0 and the cache partitions of Harddisk0 in host memory | 9 |
| 568 | 6eae09b0 | 2026-12-06 | - | fix(kernel): return the volume size of the handle from the disk geometry and partition ioctls | 2 |
| 569 | dd8edce3 | 2026-12-06 | C | feat(kernel): implement StfsCreateDevice and StfsControlDevice for a cache partition | 13 |
| 570 | a7388bac | 2026-12-06 | C | test(kernel): measure a contended critical section on 4 and 8 threads | 1 |
| 571 | d6d006a4 | 2026-12-06 | C | test(kernel): take a released critical section with one committed sleeper and with none | 1 |
| 572 | 05e0dbd0 | 2026-12-06 | - | fix(kernel): return pending for asynchronous reads and writes on an STFS device (#659) | 12 |
| 573 | f504ff6d | 2026-12-04 | - | fix(gpu): bound relative register and constant indices in SPIR-V (#732) | 3 |
| 574 | 67348278 | 2026-12-04 | - | fix(gpu): align the SPIR-V system constants for the standard uniform layout (#733) | 2 |
| 575 | 3f9f8433 | 2026-12-06 | - | chore(gpu): restore a Doxygen block and give the merged GPU tests one tag each | 5 |
| 576 | c7a1a0ab | 2026-12-06 | - | fix(gpu): read 0 for vertex fetch words outside the fetch constant's buffer in DXBC | 1 |
| 577 | 99b4b877 | 2026-12-06 | C | fix(tests): turn the console log off again at the start of each test case | 1 |
| 578 | d48a36c4 | 2026-12-06 | C | fix(base): park a POSIX thread that is suspended after it was created suspended (#719) | 2 |
| 579 | c2ffbd0d | 2026-12-06 | B ** | feat(hid): add a setting for pad input while the window is not focused | 10 |
| 580 | 10f2325d | 2026-12-06 | B ** | fix(hid): keep the pointer position while the window is not focused | 3 |
| 581 | 5899c927 | 2026-12-06 | - | fix(xam): return a task handle from XamTaskSchedule and close it in XamTaskCloseHandle | 2 |
| 582 | 18aca745 | 2026-12-06 | - | fix(kernel): check the handle in IoDismountVolumeByFileHandle | 2 |
| 583 | 1448fde3 | 2026-12-06 | CD | fix(app): read the environment and the command line before the modules load | 8 |
| 584 | 8008cf80 | 2026-12-06 | D | fix(app): accept a hyphenated action name that a formatter spaced out | 2 |
| 585 | 67f0ce9e | 2026-12-06 | CD | feat(app): add tool actions that run with no driver and exit | 7 |
| 586 | 34ca834b | 2026-12-06 | C | test(kernel): add a benchmark case for a physical heap alloc and release | 1 |
| 587 | 971e765a | 2026-12-06 | - | fix(kernel): release, decommit and protect a physical heap range under one lock | 3 |
| 588 | 9e3cae72 | 2026-12-06 | C | test: write the backslash in three guest and host paths | 3 |
| 589 | 1ac3ee9b | 2026-12-06 | - | docs(filesystem): add the statuses for a full disk, a read at the end of a file and a move across mounts | 1 |
| 590 | 1067d550 | 2026-12-06 | D | docs(app): reword comments in the action and app headers | 2 |
| 591 | 6899cb12 | 2026-12-07 | B ** | feat(hid): let a modifier key alone be a key binding (#710) | 11 |
| 592 | c760562e | 2026-12-06 | - | fix(gpu): take a 64bpp clear's low half from RB_COLOR_CLEAR_LO, unpack 16_16 EDRAM down to -32 and fix the DXT3A_AS_1_1_1_1 bit order | 15 |
| 593 | 551f550d | 2026-12-06 | - | fix(gpu): blend with the constant alpha on D3D12 host render targets | 9 |
| 594 | 50659196 | 2026-12-06 | - | fix(gpu): apply the blend factors to MIN and MAX on FSI and host render targets | 10 |
| 595 | 28d9c133 | 2026-12-06 | - | fix(kernel): set the last error when MoveFileA or RemoveDirectoryA fails | 2 |
| 596 | dcbb96d2 | 2026-12-06 | - | docs(filesystem): add the status each file export gives for an unsupported request | 1 |
| 597 | b7b00a30 | 2026-12-06 | D | fix(app): report unknown settings before a tool action runs | 4 |
| 598 | 6ef08b64 | 2026-12-06 | - | feat(base): add a typed read of a setting's pending value | 3 |
| 599 | af8de624 | 2026-12-06 | - | fix(ui): size the window from the window size setting before the resolution preset and in every window state | 10 |
| 600 | dcfd30d1 | 2026-12-06 | - | feat(ui): add ApplyWindowSize to size the window from the settings again | 7 |
| 601 | d830505a | 2026-12-06 | - | feat(ui): add a monitor's usable area | 4 |
| 602 | 6196b96e | 2026-12-06 | A | fix: stop copying exceptions in settings, codegen, the terminate wait and the test harnesses | 16 |
| 603 | ba3e2d87 | 2026-12-07 | C | fix(build): give a changed file the time of the install | 8 |
| 604 | bbc23cce | 2026-12-07 | C | build: require Clang 22 or newer on Windows | 3 |
| 605 | b4c82171 | 2026-12-06 | CD | fix(base): stop on an interface lookup that finds the name at another version | 8 |
| 606 | 7518a6ed | 2026-12-07 | BC | test: remove the timing assumptions from the thread suspend, mutant release and audio focus tests | 3 |
| 607 | e7d7a6fc | 2026-12-07 | D | fix(app): end a command line error with an exit code and no dialog | 3 |
| 608 | 67003f1e | 2026-12-07 | B | fix(hid): select no input drivers in a tool run | 2 |
| 609 | 2efbfd27 | 2026-12-07 | C | ci: build releases and nightlies from one reusable workflow with a platform matrix | 9 |
| 610 | cfe61275 | 2026-12-07 | - | docs: update the workflow names | 2 |
| 611 | b493eebb | 2026-12-07 | C | ci: start the nightly build by hand only | 2 |
| 612 | d624a315 | 2026-12-07 | ACD | feat: add standard exit codes | 18 |
| 613 | 2313c938 | 2026-12-07 | C | chore: retire scripts folder | 28 |
| 614 | 47f1115b | 2026-12-07 | CD | docs: update and cleanup docs | 55 |

### dev(untagged) (48 in scope / 61 commits)

| # | hash | date | cat | subject | files |
|---|---|---|---|---|---|
| 615 | 7098dd81 | 2026-12-08 | - | fix(xma): handle split XMA1 frame headers across 2 KB packets (#737) | 2 |
| 616 | 7e3ecfa5 | 2026-12-07 | - | fix(xma): free the AVPacket, keep the init read offset and fix the context merge and drain (#738) | 4 |
| 617 | 5f7e1d4b | 2026-12-08 | A ** | fix(codegen): take a jump table bound from the branch before the dispatch | 6 |
| 618 | 7d8175ef | 2026-12-08 | A ** | fix(codegen): accept only an mtspr to CTR as the jump table mtctr | 2 |
| 619 | aeaeaddb | 2026-12-08 | A ** | fix(codegen): read a shifted halfword jump table two bytes per entry | 3 |
| 620 | ee8bbf4f | 2026-12-08 | A ** | refactor(codegen): find index register writes in DetectJumpTable from the decoder | 2 |
| 621 | 467f4a82 | 2026-12-08 | AC | test(codegen): tag the scanner cases with their folder only | 1 |
| 622 | 757c7a89 | 2026-12-10 | C | fix(tests): use rex::MoveOnlyFunction in the heap allocation test (#747) | 1 |
| 623 | 2e70d747 | 2026-12-09 | D | feat(app): add the OnTitleUnload hook and TitleRuntime::OnTitleStopped | 10 |
| 624 | 2737103a | 2026-12-09 | A | feat(filesystem): read the section digest of an XEX and of a game executable | 8 |
| 625 | 8080d38e | 2026-12-09 | A ** | feat(codegen): write the section digest of each binary into its PPCImage | 10 |
| 626 | c2cc6aef | 2026-12-09 | AC ** | feat(kernel): refuse a game executable whose section digest differs from the recompiled code | 10 |
| 627 | fa3a7cff | 2026-12-09 | CD | feat(base): add IModuleLoader and a lock over the module group lists | 6 |
| 628 | d21d8a72 | 2026-12-09 | C | feat(kernel): add IRecompiledImage and RecompiledModule | 7 |
| 629 | f490093f | 2026-12-09 | AD | feat(kernel): load the recompiled code through a module that TitleApp adds to the module group | 38 |
| 630 | 17e5ac0f | 2026-12-10 | - | fix(base): skip a module in lookups until its Init returns | 2 |
| 631 | 576ec3d3 | 2026-12-10 | AC ** | feat(codegen): write one generated tree per variant of the manifest | 39 |
| 632 | 40c7f18c | 2026-12-10 | AC | feat(ppc): bind hooks and host calls to the selected variant | 29 |
| 633 | e8b02711 | 2026-12-10 | AC | feat(codegen): resolve named guest addresses per variant | 42 |
| 634 | 445a8a53 | 2026-12-10 | AD ** | feat(app): select the variant module by section digest | 12 |
| 635 | dcce4a1b | 2026-12-10 | ACD | test(app): run a title with two variants | 6 |
| 636 | fcf7cb5d | 2026-12-11 | C | fix(xam): route RtlDebugPrint to the title debug output | 5 |
| 637 | e3d2e949 | 2026-12-11 | - | refactor(base): remove the REX_COMPILER_MSVC branches | 2 |
| 638 | ce86f371 | 2026-12-11 | C | test: remove the timing assumptions from the remaining sync and audio tests | 2 |
| 639 | 796d9db6 | 2026-12-11 | C | test(kernel): release the helper threads and bound the rounds of the critical section contention tests | 1 |
| 640 | 505d9c64 | 2026-12-11 | - | fix(kernel): TitleState::Shutdown clears the process runtime after the title stopped callback | 4 |
| 641 | ff5423b8 | 2026-12-11 | - | fix(kernel): GuestGlobal GetHost and TryGetHost read through the process runtime on a thread with no ThreadState | 2 |
| 642 | 26cd19ee | 2026-12-11 | - | feat(kernel): REX_GUEST_PTR and REX_GUEST_LOAD read guest memory through the process runtime from any thread | 4 |
| 643 | 17f450d5 | 2026-12-11 | - | fix(ui): return from DrawOverlays while a title unloads | 10 |
| 644 | a7ab7c5a | 2026-12-11 | ABD ** | feat(app): add REX_UI, REX_INPUT, REX_GRAPHICS, REX_AUDIO and REX_FILES | 10 |
| 645 | cd1c020f | 2026-12-11 | D | fix(app): discard a title exit queued by an earlier launch in TitleApp | 2 |
| 646 | 737aed29 | 2026-12-11 | D | feat(app): add RequestTitleRestart | 6 |
| 647 | d2180219 | 2026-12-11 | D | feat(app): add SaveSettings | 6 |
| 648 | 96dfcc17 | 2026-12-11 | C | refactor(kernel): require only settings, logger and filesystem and unbind XAM forwards on a failed Init | 5 |
| 649 | 704ff3b5 | 2026-12-11 | C | feat(base): stop the modules after a mark in ModuleGroup and skip disconnected modules in lookups | 7 |
| 650 | 9cdb7979 | 2026-12-11 | D | feat(base): keep core modules loaded across runs with Config::core_modules and rex::UnloadToCore | 5 |
| 651 | a40b6280 | 2026-12-11 | D | feat(app): reload the runtime above core in the same process with rex::app::RequestReload | 20 |
| 652 | 1f288172 | 2026-12-11 | CD | test(app): reload a title app to core twice | 2 |
| 653 | 42c98136 | 2026-12-11 | A | tests: fix CHECK macro parsing in variant test | 1 |
| 654 | 71a2d5c3 | 2026-12-06 | C | feat(perf): add per frame counter CSV, run limits and GPU timing to the command processors (#736) | 64 |
| 655 | d80ca1de | 2026-12-12 | C | test(perf): register the counters of the other tests before filling the counter table | 1 |
| 656 | bcc3e9d5 | 2026-12-09 | A | feat(rexglue): discover project manifests and allow init without an existing XEX (#745) | 4 |
| 657 | 50afe3e7 | 2026-12-12 | C | fix(base): count a host thread from its creation until its exit signal | 5 |
| 658 | 0c497709 | 2026-12-12 | CD ** | chore: bump API floor to 0.15 | 3 |
| 659 | a8d5bf29 | 2026-12-12 | - | refactor(base): hold the core boundary in ModuleGroup | 4 |
| 660 | fcc64b31 | 2026-12-12 | BCD ** | feat(base): declare a module in its class with rex::Module and the REX_SERVES and REX_NEEDS macros | 54 |
| 661 | 47ca3c8d | 2026-12-12 | D | feat(base): start modules in the order of their declared needs | 7 |
| 662 | c039547d | 2026-12-12 | - | feat(kernel): require the XAM interfaces at Connect | 5 |
| 663 | 4603464f | 2026-12-12 | D | docs(app): document the module lists as sets | 2 |
| 664 | 00ff242a | 2026-12-12 | ACD | test(app): select another variant after a reload | 7 |
| 665 | 9882047b | 2026-12-12 | - | docs(kernel): document title.update_root as the update: mount only | 4 |
| 666 | b20cd66b | 2026-12-12 | C | perf(gpu): reuse Vulkan descriptors across draws (#752) | 16 |
| 667 | a76ac54c | 2026-12-12 | - | perf(gpu): end Vulkan submissions without waiting for pipeline creation (#753) | 6 |
| 668 | 84f1c449 | 2026-12-12 | C | perf(gpu): share pipelines across alpha factors and D3D12 depth bias, and translate stored shaders on several threads (#754) | 21 |
| 669 | 9081b98d | 2026-12-12 | C | perf(gpu): specialize FSI pixel shaders for the draw's fixed function state (#755) | 14 |
| 670 | 3c435833 | 2026-12-12 | C | perf(gpu): specialize ROV pixel shaders for the draw's fixed function state (#756) | 22 |
| 671 | 695e8878 | 2026-12-12 | C | perf(gpu): skip the shared memory lock when every requested page is valid (#757) | 11 |
| 672 | 8328622d | 2026-12-12 | AD | feat(kernel): unload a title with a reason | 25 |
| 673 | e371fe60 | 2026-12-12 | D | feat(kernel): send title launch and unload to modules that serve ITitleEvents | 20 |
| 674 | 7c22a5c4 | 2026-12-12 | CD | feat(base): order a module after a named module with REX_AFTER_MODULE | 13 |
| 675 | 0e2b759a | 2026-12-13 | - | fix(gpu): use local dxgi_output reference in Presenter::DXGIUITickThread (#746) | 1 |
