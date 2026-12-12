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

## 3bis. The owner's four reserves of 2026-12-12, and what each changes here

| | The reserve | What it changes in this report |
|---|---|---|
| **R-26** | *"conserver le déréférencement de pointeur nul comme hypothèse tant que l'instruction fautive n'est pas identifiée"* | §1.1 called the null dereference established. **It is demoted to a hypothesis.** What is established is narrower: the **faulting address** is guest `0x00000004`, and the heap that address resolves to is not `kGuestPhysical`. That the *guest instruction* dereferenced a null pointer is the **natural reading and not a fact** — an access could reach that address by other arithmetic, and no instruction has been identified |
| **R-27** | *"ne pas écarter un défaut de recompilation dépendant de l'état ou de l'ordonnancement au motif que les binaires sont identiques"* | H3's counter-argument was exactly that. **It is withdrawn**: identical binaries exclude only a **deterministic** difference, as the owner already established for `BUG-001` (F-062). A recompilation defect that only fires in a particular interleaving or state is **fully compatible with 2 of 12**. H3 is **re-ranked beside H1**, not below it |
| **R-28** | *"ne pas écarter les effets secondaires d'un export noyau au motif qu'il renvoie un handle valide"* | H2's counter-argument was exactly that. **It is withdrawn**: a return value says nothing about what the call wrote, or failed to write, in guest memory. `XamNotifyCreateListener` returning `F8000038` does not establish that the structure the guest reads next was initialised |
| **R-29** | *"distinguer la cause de la première violation du mécanisme qui la répète"* | the two were reported together. **They are separated throughout from here on**: §1.2's fault loop is **the repeat mechanism, established**; the cause of the **first** violation is **unknown**, and every hypothesis in §4 is about the first violation only |

**Consequence for the whole report**: §1.2 (the loop) and §1.3 (what `0xF800002C` is) stand as
established. §1.1's *"a null pointer dereferenced at offset 4"* becomes **the leading hypothesis for
the first violation**, and the only established part of it is the address.

## 3ter. Upstream — what was asked, what could be done, and what could not

The owner named three revisions: **`d48a36c`**, **`8585745`**, **`5899c92`**, and *"les modifications
relatives à la synchronisation des opérations mémoire"*, to be checked for whether they touch paths
present in our pinned SDK.

| | |
|---|---|
| **the three revisions** | **NOT EXAMINED, and not obtainable here.** The SDK in the Nix store is a **tree export, not a git repository**; no Nix git cache holds the `rexglue-sdk` objects; our own repository does not contain them (`git cat-file -t` fails on all three). Fetching them means contacting `github.com/rexglue/rexglue-sdk`, which **the standing mandate forbids** — *"aucune communication avec CalinGraphics ni ReXGlue"* — and the owner's own restriction repeats it |
| **what would make the comparison possible** | the owner supplying the three **diffs or commit messages** themselves, which is them providing data and not the assistant communicating. The paths below are what each would have to be compared against |

**What was done instead, and it is the second half of the request**: the **memory-synchronisation
paths of our pinned SDK** were read, so that a comparison is immediate the moment the diffs exist.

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

**And a dispatch miss is not silent** (`instruction_dispatch.cpp:641`): it logs
`"Unimplemented: <opcode>"` at generation time **and emits a runtime trap**,
`REX_UNIMPLEMENTED(addr, opcode)` → `rex::ppc::UnimplementedInstruction(opcode)`.

### What that means for our own generated code — ESTABLISHED, on our own artefacts

| Measured in `private/generated` (364 `.cpp`, 382 MB) | |
|---|---|
| `REX_UNIMPLEMENTED` **traps** | **none.** The only two files naming the macro are the two precompiled headers that **define** it. **The title uses no instruction this recompiler lacks — including no `isync` at all** |
| barriers actually emitted | **149** `acq_rel` fences (`lwsync`) and **49** `seq_cst` (`sync`/`eieio`): the title **does** synchronise, and those barriers **are** emitted |
| reservation pairs | **627** reservation loads and **732** store-conditionals |
| and the reservation sequences are **serialised** | they sit inside `REX_ENTER_GLOBAL_LOCK` / `REX_LEAVE_GLOBAL_LOCK` regions — 629 and 734 occurrences. A flow-insensitive linear scan finds **5** reservation loads outside such a region; **that figure ignores control flow and is an upper-bound estimate, not a count** |

**So two tempting explanations die here, and are recorded as rejected**: *"the barriers are no-ops"*
(they are not) and *"a dropped `isync` lets loads be hoisted"* (**the title contains no `isync`**, and a
missing opcode would have left a loud trap in our own generated code).

**What survives as a narrow, named candidate**: `lwarx` lowering to an **unordered plain load**. Inside
a global-lock region that is harmless; the **5** estimated occurrences outside one are the only places
where it could matter, and **whether any of them is on the start-up path is unknown**. This is a
**hypothesis**, and under R-27 it is **not** dismissed because the binaries are identical — it is
exactly the shape of a state- or scheduling-dependent recompilation defect.

