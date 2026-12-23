# `BUG-007` — diagnostic report, read-only

> **Mandate.** Arbitrage of 2026-12-12, option B: *"J'autorise une investigation anticipée de
> `BUG-007`, strictement limitée au diagnostic en lecture seule."* The campaign stays suspended, no
> relaunch of Trial 6's session 3 was authorised, and **no correction of `BUG-007` is proposed for
> application** — the owner reserved that for a further arbitrage.
>
> **What was done**: reading. The pinned SDK's source at `bd833a2`, the two storm logs, the ten quiet
> logs, and this repository's own documents. **Nothing was modified, nothing rebuilt, the game was not
> run, no threshold was raised and no log level changed.**
>
> Every statement below is in one of four classes, and they are never mixed: **ESTABLISHED**,
> **HYPOTHESIS**, **REJECTED** or **MISSING**.

---

## 1. The mechanism — ESTABLISHED

### 1.1 What emits the line, and what it means

`src/system/xmemory.cpp:534`, `Memory::AccessViolationCallback` — the host's handler for a fault on
guest memory:

```
uint32_t virtual_address = HostToGuestVirtual(host_address);
BaseHeap* heap = LookupHeap(virtual_address);
if (!heap || heap->heap_type() != memory::HeapType::kGuestPhysical) {
  REXSYS_ERROR("Unhandled guest access violation: {} of guest 0x{:08X} (host 0x{:016X}) on thread 0x{:X}",
               is_write ? "write" : "read", virtual_address, ..., rex::thread::current_thread_id());
  return false;        // <-- NOT HANDLED
}
```

| Established | |
|---|---|
| the line means | **the guest read an address that belongs to no guest-physical heap**, and the handler **declined to handle it**. The handler is working **as designed**: a null dereference is not something it can satisfy |
| the address | guest `0x00000004`, host `0x0000000100000004` — `virtual_membase_ + 4`. **That is the established fact.** That a *null pointer was dereferenced at offset 4* is the natural reading and, under **R-26**, stays a **hypothesis** (H0 in §4) until the instruction is identified |
| so the defect is | in the **guest-visible state**, not in this handler. Nothing here is a bug of the exception path |
| and **R-29** | what this section establishes is **the repeat mechanism**. The **cause of the first violation** is unknown and is treated apart, in §4 |

### 1.2 Why it repeats ~100 000 times a second instead of once

`src/core/exception_handler_posix.cpp:263`, the dispatch loop:

```
for (size_t i = 0; i < countof(handlers_) && handlers_[i].first; ++i) {
  if (handlers_[i].first(&ex, handlers_[i].second)) {
    ... write the thread context back (rip, registers) ...
    return;
  }
}
}   // <-- the function simply ends
```

| Established | |
|---|---|
| when a handler returns **true** | the context is written back and the signal handler returns — execution resumes at the (possibly advanced) `rip` |
| when **no** handler returns true | the function **falls off the end and returns**, leaving the machine context **untouched**. The kernel therefore resumes **at the same faulting instruction**, which faults again |
| so | **an unbounded fault loop.** Each iteration costs one `REXSYS_ERROR` line, which is what fixes the rate: measured **85 013 / 112 986 / 112 842 … per second** in session 3, ~95 000/s in Trial 3 |
| it never stops by itself | nothing advances the guest PC, and nothing escalates. Only an external stop ends it — in both storms, ours |

### 1.3 What `0xF800002C` actually is — the owner's question (c)

| Established | Evidence |
|---|---|
| it is **not a host thread id** | the host tid is logged separately, as `[t185264]` |
| it is **the kernel handle of a guest `XThread` object** | the formatted value is `rex::thread::current_thread_id()`, and `src/system/xthread.cpp:440` does `rex::thread::set_current_thread_id(handle())` with the comment *"Set thread ID override. This is used by logging."* |
| its place in the handle table | the five kernel threads of this title take `F8000010` *XMA Decoder*, `F8000014` *Audio Worker*, `F8000018` *GPU Commands*, `F800001C` *GPU VSync*, `F8000024` *Kernel Dispatch*; the first `XamNotifyCreateListener` returns `F8000038`. **`F800002C` sits between them**, so it was allocated after the kernel's own threads and before that listener |
| it is **not** any of the five named threads | their handles are listed above, and none is `F800002C` |
| it is named **nowhere else in either log** | its first and only appearance is the violation message itself |

**So it is a guest thread the log never otherwise names** — created between the kernel threads and the
title's first notification listener, which places it among the title's own start-up threads.

### 1.4 What the faulting thread was doing — ESTABLISHED, and it is narrow

In session 3 the faulting host thread `t185264` logged **exactly one line** in its whole life before
faulting:

```
10:41:38.217 [debug] [krnl] XamNotifyCreateListener(mask=0x0000000000000001, is_system=0, max_version=5) -> handle=F8000038
10:41:38.217 [error] [sys]  Unhandled guest access violation: read of guest 0x00000004 ... on thread 0xF800002C
```

**The same millisecond.** The guest obtains a notification-listener handle and immediately dereferences
a null pointer. In Trial 3's session 2 the record is the same shape: the storm begins right after
*"Created 152 graphics pipelines from Vulkan storage"* and a `XamNotifyCreateListener` call.

### 1.5 The loop is single-threaded — ESTABLISHED

During session 3's 29 seconds, with the fault loop running: **393** `XELOG_GPU PRESENT` lines, **10**
audio frames submitted and dispatched, 2 674 XMA register writes. **The emulator kept running**; one
guest thread was stuck. That is consistent with the owner's report of Trial 3 — *"le jeu est très très
lent !"* — the game ran, slowly, while a core burned and the log grew at ~14 MiB/s.

---

## 2. What is rejected, and on what evidence — REJECTED

Twelve sessions, two storms (Trial 3 session 2, Trial 6 session 3).

| Candidate | Why it is rejected |
|---|---|
| **the competition save `Tournament0` being present** — the correlation this register recorded until today | present in **both** storms **and** in three quiet sessions: Trial 4 and Trial 6's sessions 1 and 2. **Not sufficient**, and the owner's instruction not to treat it as an established cause is now backed by evidence rather than caution |
| **`mnk_mode`** | absent in both storms **and** absent in six quiet sessions. Session 6-2, the one session with it enabled, was **quiet** |
| **the gamepad** | present in both storms **and** in nearly every quiet session |
| **the pipeline cache restore** | *"Created N graphics pipelines from Vulkan storage"* appears in **every** session — 140, 145, 145, 145, 145, 145, 152, 155, 155, 155 — storms and quiet alike. The restore is normal, not a trigger |
| **the number of `XamNotifyCreateListener` calls** (11 in the storm, 12 everywhere else) | an **artefact of the truncation**: in the quiet session 6-2 the twelfth call comes at **76 s**, and session 3 was stopped at **29 s** |
| **"a different guest thread runs the listener call in storm sessions"** | checked and false: in **both** the storm and the quiet session the listener call is made by a thread whose only prior log line is that call, and the handle returned is `F8000038` in both |
| **the shader-cache file state** | and a correction of this record is owed: §9.3 inferred *cold* versus *warm* from the cache files' mtimes. **That inference is unsound** — an mtime is the last write, not the first — and the pipeline-restore counts above show every session restored pipelines, so no session was cold in that sense |

