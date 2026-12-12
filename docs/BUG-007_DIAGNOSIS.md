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
| the address | guest `0x00000004`, host `0x0000000100000004` — `virtual_membase_ + 4`. **A null pointer dereferenced at offset 4** |
| so the defect is | in the **guest-visible state**, not in this handler. Nothing here is a bug of the exception path |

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

## 4. The hypotheses that stand, ranked by the evidence for them — HYPOTHESIS

| | Hypothesis | Evidence for | Evidence against | Testable by |
|---|---|---|---|---|
| **H1** | **a non-deterministic race in the title's start-up**: the faulting thread reads a pointer another guest thread has not yet written, so it reads **zero** | the start-ups are **indistinguishable in the log**; it happens in **2 of 12** sessions with nothing of this campaign changed between them; the faulted value is **null**, not garbage; the fault lands in the **same millisecond** as a listener handle is returned; `BUG-001` has already shown this build varies between runs on identical bytes (F-061, F-062) | none found | repetition, and by locating the faulting instruction (§6) |
| **H2** | a **kernel export returning 0** which the guest then dereferences | the fault follows a kernel call by one millisecond, on the same thread | the call that precedes it, `XamNotifyCreateListener`, **returned a valid handle** (`F8000038`), not zero; and the same call succeeds in every quiet session | locating the faulting instruction, then reading which import it follows |
| **H3** | a defect of the **recompiled module's** own generated code | it is our code, and `0x00000004` is a plausible shape for a mis-recompiled load | the three known defects **pre-date patch 0011** (F-055), and nothing ties the storm to any patch; the module is byte-identical across all twelve sessions, so it cannot alone explain 2 of 12 | locating the faulting instruction and reading the generated code at that point |
| **H4** | an **uninitialised guest allocation** that happens to be zero only sometimes | consistent with 2 of 12 and with a null value | nothing specific supports it over H1, of which it is a variant | the same |

**H1 is the best supported, and it is not established.** Nothing here proves a race; what is proved is
that the difference between a storm and a quiet session is **invisible in everything this campaign
records**.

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

**What it requires, and it is the owner's privilege, not a code change**: **`perf` is not installed on
this machine** (`command -v perf` finds nothing), and `kernel.perf_event_paranoid = 2`, which **does**
permit sampling one's own processes. So the owner would add the kernel's `perf` to their NixOS
configuration and rebuild. **No SDK, binary, milestone or save is touched by that**, and no
instrumentation of the game is involved.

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

**It is not written yet**: the owner's arbitrage on E1 versus E2 comes first, and `perf` has to exist
before a script that calls it can be validated honestly.

---

## 7. What this diagnosis does **not** do

No correction of `BUG-007` is proposed for application — the owner reserved that. The entry stays
**open and critical**. The SDK, the binaries, the saves, the milestone and the configuration are
untouched; nothing was rebuilt or generated; the game was not run; no threshold was raised and no log
level lowered; and no other LOT-05C investigation was opened.