## 4. The hypotheses that stand, ranked by the evidence for them — HYPOTHESIS

**All of these are hypotheses about the CAUSE OF THE FIRST VIOLATION** — R-29. The mechanism that
repeats it is established in §1.2 and is not in question here.

| | Hypothesis | Evidence for | What was argued against it, and whether that still stands | Testable by |
|---|---|---|---|---|
| **H0** | **the guest dereferenced a null pointer at offset 4** | the address is guest `0x00000004`; the value is a small constant offset from zero, which is the shape of `ptr->field` with `ptr == 0` | **nothing argued against it** — but under **R-26** it stays a **hypothesis** until the instruction is identified. An access could reach that address by other arithmetic | §6, directly |
| **H1** | **a non-deterministic race in the title's start-up**: a pointer read before another guest thread publishes it | the start-ups are **indistinguishable in the log** (§3); **2 of 12** sessions with nothing changed between them; the fault lands in the **same millisecond** as a kernel call returns; this build is already known to vary between runs on identical bytes (F-061, F-062) | nothing | repetition, and by locating the instruction |
| **H2** | **a side effect of a kernel export**: `XamNotifyCreateListener` leaves a structure the guest reads next uninitialised, or writes it late | the fault follows that call by **one millisecond** on the **same thread**, and it is the thread's **only** prior logged act | *"the call returned a valid handle"* — **WITHDRAWN under R-28**: a return value says nothing about what the call wrote, or failed to write, in guest memory. **H2 is re-ranked level with H1** | reading that export's implementation against what the guest reads next — which needs the instruction |
| **H3** | **a recompilation defect of our own module, dependent on state or scheduling** | our generated code lowers `lwarx` to an **unordered plain load**, and an upper-bound estimate of **5** such loads sit outside a global-lock region (§3ter) | *"the module is byte-identical across all twelve sessions"* — **WITHDRAWN under R-27**: identical binaries exclude only a **deterministic** difference, exactly as the owner established for `BUG-001`. **H3 is re-ranked level with H1** | locating the instruction, then reading the generated code at that point |
| **H4** | **an uninitialised guest allocation** that happens to be zero only sometimes | consistent with 2 of 12 and with a null value | nothing specific supports it over H1, of which it is a variant | the same |
| ~~H5~~ | ~~a dropped `isync` or no-op barriers let a dependent load be hoisted~~ | — | **REJECTED on our own artefacts**: the barriers are **not** no-ops, the title contains **no `isync`**, and a missing opcode would have left a `REX_UNIMPLEMENTED` trap in our generated code — there is **none** | — |

**H0 is the leading reading of the address; H1, H2 and H3 are level with one another**, the two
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
| **never extend the close delay** | `end_capture` is called **first** inside `interrupt()` and at the end of the session, and it **kills** — `SIGTERM`, then `SIGKILL` — recording *"TERMINATED BEFORE ITS END … rather than delaying anything"*. Harness: the grace was not extended, the automatic stop happened at its usual 5 s, and **no perf process survived** |
| **keep addresses, host thread ids, mappings, build-ids, symbols** | `capture-raw-ips.txt`, `capture-threads.txt` (every host tid with its `comm` and state), `capture-maps.txt`, `capture-binaries.txt` (sha256 **in place of** absent build-ids, stated as such), and the report's symbols |
| **do not equate the most-sampled function with the faulting instruction** | the result file carries it in capitals, with the reasons: the samples include *the faulting instruction, the host's signal delivery, the exception dispatcher, the heap lookup and the logging of every line — any of which can dominate*. A symbol of the SDK or of libc says only that the **handling path** is hot |
| **three verdicts, the third concluding nothing** | *1 of 3 localised*, *2 of 3 reproduced but inconclusive*, *3 of 3 not reproduced* — and the third states **THIS CONCLUDES NOTHING**, **NOTHING IS RELAUNCHED AUTOMATICALLY** and **`BUG-007` STAYS OPEN AND CRITICAL**. The instrument also declines to decide between 1 and 2: *"the assistant does not decide that line"* |
| **everything in the private tree** | every file above is written under the run folder in `wc2010-port/private/`, and the validation's own evidence under `validation-runs/` (R-24) |

**Two further choices, stated because they are judgement and not requirement**: the configuration must
be **byte for byte the initial one** (the conditions of session 3, which stormed), and the **gamepad is
recorded and not required** — both storms had one and so did nine quiet sessions, so it is a condition
to record, never a cause.

**The session is not started. The owner's explicit authorisation to run the game is awaited.**

---

## 7. What this diagnosis does **not** do

No correction of `BUG-007` is proposed for application — the owner reserved that. The entry stays
**open and critical**. The SDK, the binaries, the saves, the milestone and the configuration are
untouched; nothing was rebuilt or generated; the game was not run; no threshold was raised and no log
level lowered; and no other LOT-05C investigation was opened.