---

## 3. The start-up conditions compared — ESTABLISHED, and it is a negative result

The 363 log lines preceding the first violation in session 3 were compared, class by class, with the
same span of the quiet session 6-2, with timestamps, thread ids and hex values normalised.

**The only differences are the native stack addresses of the five kernel threads** — ASLR noise.
Identical otherwise: the configuration load, the GPU plugin, the Vulkan instance and its extensions,
the pipeline restore, the five kernel threads in the same order with handles in the same sequence, and
the first notification listener returning the same handle at the same point.

| Established | |
|---|---|
| **the log cannot distinguish a storm session's start-up from a quiet one's** | and that is a finding, not a gap in the reading: whatever differs is **not logged** |

---

## 3bis. The owner's reserves of 2026-12-12 (R-26 to R-33), and what each changes here

| | The reserve | What it changes in this report |
|---|---|---|
| **R-26** | *"conserver le déréférencement de pointeur nul comme hypothèse tant que l'instruction fautive n'est pas identifiée"* | §1.1 called the null dereference established. **It is demoted to a hypothesis.** What is established is narrower: the **faulting address** is guest `0x00000004`, and the heap that address resolves to is not `kGuestPhysical`. That the *guest instruction* dereferenced a null pointer is the **natural reading and not a fact** — an access could reach that address by other arithmetic, and no instruction has been identified |
| **R-27** | *"ne pas écarter un défaut de recompilation dépendant de l'état ou de l'ordonnancement au motif que les binaires sont identiques"* | H3's counter-argument was exactly that. **It is withdrawn**: identical binaries exclude only a **deterministic** difference, as the owner already established for `BUG-001` (F-062). A recompilation defect that only fires in a particular interleaving or state is **fully compatible with 2 of 12**. H3 is **re-ranked beside H1**, not below it |
| **R-28** | *"ne pas écarter les effets secondaires d'un export noyau au motif qu'il renvoie un handle valide"* | H2's counter-argument was exactly that. **It is withdrawn**: a return value says nothing about what the call wrote, or failed to write, in guest memory. `XamNotifyCreateListener` returning `F8000038` does not establish that the structure the guest reads next was initialised |
| **R-29** | *"distinguer la cause de la première violation du mécanisme qui la répète"* | the two were reported together. **They are separated throughout from here on**: §1.2's fault loop is **the repeat mechanism, established**; the cause of the **first** violation is **unknown**, and every hypothesis in §4 is about the first violation only |

| **R-30** | *"limiter la conclusion concernant `isync` au périmètre effectivement analysé"* | the conclusion said *"the title contains no `isync` at all"*. **Narrowed** to what was actually searched — the candidate's 364 generated `.cpp` — and the five things it does **not** establish are listed in §3ter. H5 stays rejected, but **only within that scope** · *Provenance (F-102, Q-2, REPORTED): the 364 `.cpp` are the **old** tree (`wc2010_pch.h`); R-30 was reproduced on the current tree (`fifawc10_pch.h`, 348 files): zero of the five markers.* |
| **R-31** | *"ne pas considérer une charge non atomique comme correctement protégée sans vérifier la synchronisation des accès concurrents"* | the plain `lwarx` load was called *"harmless inside a global-lock region"*. **The verification destroys that**: `REX_ENTER_GLOBAL_LOCK` is `ctx.msr &= ~0x8000`, one bit in the calling thread's own context — **not a lock, and it excludes nothing**. The sentence is **withdrawn**, the "5 outside" figure is **void as a measure of protection**, and H3 gains a stated mechanism (§3ter) |
| **R-32** | *"distinguer une capture perf complète, partielle ou inutilisable. Privilégier un arrêt propre du profileur lorsque cela ne retarde pas les garde-fous"* | `diag007.sh` now classifies every capture as **complete / partial / unusable / none** from the data, after the stop, in `capture-classification.txt`; and the stop is **split**: the `SIGTERM` that makes perf flush goes out **immediately and is never waited for**, while the bounded collection happens **after the scope is stopped and after every guard-rail check** |
| **R-33** | *"vérifier que les calculs d'empreintes et les réductions ne bloquent pas la surveillance. Les traitements lourds doivent intervenir avant le lancement ou après l'arrêt"* | the sha256 of the mapped binaries **moved out of the capture** to **before the launch** (`pre-launch-binaries.txt`); the capture now does nothing but copy two `/proc` files, and **its cost is measured and printed** (**10–12 ms** against a 1 000 ms watch tick); every perf reduction runs **after** the scope is stopped, which the harness checks statically |

**Consequence for the whole report**: §1.2 (the loop) and §1.3 (what `0xF800002C` is) stand as
established. §1.1's *"a null pointer dereferenced at offset 4"* becomes **the leading hypothesis for
the first violation**, and the only established part of it is the address.

## 3ter. Upstream — the three revisions, READ, and what they mean for our pinned SDK

**The owner's clarification of 2026-12-12 changed what was possible here.** *"J'autorise
explicitement la consultation et la récupération en lecture seule des sources, commits, tickets et
documentations publics. L'interdiction de communication externe concerne les messages, les
publications, les contributions et les transmissions de données, pas la consultation passive des
sources publiques."*

**The previous version of this section is corrected, and its false claim is left visible**: it said
the three revisions were *"NOT EXAMINED, and not obtainable here"*. **The second half of that was
wrong.** They were obtainable; what stood in the way was my own reading of *"aucune communication
avec … ReXGlue"* as covering a read of a public page, which is broader than the owner meant. The
technical obstacles I listed were real (the store holds a **tree export**, not a git repository, and
no Nix git cache holds the objects) but they were not the reason, and presenting them as the reason
overstated the case. **All three have now been read.**

**Our tree has the same files under different directories** — upstream has since moved them — so
*"do they concern paths present in our SDK"* is answered **yes for all three**:

| Upstream path | The same file in `bd833a2` |
|---|---|
| `src/base/threading_posix.cpp` | `src/core/threading_posix.cpp` (1 546 lines) |
| `src/kernel/xboxkrnl/xboxkrnl_rtl.cpp` | the same path (630 lines) |
| `src/xam/xam_task.cpp` | `src/kernel/xam/xam_task.cpp` |

### `d48a36c` — "park a POSIX thread that is suspended after it was created suspended"

**The fix is ABSENT from our SDK, and the defect it fixes is PRESENT, by the same mechanism.**
Upstream adds a `token_owed_` flag tracking whether a `WaitSuspended()` caller will consume a
semaphore token. Ours has no such flag, and the accounting is unbalanced exactly as described:

1. `XThread::Create` sets **`params.create_suspended = true` unconditionally** for *every* guest
   thread (`src/system/xthread.cpp:434`), then resumes it (`:485`).
2. A thread created suspended parks on the **condition variable**, not on the semaphore
   (`threading_posix.cpp:1434`: `state_signal_.wait(…suspend_count_ == 0)`).
3. But `Resume()` (`:912`) posts the **semaphore** whenever the count reaches zero (`:926`
   `sem_post`). **The token is never consumed, and it stays.**
4. The next `Suspend()` of that thread calls `WaitSuspended()` → `sem_wait` → **consumes the stale
   token and returns at once** (`:1004`). The thread **does not park**, while `state_` says
   `kSuspended` and `suspend_count_` says 1.
5. The following `Resume()` posts again, so **the stale token is perpetuated**, and *every*
   suspension of that thread is a no-op.

**Reachability in our build — and this is where it stops short.** Three call sites reach
`Suspend()`, and **none of them is demonstrably reachable for us**:

| Call site | Reachable here? |
|---|---|
| `NtSuspendThread` / `KeSuspendThread` (`xboxkrnl_threading.cpp:237`, `:1427`) | **no**: neither import is referenced in any of the 364 generated files |
| `CommandProcessor::Pause()` → `GetCurrentThread()->Suspend()` (`command_processor.cpp:267`) | **no caller found**: `GraphicsSystem::Pause()` is the only caller, and **nothing in the SDK calls it** |

So: **defect present, mechanism established by reading, no reachable caller found.** The scan that
says so is a **source-text search**: it cannot exclude a call through a function pointer, a path I
did not find, or a caller outside the sources I read. Recorded as **present but not shown reachable**
— neither as a cause nor as excluded.

### `8585745` — "hand a released critical section and an auto-reset signal to the queued waiter"

**The fix is ABSENT, and the architecture it is built on does not exist in our tree at all**: no
`TakePermit`, no `sleepers`, no `grantable_`/`grants_`, no `SleepForRelease`, no `ResetHostEvent`.
Ours is the primitive form the upstream history started from:

```
RtlLeaveCriticalSection_entry (xboxkrnl_rtl.cpp:443)
  if (atomic_dec(&cs->lock_count) != -1)
      xeKeSetEvent((X_KEVENT*)cs.host_address(), 1, 0);   // the unconditional set upstream removed
```

Two things follow, both from reading our own source:

- `xeKeSetEvent` resolves a **host** `XEvent` **from the guest address**
  (`xboxkrnl_threading.cpp:466`), while `xeRtlInitializeCriticalSection` (`:341`) clears
  **`cs->header.signal_state` in guest memory only**. A host event left signalled by an earlier use
  of that address is therefore **not** reset when the section is re-initialised — which is precisely
  what upstream's `ResetHostEvent` was added to do.
- the unconditional `KeSetEvent` on a section whose waiter has decided to block but has not yet
  registered is the lost-wakeup window upstream closed with permits and grants.

**Reachability: total.** `__imp__RtlLeaveCriticalSection` is referenced in **628 of our 364
generated files' translation units** (628 file matches across the generated tree), `KeSetEvent` in
50, `NtWaitForSingleObjectEx` in 20. This is a path the title uses constantly.

### `5899c92` — "return a task handle from `XamTaskSchedule` and close it in `XamTaskCloseHandle`"

**The fix is ABSENT, and our version is older than the one upstream fixed.** Ours
(`src/kernel/xam/xam_task.cpp:50`) still contains **`*handle_ptr = 12345;` verbatim** — the line the
commit deletes — creates the `XThread` and **never returns or closes its handle**, and
`XamTaskCloseHandle_entry` is a **stub logging `- stub` and returning `X_STATUS_SUCCESS`** without
closing anything.

**Reachability: yes.** `__imp__XamTaskSchedule` is referenced in **7** generated files and
`__imp__XamTaskCloseHandle` in **5**: the title schedules XAM tasks and closes their handles. So the
title is handed a handle that **names nothing**, and closing it **succeeds without doing anything**.

**No link to `0xF800002C` is claimed**: `12345` is `0x3039`, and `0xF800002C` is a guest kernel
handle of the usual shape (§1.3). Under **R-28** the side effects of this export stay **open**: that
it returns `X_STATUS_SUCCESS` says nothing about what it wrote, or failed to write, in guest memory.

### What our pinned SDK does with the guest's memory ordering — ESTABLISHED

| Guest instruction | How `bd833a2` lowers it | Where |
|---|---|---|
| `sync` | `std::atomic_thread_fence(std::memory_order_seq_cst)` | `src/codegen/builders/system.cpp:34` |
| `lwsync` | `std::atomic_thread_fence(std::memory_order_acq_rel)` | the same, line 44 |
| `eieio` | `std::atomic_thread_fence(std::memory_order_seq_cst)` | the same, line 54 |
| `stwcx.` / `stdcx.` | `std::atomic<T>::compare_exchange_strong(…, acq_rel, acquire)` — **properly atomic and ordered** | `builders/helpers.h:299` |
| **`lwarx` / `ldarx`** | **a plain, non-atomic load with no memory order**: `ctx.reserved.u32 = *(u32*)REX_RAW_ADDR(ea);` | `builders/helpers.h:277` |
| `isync` | **has no builder and is absent from the dispatch table**, and the identifier `PPC_INST_ISYNC` does not exist | `codegen/instruction_dispatch.cpp` |
| `nop`, `attn`, `db16cyc`, `cctpl/m/h` | deliberate no-ops, each commented as such | `builders/system.cpp` |

**A dispatch miss is not silent** (`instruction_dispatch.cpp:641`): it logs `"Unimplemented:
<opcode>"` at generation time **and emits a runtime trap**, `REX_UNIMPLEMENTED(addr, opcode)`.

> **Provenance notice, 2026-12-21 (F-098) — R-30 and R-31 below are left as written.** By the
> owner's report of the local mandate M1 (run 2026-12-14, not verified in the cloud): *"M1 terminé :
> mutex récursif confirmé"* and *"R-30 et R-31 : provenance de l'ancien portage à corriger"*. The
> generated code R-30 and R-31 were checked against came from **the old port**, not from this
> port's candidate, whose `REX_ENTER_GLOBAL_LOCK` takes a **recursive mutex** as reported (for
> which tree(s) is not stated). So, as far as the report goes, the sentence *"not a lock, and it
> excludes nothing"* does **not** describe our builds. The owner lowered **H6**
> (open) and kept **H3** open. Which tree, which SDK, and which counts below carry over are **not
> stated** in the report and are asked (`docs/LOT-05C-C_LOCAL_RESULTS_20261214.md` §1, §6); the
> correction itself is not written ahead of them.

### R-30 — the `isync` conclusion, limited to the scope actually analysed

The earlier wording was *"the title uses no instruction this recompiler lacks — **including no
`isync` at all**"*. **That overreached, and R-30 is right to pull it back.** What was analysed and
what was found:

| | |
|---|---|
| **analysed** | the **364 `.cpp` (382 MB) of the candidate's generated tree**, `private/generated`, searched for `REX_UNIMPLEMENTED`, `// UNIMPLEMENTED`, `// UNKNOWN`, `UNKNOWN_INSTR`, `REX_TRAP` — **every one of them: zero occurrences** |
| **what that establishes** | **within the recompiled code of this candidate, no decoded instruction was left unbuilt.** `isync` is included in that, because the **decoder does know it** (`codegen/ppc/opcode.h:155`, `opcode.cpp:145` and the decode path at `:612`), so an `isync` in a recompiled function would have reached the dispatcher, missed the table and left a trap |
| **what it does NOT establish** | (a) that the **title's original binary** contains no `isync` — only that no recompiled function does; (b) anything about code the scanner **never reached**: a function never discovered is never emitted, so it can leave no trap; (c) anything about an instruction the **decoder itself** fails to decode — `function_scanner.cpp:1244` says those are *"emitted as comments"*, i.e. **dropped without a trap** (no such comment marker was found either, under the five spellings searched); (d) anything about **hand-written assembly or the SDK's own C++**, which the scan did not cover; (e) anything about instructions that **are** built but built **wrongly** — `lwarx` is the example, and no trap count can see it |

**So the limited conclusion**: *a dropped `isync` is not an explanation for BUG-007 in the
recompiled code of this candidate.* It is not a statement about the title as a whole.

### R-31 — the reservation load is NOT shown to be protected, and "the global lock" is not a lock

The earlier wording was *"inside a global-lock region that is harmless"*, with 5 occurrences
"outside" one. **R-31 required that to be verified rather than assumed, and the verification
destroys it.** `REX_ENTER_GLOBAL_LOCK` is defined, in our own generated headers
(`private/generated/default/wc2010_pch.h:302`), as:

```c
#define REX_ENTER_GLOBAL_LOCK() (ctx.msr &= ~static_cast<u32>(0x8000))
```

**It writes one bit into the calling thread's own context.** It takes no mutex, blocks no thread and
excludes nothing. It is emitted by `build_mtmsrd` (`builders/system.cpp:338`) when the guest writes
`mtmsrd r13` — that is, it **models the guest's interrupt-disable idiom**, and models it as a
no-op. The "629 and 734 occurrences" and the "5 outside" figure therefore **said nothing at all
about protection**, and the sentence that called the plain load harmless is **withdrawn**.

What a real generated sequence looks like (`generated/default/wc2010_recomp.8.cpp:2074`):

```c
REX_ENTER_GLOBAL_LOCK();                                     // = ctx.msr &= ~0x8000. Excludes nothing.
ctx.reserved.u32 = *(u32*)REX_RAW_ADDR(ea);                  // lwarx  -> a PLAIN, NON-ATOMIC load
ctx.r10.s64 = ctx.r10.s64 + 1;
ctx.cr0.eq = ((std::atomic<u32>*)REX_RAW_ADDR(ea))
      ->compare_exchange_strong(ctx.reserved.u32, …, acq_rel, acquire);   // stwcx. -> a real CAS
REX_LEAVE_GLOBAL_LOCK();
```

Three consequences, all from reading, all **unprotected**:

1. **The pair is a value-CAS, not a reservation.** Real `stwcx.` fails if **any** store touched the
   line; this CAS succeeds whenever the **value** matches. An **ABA** sequence — another thread
   writing x then restoring x — makes a `stwcx.` that the hardware would have failed **succeed**.
2. **The load races with the store.** A non-atomic `*(u32*)` read of the same object another thread
   reaches through `std::atomic` is a data race by the language's own rules, whatever x86-64 does
   with an aligned word in practice.
3. **Ordinary guest stores take nothing.** A plain `stw` from another thread compiles to
   `REX_STORE_U32` and does not touch the msr bit, so even if the macro *were* a lock it would not
   exclude the writers.

**Consequence class, as a hypothesis**: a `stwcx.` that succeeds when the hardware would have failed
is a guest lock **handed to two threads at once**, or a refcount decremented twice — and a few
instructions later, a pointer that is no longer valid. **That is an access violation.** Reachable:
**627** reservation loads and **732** store-conditionals in our own generated code.

## 4. The hypotheses that stand, ranked by the evidence for them — HYPOTHESIS

**All of these are hypotheses about the CAUSE OF THE FIRST VIOLATION** — R-29. The mechanism that
repeats it is established in §1.2 and is not in question here.

| | Hypothesis | Evidence for | What was argued against it, and whether that still stands | Testable by |
|---|---|---|---|---|
| **H0** | **the guest dereferenced a null pointer at offset 4** | the address is guest `0x00000004`; the value is a small constant offset from zero, which is the shape of `ptr->field` with `ptr == 0` | **nothing argued against it** — but under **R-26** it stays a **hypothesis** until the instruction is identified. An access could reach that address by other arithmetic | §6, directly |
| **H1** | **a non-deterministic race in the title's start-up**: a pointer read before another guest thread publishes it | the start-ups are **indistinguishable in the log** (§3); **2 of 12** sessions with nothing changed between them; the fault lands in the **same millisecond** as a kernel call returns; this build is already known to vary between runs on identical bytes (F-061, F-062) | nothing | repetition, and by locating the instruction |
| **H2** | **a side effect of a kernel export**: `XamNotifyCreateListener` leaves a structure the guest reads next uninitialised, or writes it late | the fault follows that call by **one millisecond** on the **same thread**, and it is the thread's **only** prior logged act | *"the call returned a valid handle"* — **WITHDRAWN under R-28**: a return value says nothing about what the call wrote, or failed to write, in guest memory. **H2 is re-ranked level with H1** | reading that export's implementation against what the guest reads next — which needs the instruction |
| **H3** | **a recompilation defect of our own module, dependent on state or scheduling** | **strengthened, and it now has a mechanism rather than a suspicion** (§3ter, R-31): `lwarx` → a **plain non-atomic load**, `stwcx.` → a **value-CAS**, and the "global lock" that was supposed to protect them is **`ctx.msr &= ~0x8000`** — one bit in the calling thread's own context, which excludes **nothing**. The pair is therefore ABA-vulnerable where the hardware is not, and races with ordinary guest stores. **627** reservation loads and **732** store-conditionals in our own code · *Provenance (F-102, Q-2, REPORTED): the MSR-bit lock is the **old** tree's; the current tree's lock is a **recursive mutex**; 627/732 to be verified; rank **medium, open** (Q-4).* | *"the module is byte-identical across all twelve sessions"* — **WITHDRAWN under R-27**: identical binaries exclude only a **deterministic** difference, exactly as the owner established for `BUG-001`. **H3 is re-ranked level with H1** | locating the instruction, then reading the generated code at that point |
| **H4** | **an uninitialised guest allocation** that happens to be zero only sometimes | consistent with 2 of 12 and with a null value | nothing specific supports it over H1, of which it is a variant | the same |
| ~~H5~~ | ~~a dropped `isync` or no-op barriers let a dependent load be hoisted~~ | — | **REJECTED WITHIN THE SCOPE ANALYSED (R-30)**: the barriers are **not** no-ops, and no decoded-but-unbuilt instruction exists anywhere in the candidate's 364 generated `.cpp` — zero traps under five spellings — so no `isync` was dropped **in the recompiled code of this candidate**. It is **not** established that the title's original binary holds none, nor that every executed instruction was recompiled (§3ter, R-30) · *Provenance (F-102, Q-2, REPORTED): the scope analysed is now the old tree (364 files) **and** the current tree (348 files), R-30 reproduced on the latter.* | — |

| **H6** | **an unprotected reservation pair hands a guest lock to two threads, or double-decrements a refcount** — the sharp form of H3 | the three facts of §3ter/R-31, read from our own generated code and our own `wc2010_pch.h` (*F-102, Q-2: that header is the **old** tree's; the current tree uses `fifawc10_pch.h` with a recursive mutex; rank **low, open**, residual risk of concurrent ordinary writes kept*). A `stwcx.` that succeeds where the hardware would have failed leaves a stale pointer a few instructions later — **which is an access violation** | nothing yet. It is **not** established that any such sequence is on the start-up path | locating the instruction, then reading the generated code around it. If E1 lands inside a reservation sequence, this is the first hypothesis to test |
| **H7** | **a stale suspend token means a thread never parks** while the kernel believes it is suspended (upstream `d48a36c`) | **the defect is present in our SDK** and the mechanism is established by reading (§3ter): every `XThread` is created suspended, `Resume()` posts a semaphore nobody consumes, and the next `Suspend()` consumes the stale token and returns at once | **no reachable caller of `Suspend()` was found in our build**: neither `NtSuspendThread` nor `KeSuspendThread` is referenced by the title, and `GraphicsSystem::Pause()` has no caller. A source search cannot exclude an indirect call | identifying the faulting **host thread** (E1 records every thread and its state); a faulting GPU or worker thread would raise it, a title thread would not |
| **H8** | **a critical-section release lost, or a host event left signalled across a re-initialisation** (upstream `8585745`) | **the fix and its whole architecture are absent from ours** (no permits, no grants, no `ResetHostEvent`), ours still does the unconditional `KeSetEvent` upstream removed, and `xeRtlInitializeCriticalSection` clears the **guest** `signal_state` while the **host** `XEvent` keyed on that address is **not** reset. `RtlLeaveCriticalSection` is referenced in **628** of our generated files | nothing argued against it. Upstream's issue #689 is a lost wakeup, which would normally **hang** rather than fault — so the link to a violation is **not** direct and is not claimed | locating the instruction; and, if it lands in a lock path, reading that section's host event |
| **H9** | **`XamTaskSchedule` hands the title a handle that names nothing** (upstream `5899c92`) | ours still contains **`*handle_ptr = 12345;` verbatim**, never returns the thread handle, and `XamTaskCloseHandle` is a **stub that closes nothing**; the title references **both** imports (7 and 5 files) | **`12345` is `0x3039` and is not `0xF800002C`**: no link to the logged identifier is claimed. Under **R-28** the export's side effects stay open — a `SUCCESS` return says nothing about guest memory | reading what the guest does with that handle, once an instruction is located |

**H0 is the leading reading of the address; H1, H2, H3 and H6 are level with one another**, the two
counter-arguments that separated them having been withdrawn under R-27 and R-28. **None is
established.** What *is* established is that the difference between a storm session and a quiet one is
**invisible in everything this campaign records** — and that the repeat mechanism (§1.2) is settled
and is **not** the cause.

---

## 5. What is missing — MISSING

| | Why it is missing |
|---|---|
| **the faulting instruction's address**, host and guest | the message prints the fault **address** and not the **PC**. The `arch::Exception` object **has** `pc()` — the MMIO decode path uses it at `mmio_handler.cpp:426` — but this path does not log it. **This is the single biggest missing datum**: with it, the module's 174 577 symbols name the guest function |
| what the guest expected at that pointer | follows from the above, not before |
| whether the storm is **reproducible** in a given configuration | the owner declined a simple relaunch of session 3, which was the cheapest way to know |
| **fixes in later ReXGlue versions** | **unobtainable here.** The remote is unreachable and external communication is forbidden. What this repository already knows of `v0.11.0` was searched — `docs/FEASIBILITY.md`, `docs/LOT-01_SDK_ON_LINUX.md`, `docs/GRAPHICS_SETTINGS.md`, `patches/rexglue-sdk/README.md` — and **holds nothing on access violations, null dereferences, notification listeners or the exception path**. Recorded as **not examined**, not as *nothing exists* |
| **comparable anomalies in the other ports** | `docs/THIRD_PORT_STUDY.md` and `docs/LOT-01_EXECUTABLE_COMPARISON.md` were searched for *access violation*, *null*, *notification*, *listener*: **no match**. External sources are forbidden, so this stays **not examined** |

---

## 6. The next discriminating experiment — proposed, not run

**What it must produce**: the **faulting instruction**. Everything else follows from it, and nothing
else in reach discriminates between H1 and H3.

### E1 — sample the host PC while the loop runs, changing nothing

The loop re-executes **one** instruction tens of thousands of times a second. A profiler attached for
three seconds would name it, and the recompiled module carries **174 577 symbols**, so the host symbol
maps to a **guest function**.

| | |
|---|---|
| **when** | **inside the fifteen-second grace** the watch already gives after an interruption. **No safety threshold is raised, none is relaxed, and the log level is untouched** — the window already exists |
| **how** | `perf record -p <pid> -g --freq 999 -o $RUN/perf.data -- sleep 3`, then `perf report --stdio` into the run folder |
| **what it costs** | one session launch, which needs the owner's **separate authorisation**; if no storm occurs, the session is an ordinary one and nothing is lost |
| **what it cannot do** | prove a race. It localises the fault; the race, if it is one, then has to be shown at that point |

**The tooling question is settled, and no NixOS change is needed after all** (2026-12-12, F-080).
`perf` is **not on `PATH`**, but **`perf-linux-7.3.7` is already in the Nix store**, it matches the
running kernel exactly, and it is **the very derivation the project's own locked nixpkgs revision
resolves to** — `nix eval github:NixOS/nixpkgs/c555305…#linuxPackages.perf` gives the same store path.
So it is used **by absolute path**, nothing is installed, and **nothing of NixOS is modified**.

**What was validated on dummies, and what it cost to find out:**

| Tried | Result |
|---|---|
| the **default** event (`cycles`) | **fails**: no PMU access at `perf_event_paranoid = 2` |
| `-e cpu-clock:u` sampling | **works** |
| `-g` / `--call-graph fp` / `--call-graph dwarf` | **all fail**: a callchain can contain kernel addresses, which paranoid 2 refuses |
| **`-g --user-callchains`** | **works** — the full user stack, e.g. `inner_hot_function;middle_frame;main;…` |
| symbol and address recovery | **works**: `99.77% inner_hot_function` by symbol, and `perf script -F ip,sym` gives raw addresses |
| **page-fault sampling** — the owner's own question | **NOT USABLE HERE.** `page-faults:u`, `minor-faults:u`, with `-c 100`, `-c 1000` and with a frequency: the event **opens without error and delivers zero samples**, validated against a dummy generating ~1 000 minor faults a second. Overhead is moot since it yields nothing, and it is **not** relied on |
| overhead | perf's own cost is **0.02 s of CPU for a 3-second capture**; the observed process's throughput over three paired runs changed by **−12.2 %, −0.8 % and 0.0 %** — never slower, so **the effect is below this measurement's noise** and no precise figure is claimed |
| clean stop | a **failed** `perf record` can leave a process behind — seen once during this validation — so `diag007.sh` **kills** rather than waits, and the harness checks that none survives |
| build-ids | **none of the candidate's three binaries carries one**: the `.note.gnu.build-id` section does not exist in `fifawc10`, `libfifawc10_fifadllzf.so` or `librexgpu-xenos.so`. The capture therefore records each mapped file's **sha256** and the load addresses from `/proc/PID/maps` **in place of** a build-id, and says so |

**And the one combination that works is the only one the instrument uses**: `perf record -e cpu-clock:u
-F 999 -g --user-callchains -p <pid> -o <run>/perf.data -- sleep 3`.

**Why not a debugger instead**: `gdb`, `lldb`, `eu-stack` and `pstack` are all absent too, and
`kernel.yama.ptrace_scope = 1` restricts tracing to a parent — which the trial script is, so a tracer
would work if one existed. `perf` is the smaller addition and does not stop the process.

### E2 — a frequency measurement, if the owner prefers repetition to localisation

Several short start-up-only sessions — launch, reach the menu, close — counting how many storm. It
would turn *2 of 12* into a rate and test H1 directly. **It resembles the simple relaunch the owner
declined**, and is offered only as the alternative to E1, not instead of it.

### The instrumentation changes E1 needs

| | |
|---|---|
| a new `diag007.sh`, derived from `trial6.sh` | identical preconditions and **identical guard rails**; it adds one thing: when the access-violation **warn** threshold is crossed, it starts `perf record` for 3 s and writes the report beside the run. **It changes no threshold, no log level and no SDK** |
| the watch's existing interruption | **kept exactly as it is**. The sampling happens during the grace, before the automatic stop |
| validation | against dummies first, as rule 9 requires, with a dummy that spins and a `perf` stub where `perf` is absent |

**It is written and validated** (2026-12-12, F-080): `diag007.sh`, derived from `trial6.sh` with its
preconditions and guard rails **unchanged**, and `validate_diag007.sh` exercising it against dummies —
**37 checks, 0 failures**, the storm simulated by a dummy that writes the log lines the watch counts,
nothing saturated and the game never run.

| The owner's constraint | How it is met, and where the harness proves it |
|---|---|
| **one capture, three seconds, at the first relevant warn** | the trigger is the **first sample whose violation rate reaches `TH_AV_RATE`** — the **existing** threshold, `TH_AV_CAPTURE` defaulting to it, **no new threshold and none changed**. The interruption still needs that rate *sustained*, so the capture fires first. Harness: *exactly ONE capture was started: 1* |
| **asynchronous, never suspending the watch** | perf is started with `&` and the loop **never** waits on it, anywhere. Harness: the interruption still fired on its own threshold while a capture was live |
| **never extend the close delay** | `end_capture` is called **first** inside `interrupt()` and at the end of the session, and it **signals without waiting**: one `SIGTERM`, recorded as *"signalled and LEFT -- not one second is spent here and the closing delay is NOT extended"*. The bounded collection is `reap_capture`, which runs **only after the scope is stopped and after every guard-rail check** (R-32). Harness: the grace was not extended, the automatic stop happened at its usual 5 s, and **no perf process survived** |
| **keep addresses, host thread ids, mappings, build-ids, symbols** | `capture-raw-ips.txt`, `capture-threads.txt` (every host tid with its `comm` and state), `capture-maps.txt`, `pre-launch-binaries.txt` (sha256 **in place of** absent build-ids, stated as such, and taken **before the launch** under R-33), `capture-mapped-files.txt` and `capture-mapped-hashes.txt`, and the report's symbols |
| **do not equate the most-sampled function with the faulting instruction** | the result file carries it in capitals, with the reasons: the samples include *the faulting instruction, the host's signal delivery, the exception dispatcher, the heap lookup and the logging of every line — any of which can dominate*. A symbol of the SDK or of libc says only that the **handling path** is hot |
| **three verdicts, the third concluding nothing** | *1 of 3 localised*, *2 of 3 reproduced but inconclusive*, *3 of 3 not reproduced* — and the third states **THIS CONCLUDES NOTHING**, **NOTHING IS RELAUNCHED AUTOMATICALLY** and **`BUG-007` STAYS OPEN AND CRITICAL**. The instrument also declines to decide between 1 and 2: *"the assistant does not decide that line"* |
| **everything in the private tree** | every file above is written under the run folder in `wc2010-port/private/`, and the validation's own evidence under `validation-runs/` (R-24) |

**Two further choices, stated because they are judgement and not requirement**: the configuration must
be **byte for byte the initial one** (the conditions of session 3, which stormed), and the **gamepad is
recorded and not required** — both storms had one and so did nine quiet sessions, so it is a condition
to record, never a cause.

### R-32 and R-33, treated in the instrument — 2026-12-12

| | What changed, and what the harness proves |
|---|---|
| **R-32 — complete / partial / unusable** | `classify_capture` settles it **from the data, after the stop**, into `capture-classification.txt`: **complete** (ran its 3 s, ended on its own, holds samples), **partial** (holds samples but was stopped early — *usable, and said to be partial*), **unusable** (no `perf.data`, or one with no sample at all), **none** (no capture triggered). `E1-RESULT.txt` names the class, and verdict 2 of 3 now distinguishes *none* from *unusable* instead of reporting them as one thing. Harness: a 3 s capture that outlives nothing → **complete**; a 30 s capture cut by the guard rail → **partial**; a quiet session → **none** |
| **R-32 — a clean stop where it costs nothing** | the stop is **split in two**. perf flushes `perf.data` on `SIGTERM`, which is the difference between a *partial* capture and an *unusable* one, so the `SIGTERM` goes out **at once** — and is **never waited for**. The wait that collects the result is `reap_capture`, after the scope is stopped and after every guard-rail check, bounded at 5 s. There is **one path and no mode argument**, so the instrument has no untested branch |
| **R-33 — hashes before the launch** | the sha256 of the candidate's three binaries moved **out of the capture** into a pre-launch block: they cannot change during a session, since no rebuild is authorised and none occurs. A sha256 of a 382 MB module is exactly the work that must never stand between the watch and a threshold |
| **R-33 — and the claim is measured, not asserted** | the capture-time snapshot now does nothing but copy `/proc/PID/maps`, read the task list and list the mapped paths — and **times itself**: **10–12 ms** against a watch that ticks every **1 000 ms**, printed into `CAPTURE.txt`. The harness fails if it exceeds 300 ms |
| **R-33 — reductions after the stop** | every `perf report` / `perf script` and every post-hoc hash runs after the scope is stopped, which the harness checks **statically** on the script text: no reduction and no `sha256sum` inside the watch loop, and both the reductions and `classify_capture`'s call site after the last scope stop |

**The four things the owner asked E1 to distinguish** are printed as four numbered blocks in
`E1-RESULT.txt`: the **host thread** concerned (samples per tid, beside every thread's state at
capture time, with *"a dominant tid is a candidate"* stated), the **host PC** (raw IPs, and the
subtraction against the load address that turns one into a module offset), the **guest function**
(*"it does NOT follow from the host symbol alone"*), and the **signal-handling and logging
functions**, counted **separately** under the heading *"which are NOT the fault"* so they cannot be
mistaken for it.

**Validation after these changes: 65 checks, 0 failures** (`validate_diag007.sh`, evidence under
`validation-runs/harness-diag007-20261212T122857Z`). Of the eight new failures the extension first
produced, **five were defects of my own harness or wording** — a regex against a file the capture no
longer writes, a stale *"TERMINATED"* wording, a static check that mistook a function *definition*
for a call site, a `next()` that matched no loop header, and an unterminated shell string from my own
edit — and **three were a real gap in the test itself**: the first storm dummy let the capture finish
before the guard rail fired, so the cut-capture path was never exercised. A second dummy with a 30 s
capture provokes it, **without touching a single threshold**.

**E1 was authorised and run on 2026-12-12. Its result is §8.**

---

## 7. What this diagnosis does **not** do

No correction of `BUG-007` is proposed for application — the owner reserved that. The entry stays
**open and critical**. The SDK, the binaries, the saves, the milestone and the configuration are
untouched; nothing was rebuilt or generated; the game was not run; no threshold was raised and no log
level lowered; and no other LOT-05C investigation was opened.

---

## 8. E1 — RUN, 2026-12-12, and its result: VERDICT 3 of 3

Authorised by the owner on 2026-12-12 *"sous réserve du traitement des réserves opérationnelles"*,
run with the gamepad connected and the configuration **byte for byte the initial one** — the
conditions of Trial 6 session 3 — with every guard rail of Trial 4 and Trial 6 in force.
Run folder: `private/trials-lot05b/diag007-20261212T123256Z`.

### VERDICT 3 of 3 — THE STORM WAS NOT REPRODUCED

| | |
|---|---|
| **access violations** | **0**, in **1 499 s** of watched execution |
| **captures taken** | **none, and none was needed**: the trigger never fired. `capture-classification.txt` says `class: none` — **not** `unusable`, which is a different thing (R-32) |
| **what it concludes** | **NOTHING.** It is **not** a resolution, **not** a fix and **not** evidence that `BUG-007` is gone. The entry has now shown itself in **2 of 13** sessions, so a quiet session is the **majority case** and this one is the majority outcome |
| **relaunch** | **none.** Nothing was relaunched, and whether to try again is the owner's word alone |
| **`BUG-007`** | **OPEN AND CRITICAL**, unchanged. No correction proposed, none applied |

### The session itself — 29 checks, 0 failures

| | |
|---|---|
| ran | 13:32:56 → 13:57:58, **1 502 s**, ended by its **deadline** (`Result=timeout`, `RuntimeMaxSec=1500`), not by a close |
| the title worked throughout | **78 916** `PRESENT` lines over 1 499 s ≈ **52.6 presents a second**, sustained to the last second. The log reached **70 885 673 bytes / 641 851 lines** |
| memory | `VmRSS` **517 → 692 MiB**; the control group's peak **1 102 MiB** (1 156 288 512 B). No threshold was approached: the nearest was `VmRSS` at 692 of 2 500 MiB |
| the saves | **4 files byte for byte identical, 0 changed, 0 new, 0 gone.** This experiment asks the title for no save and wrote none |
| `BUG-004` | **not reproduced**: not one `rmcsave` line, and no mount of the save device |
| errors in the whole log | **two**, both at 13:32:57: `ResolvePath(E:\dvdini) failed - device not found`. ~~Sessions 1 and 2 logged **six** each of the same line, so it is **not new**; the count differing between quiet sessions is **recorded and not interpreted**.~~ **CORRECTED 2026-12-12 (§9)**: that comparison was **wrong** — it set **2 error-level lines** against **6 lines of any level**. The real counts are **identical in every session measured**: **6** `dvdini` lines, of which **2** at `[error]` level, in Trial 6 sessions 1 and 2, in E1 and in all five E1-bis starts. There is **no differing count**, and the start-ups are that much **more** alike, not less |
| `XamNotifyCreateListener` | called **12** times without incident. In both storm sessions the first violation followed that call by one millisecond (H2); here it was called twelve times and nothing followed |
| the gamepad | `Microsoft Xbox Series S|X Controller` (USB), seen by SDL with `HasGamepadMapping(true)`. Recorded as a condition, **not** as a cause: both storms had a pad, and so did ten quiet sessions now |
| how it ended, honestly | the deadline's `SIGTERM` produced `Window closing, shutting down...` at 13:57:56, two seconds before the exit — the same line a user's click produces (F-074). `reductions.txt` records it as **UNATTRIBUTED** and says the owner is the only one who can say whether they closed the window. **Here they did not: the deadline ended it** |

### Two defects of my own instrument, found BY this run and corrected

Neither changes a threshold, a log level or any behaviour — both are **reporting** defects, and the
false wording is kept visible beside the correction:

1. **`phases.txt` claimed *"NO close was handled -- the process ended by itself"***. **False as
   worded.** The compositor can only say the window did not leave **before** the process ended; the
   title's own log says a close request **was** handled, because a `SIGTERM` reaches it through the
   same SDL path. The branch now states what the compositor actually observed and points at
   `reductions.txt` for the other question — which had it right all along.
2. **`verdict.txt` declared *"SESSION VOID: … the game was never asked to save"***. That is
   **Trial 6's** wording, where a session that never reached the save question was void because of
   it. **E1 asks the title for no save at all**, so a deadline end voids nothing here: the verdict
   and the whole technical record stand. Corrected, with the old sentence printed beneath it.

**Re-validated after both corrections: 65 checks, 0 failures.**

### What E1 did NOT achieve, stated plainly

E1 was built to answer one question — *which instruction faults* — and **it did not get the chance to
ask it**. Not one of the hypotheses H0 to H9 is settled, advanced or weakened by this session:

- **H0 to H4** stand exactly as §4 leaves them. A quiet session is evidence about **frequency**, not
  about cause, and 2 of 13 is what it already was in spirit.
- **H6** (the unprotected reservation pair) is untouched: the 627 reservation loads ran, as they ran
  in every quiet session, and nothing faulted. That is **consistent** with a defect that needs a
  particular interleaving, and it is **not** support for one.
- **H7** keeps its own separate gap: no reachable caller of `Suspend()` was found at all, so this
  session could not have exercised it even if it had stormed.
- **H8 and H9** are upstream defects present in our tree whose **connection to `BUG-007` remains
  entirely unproven**, and a quiet session says nothing either way.

**The one thing this session does establish** is about the instrument, not the bug: `diag007.sh`
runs a full 25-minute session with its capture armed and **costs nothing observable** — no
threshold approached, no save touched, the title presenting frames at 52.6/s to the last second.
**If the storm comes in a later session, the instrument is ready for it.** Whether there is a later
session is the owner's decision, and this report asks for nothing.

---

## 9. E1-bis — five starts, 2026-12-12: no reproduction, and the campaign is spent

Authorised by the owner on 2026-12-12: *"une campagne diagnostique limitée à cinq démarrages
indépendants du jeu, de 90 secondes maximum chacun"*, the collective authorisation replacing the
per-start one **for this campaign only**, reusing `diag007.sh` and its guard rails with **only the
time budget changed**. Campaign folder: `private/trials-lot05b/e1bis-20261212T134840Z`.

### The outcome: five starts, zero violations, and the ledger is consumed

| start | run | violations | capture | verdict |
|---|---|---|---|---|
| 1 | `e1bis-s1-20261212T134840Z` | **0** | none | 3 of 3 |
| 2 | `e1bis-s2-20261212T135015Z` | **0** | none | 3 of 3 |
| 3 | `e1bis-s3-20261212T135149Z` | **0** | none | 3 of 3 |
| 4 | `e1bis-s4-20261212T135323Z` | **0** | none | 3 of 3 |
| 5 | `e1bis-s5-20261212T135459Z` | **0** | none | 3 of 3 |

**35 checks, 0 failures** across the campaign. Every start ended **on its own 90 s deadline**; none
was interrupted, nothing was left behind, **the saves came out byte for byte identical five times
over**, and no shader-cache file disappeared. `BUG-007` **stays open and critical**; **H0 to H9 all
stay open**; **nothing was relaunched**, and the instrument now **refuses a sixth start** — the
ledger is consumed and the stop-file is written.

### The five start-ups are near-identical, which is the campaign's only real finding

| measured on each of the five | spread |
|---|---|
| watched elapsed | **86–88 s** |
| `VmRSS` peak | **648–651 MiB** (threshold 2 500) |
| control-group peak | **490–491 MiB** |
| log written | **4 284 216 – 4 354 686 B** |
| `PRESENT` lines | **4 648 – 5 010**, i.e. **54–57 a second** |
| `ResolvePath(E:\dvdini)` | **6** lines, **2** of them errors — **in all five, and in every earlier session** |
| `XamNotifyCreateListener` | **12** calls — **in all five, and in E1** |

**Five independent start-ups of the same binary produce the same start-up to within a few per cent
of every quantity this campaign can measure** — and one of them, in two sessions out of eighteen,
ends in an unbounded fault loop. That sharpens §3's negative result rather than softening it:
whatever differs is **not** in anything measured here.

### What the campaign covered, and it is the right window

Both storms began **within the first ~30 seconds** — in Trial 6 session 3 the watch's rate threshold
was already crossed at **11 s**. Five starts of **90 s** therefore cover the window in which both
storms occurred, **three times over each**. The campaign did not miss the interval; **the entry
simply did not occur**.

### The frequency, stated as the crude estimate it is

**2 of 18 sessions** have stormed — **11 %** if the sessions are taken as independent draws at a
constant rate, which is an **assumption, not a finding**, and which 90-second starts may well not
satisfy. On that assumption alone: about **6** further starts for an even chance of one
reproduction, and about **20** for nine in ten. That arithmetic is offered for the owner's
arbitrage and **is not a prediction**.

### What could NOT be done, and it is said rather than substituted

The owner's analysis instructions — *"rechercher le PC hôte fautif, la fonction invitée
correspondante et les chemins de synchronisation éventuellement impliqués"*, *"distinguer le
traitement de l'exception de l'instruction qui la déclenche"*, *"vérifier si les hypothèses H6, H8
ou les autres corrections amont concernent effectivement ce chemin"* — were all **conditional on a
reproduction** (*"en cas de reproduction"*). **There was none, so none of them was performed.**
H6 and H8 received the particular attention the owner asked for in §3ter, by reading; **neither was
advanced, weakened or implicated by these five starts**, and no run-time evidence about either
exists. Nothing is substituted for the evidence that did not arrive.

### Two defects of my own campaign driver, caught by the dummies before any game ran

`e1bis.sh` is new code, so rule 9 applied: `validate_e1bis.sh` exercised it on dummies — **31
checks, 0 failures** — and it found two defects that mattered:

1. **A reproduction would have been reported as a suspension.** The storm dummy was detected
   (19 500 violations, capture **complete**) and the campaign nonetheless printed **SUSPENDED**,
   because `diag007.sh` marks **the interruption itself** and the automatic stop with its `bad()` —
   in Trial 4's language, a trial that had to be interrupted did not pass — and the driver read
   those two lines as a cleanup defect. Against the owner's unconditional instruction (*"dès la
   première reproduction … que la capture soit complète, partielle ou inutilisable"*) that is the
   **opposite** of what was asked. Fixed twice over: the reproduction is **judged first**, and the
   two designed-interruption lines are excluded **by name** while every other `FAIL` still counts.
   When both a reproduction **and** a problem hold, **both are recorded**.
2. **"Five starts" was confused with "the starts of one invocation"**: two quiet starts wrote the
   permanent stop-file and would have blocked the three remaining. The cap now lives in a
   **consumed ledger** — and only its `at=` lines count, since each start writes two lines and
   counting both would have halved the owner's five unnoticed.

Both were mine, both fixed before the real campaign, and **the five real starts ran on the
corrected driver**.

---

## The owner's answers of 2026-12-21 evening (F-102) — provenance and ranks

**Provenance (Q-2), REPORTED from the owner's machine, not verified in the cloud.** The old tree is
identified by `wc2010_pch.h`, **364** generated C++ files, its global lock a change of the **MSR
bit**; its SDK is **to be confirmed locally**. The current tree is identified by
`fifawc10_pch.h`, **348** generated C++ files, a **recursive mutex**. On the current candidate,
**R-30 is reproduced** — zero occurrences of the five markers — and for **R-31**, **132 / 132**
reservation loads are preceded by the lock in `default` and **481 / 481** in `fifadllzf`.
**Corrections of provenance**: the provenance of the *"629 and 734 occurrences"* and of the *"5
outside"* figure (§R-31 above) is **to be corrected** (the owner; that they come from the old tree is
a reading here, not stated); the **627 / 732** figures (H3, H6, F-081) are **to be verified
separately** and are **not replaced without proof**. The text above is left as written.

**Ranks (Q-4), the owner's.**

| | Rank |
|---|---|
| H0 | the preferred reading of the address |
| H1, H2 | high priority, same rank |
| H3 | medium priority, open |
| H4 | low priority, open |
| H5 | rejected within the scope actually analysed |
| H6 | low priority, open — keeping in particular the residual risk of concurrent ordinary writes |
| `sub_82050908` | the priority localisation lead; no causal attribution before M4/M5 |

H7 to H9 are not ranked by this answer. **`BUG-007` stays open and critical.**
