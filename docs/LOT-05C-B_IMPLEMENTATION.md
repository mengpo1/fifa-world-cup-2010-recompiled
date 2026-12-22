# LOT-05C-B — The owner's arbitrages carried out: the A-candidate, the B-candidate, and what waits on the owner's machine

**Date**: 2026-12-13. **Owner's mandate**: *"LOT-05C — Validation des arbitrages et poursuite du
travail"*, the same day, which validates the ten arbitrages of `docs/LOT-05C-A_SDK_STUDY.md` §13 and
orders the lot on. Recorded in `docs/DECISIONS.md` **F-093** (the arbitrages), **F-094** (the
A-candidate) and **F-095** (the B-candidate). **The owner's decisions and reserves R-41 to R-46
after the independent review (F-097) are treated in §13, which supersedes the figures and store
paths of §3 and §12 where they differ.** The verifications and trials that need the owner's
machine are prepared in **`docs/LOT-05C-B_LOCAL_MANDATES.md`** and **none of them is run**.

**`BUG-001` to `BUG-008` all stay open.** Nothing here has been run with the game; nothing here
shows any anomaly fixed. A build that passes its tests is not a functional validation.

---

## 1. Summary

| | |
|---|---|
| **A-candidate** | the eleven-patch SDK plus **six patches**: three diagnostics (0101 the first unclaimed fault with its context, 0102 the context of a refused heap release, 0103 the audio silence spliced in) and three back-ports (0104 = `87bf97d2`, 0105 = `4c26323f`, 0106 = `48846eeb`). Two flake attributes, the diagnostics alone and the whole. **Built in this lot's cloud environment with Nix: 1 693 tests, 1 684 passed, the five known failures, 4 skipped; the eleven new tests passed by name** |
| **what it leaves unchanged** | the nine-, ten- and eleven-patch SDKs keep their store paths (checked). The patches touch only the SDK's runtime sources and tests — no installed header, template or code generator — so **the game's generated text cannot change** (checked on the patches; confirmed on the owner's machine by M4 step 4). Identical text is **not by itself** identical compiled code (R-45): M4 step 5 checks the compilation conditions and the objects |
| **signal safety** | the part of 0101 that runs in the SIGSEGV handler allocates nothing, takes no lock, calls no logger, reads no guest memory and calls only async-signal-safe functions — **checked on the compiled objects** at every build, and exercised by a test that takes a real SIGSEGV in a child process (§4) |
| **what the first-fault report identifies** | not only the address read: the **host PC** with its module and file offset — from which the generated function, and so the **guest function**, is **inferred offline** when the PC is in the game's code — the guest `lr`, `ctr`, all 32 GPRs, up to 16 words of host stack, and the guest thread with its name (§4.3) |
| **B-candidate** | upstream **v0.14.0** as released, its own flake input and derivation, **independent** of the pin and of the A-candidate. Built and tested here: its **first sandbox build was refused by its own checks** and taught two corrections; the **second passed** — 4 522 tests, 4 509 passed, 0 failed, 13 skipped (§6.2). What the port needs on top of it ends in a **regeneration**, which is **not done** and needs the owner's authorisation |
| **camillerobin's port** (our edition) | read first, as asked. Its start-up wait in `sub_82050908` is **not copied** (§7): it is the closest public lead to `BUG-007`'s first violation, and only a PC from our own build can say whether it is ours |
| **local mandates** | M1 (arbitrage 1, read-only greps), M2 (the two graphics settings, before any correction), M3 (captures), M4–M5 (the two A-candidate builds and their sessions), M6 (the `/dev/shm` validation), M7 (a static read of `sub_82050908`) |
| **for the owner** | §10: the regeneration question, **answered** — A-candidate only (F-096) — and three questions grouped |

---

## 2. The arbitrages, and what each became

| | Arbitrage (the owner's words, abridged) | Carried out here | State |
|---|---|---|---|
| **1** | **A** — verify the generated code and the global lock on the owner's machine | the reads are prepared, with how to read each outcome | **M1, prepared, not run** |
| **2** | the three diagnostics, as independent, tested patches | 0101, 0102, 0103 — each applies alone, each has its tests | **done**, built and tested in the cloud |
| **3** | **A** — targeted back-ports of `87bf97d2` and `4c26323f` | 0104, 0105 | **done**, built and tested |
| **4** | log the first violation's context once; keep the existing thresholds | 0101 records once, counts every one, and **the handler still returns and the instruction is re-executed**: behaviour unchanged | **done** |
| **5** | an independent B-candidate on v0.14.0 | `rexglue-sdk-candidate-b`, its own input | **SDK built and tested in the sandbox** (§6.2); the port on it is **not** built (§6.3) |
| **6** | the comparative trials of the graphics settings | prepared as one session per setting, before any correction | **M2, prepared, not run** |
| **7** | captures for `BUG-002` and `BUG-003` | prepared; a capture is game data and stays on the machine | **M3, prepared, not run** |
| **8** | defer the code generator's corrections | nothing of the generator is touched, and a check refuses any patch that would | **applied** |
| **9** | choose the macOS SDK after comparing the candidates | recorded in `docs/LOT-06_MACOS_PREPARATION.md` §0; nothing decided | **open**, after the comparison |
| **10** | back-port `48846eeb`, with a specific validation | 0106, with its tests; the validation on the machine is prepared | **done** in the SDK; **M6** prepared |

The complementary instructions are each answered in the section that concerns them: signal safety
§4.2; *the faulting context, not only the address* §4.3; camillerobin first and its wait not copied
§7; haze and blur apart, settings before fixes M2; the current candidate and the milestone kept
whole §3.3; A and B independent §6.1; *a vanished message is not a fixed cause* §9 and every mandate.

**A conflict, signalled before acting** (standing instructions, last paragraph): the roadmap's LOT-05C
entry said *"move the SDK from `bd833a2` or add a patch to it"* was out of scope. The owner's
arbitrages 2, 3, 5 and 10 supersede it explicitly for this lot, and nothing here moves the pin or
the eleven patches: the candidates are **new** builds beside them. Recorded in the roadmap.

---

## 3. The A-candidate

### 3.1 The patches

`patches/rexglue-sdk-candidate-a/README.md` describes each patch; each file begins with its own
description.

| | Files | Lines | Tests added |
|---|---|---|---|
| 0101 the first unclaimed fault | 12 | +1 011 | 4 (5 after R-41, §13) |
| 0102 a refused heap release | 6 | +246 | 3 |
| 0103 the audio silence | 7 | +246 | 2 |
| 0104 `87bf97d2` | 2 | ±2 | — (one comparison per backend; see §5) |
| 0105 `4c26323f` | 1 | +4 −5 | — |
| 0106 `48846eeb` | 6 | +211 | 2 (4 after R-43, §13) |

Each applies **alone** on the eleven-patch tree and **in sequence** (`git apply --check` and
`patch --dry-run`, both ways), so one diagnostic can be withdrawn without touching the others.

### 3.2 The builds

| Flake attribute | Store path (this lot's evaluation) | Patches |
|---|---|---|
| `rexglue-sdk-candidate-a-diag` | `/nix/store/02knrhp6b2xkbni8z1pjr1xm48bgj9xi-rexglue-sdk-0.10.1-candidate-a-diag` | eleven + 0101–0103 |
| `rexglue-sdk-candidate-a` | `/nix/store/ffsfyk7rrsb605rl21vipphhnf20wxz5-rexglue-sdk-0.10.1-candidate-a` | eleven + 0101–0106 |

`nix/rexglue-sdk-candidate-a.nix` **overrides** the eleven-patch derivation rather than editing
`nix/rexglue-sdk.nix`, whose strings the three existing store paths are derived from. Its phases:

| Phase | Check |
|---|---|
| after patching | `tools/check_candidate_a.py source --expect full|diagnostics`: the three diagnostics are wired at their call sites; the back-ports are in place for `full`, and **absent** for `diagnostics` — so the diagnostic build cannot silently carry a correction |
| after compiling | `tools/check_candidate_a.py objects`: the undefined symbols of the three objects whose code runs in the signal handler are on an allow-list (§4.2) |
| tests | the eleven-patch figures plus the added tests — **1 693 / 1 684 / 5 known failures / 4 skipped** for the full candidate, 1 691 / 1 682 for the diagnostic one — checked by `tools/check_ctest.py`, then by `tools/check_test_verdicts.py` with **every added test required by name** |
| record | `share/rexglue-sdk/patch-set.txt` lists the eleven patches then the candidate's; `tools/check_sdk_variant.py --expect candidate-a|candidate-a-diag` reads it |

**Measured in this lot's cloud environment, before the review's corrections (§12)** — the full
candidate, `nix build .#rexglue-sdk-candidate-a`, then at
`/nix/store/a7jr9prnvvxb05vkg0qdr7697rrdq995-rexglue-sdk-0.10.1-candidate-a`: the source check passed, the object check passed (4, 16 and 2 undefined
symbols, none refused), the test run *"OK: 1693 tests, 1684 passed, 5 failed as expected, 4
skipped; the log and the JUnit report agree"* and *"16 required test(s) passed"*;
`check_sdk_variant.py --expect candidate-a` accepts the result and `--expect eleven` refuses it. The
diagnostic variant has **not** been built here: its figures (1 691 / 1 682) are derived from the
full one's, and CI is their first measurement. The corrected candidate (the paths in the table) is
rebuilt after the corrections, §12. Before that, the same six patches were
built outside Nix on the pin and their full suite run (1 693 tests, the same figures).

### 3.3 What is not disturbed

* `tools/check_sdk_variant.py --evaluate`: the nine- and ten-patch references at their recorded
  paths. `tools/check_candidate_a.py evaluate`: the eleven-patch SDK still at
  `/nix/store/wdj0wmbh3l62fyc9zcnpin99b95q31p0-rexglue-sdk-0.10.1-eleven`, the one the current Linux
  candidate was built against (`nix/candidate-sdk.json`), and each candidate a path of its own.
* `tools/check_candidate_a.py patches`: every file the six patches touch is under `src/` (not
  `src/codegen/`) or `tests/`. The generated code includes, through its precompiled header, 64 of
  the SDK's installed headers; none is touched, nor any template, nor the generator. **So the
  generated text cannot change** — which M4 still confirms with `tools/compare_generated_trees.py`
  on the owner's machine, because the build re-runs the generator. *(Wording corrected under R-45:
  this section first said the objects "cannot differ" either. They also depend on the compiler,
  its flags and the installed headers as built; §13.5 and M4 step 5.)*
* The milestone, its tag and its folder; the current candidate; `flake.lock`'s existing inputs
  (only `rexglue-src-v0140` is added, §6).

---

## 4. Patch 0101 — the first unclaimed fault, in the signal handler

### 4.1 Where it sits

At the pin a SIGSEGV or SIGILL goes through `ExceptionHandlerCallback`
(`src/core/exception_handler_posix.cpp`), which offers it to each registered handler — the guest
memory's access-violation handler first. When none claims it, the callback **returns**: the
faulting instruction runs again, faults again, and that loop is `BUG-007`'s storm. 0101 adds one
call **after** that loop, on the unclaimed path only. It does not change whether a fault is claimed,
and it does not stop the loop (arbitrage 4).

### 4.2 Safety in the signal handler — the owner's question, answered from the code

**Established, by reading and by the compiled objects:**

| Requirement | How it is met | How it is checked |
|---|---|---|
| no allocation | fixed-size static buffers: the report (2 KiB of text), a 4 KiB `/proc/self/maps` window, 16 stack words | `objects` check: no `malloc`, `operator new`, `std::string` |
| no lock | a single `std::atomic<int>` state machine (0 idle → 1 writing → 2 recorded → 3 logged), taken by compare-and-swap: one thread records, every other faulting thread only increments a counter | `objects` check: no `pthread_mutex_*`, no `std::mutex` |
| no logger | the handler writes the report with `write(2)` to stderr. The log line comes **later**, from the vsync thread, in normal context (`LogPendingReport`) | `objects` check: no spdlog, no `fmt` |
| only async-signal-safe calls | `open`, `read`, `close`, `write`, `syscall(SYS_gettid)` — all on POSIX's list — plus `memcpy`/`memset`, `__errno_location`, the stack protector, and two thread-local reads (`current_thread_id()`, `ThreadState::Get()`) | the allow-list of `tools/check_candidate_a.py objects`, run at every build: 4 + 16 + 2 undefined symbols, all allowed |
| `errno` preserved | saved on entry, restored on exit | the real-signal test checks it |
| re-entrancy | the state CAS makes a second fault — on another thread, or a SIGILL during the SIGSEGV — a count, never a second writer | a test with threads faulting together: one report, every fault counted |
| no guest memory read | the guest snapshot copies registers from the faulting thread's own `ThreadState` (host memory), never a guest address | by reading; the snapshot provider is 2 undefined symbols |
| the thread's name | **not** looked up in the handler: the object table takes a lock. It is resolved when the report is logged, from the vsync thread | by reading |

**What the handler reads that could itself fault**, and why it does not: up to 16 words at the host
stack pointer, **copied only from the mapping `/proc/self/maps` gives for the stack pointer and never
past its end** (so a fault near the top of a thread's or fiber's stack cannot run off it; outside
Linux no word is copied); the thread-local `ThreadState`
pointer (static TLS of `librexruntime`, allocated at load); `/proc/self/maps` through `read(2)`. A
fault **inside** the handler would be fatal — SIGSEGV is blocked while it runs — so these are the
reads to watch; none follows a pointer from guest memory.

**Pre-existing hazards of the pin's handler path, recorded, not introduced and not corrected**: the
registered handlers already run in signal context, and the guest memory's access-violation callback
takes the global critical region and can log through the logger — neither is async-signal-safe.
That is the pin's design (and Xenia's); it is the same with or without 0101, and changing it is not
in any arbitrage.

**Tested with a real signal**: a unit test forks a child, installs the real exception handler and
a test handler that leaves the first fault unclaimed and claims the second, touches a `PROT_NONE`
page, and checks: the handler ran twice and the read completed; `errno` is unchanged; one report is
recorded, with the faulting address, the access kind and the signal; on Linux, the host thread id,
the PC inside the mapping named `unit_tests` (base name only) and between 1 and 16 stack words; the
guest snapshot's `lr` and `r3`; the report text on stderr, **and nothing more after it**; and the
logged form is produced once and only once. **What it does not check**: the thread's name in the log
line (the describer is called, its text is not read back), and a second **unclaimed** fault (the
second fault is claimed; the case of threads faulting together, counted and not reported again, is
a separate test on the state machine).

### 4.3 What the report identifies — the faulting context, not only the address

| Field | What it gives |
|---|---|
| host PC, module, file offset | the exact host instruction. **If the PC is in the game's own binary**, the offset, symbolised offline on the owner's machine (M4), names the generated function, whose name **is** its guest address (`sub_XXXXXXXX`): the guest function that faulted is **inferred** this way, it is not recorded as such. If the PC is in an SDK library (a helper the generated code called), it names that helper, and the guest side comes from the registers |
| faulting address, access kind | what was read or written (for `BUG-007`, `0x00000004` plus the guest base) |
| guest `lr`, `ctr`, `r0`–`r31` | the guest link register: the return address of the thread's **last** `bl`, which is the faulting function's caller only if that function has made no call of its own before the fault; and the register that held the null base — which object it was |
| up to 16 words of host stack | return addresses above the fault. Only those inside the PC's own mapping are printed relative to it; the others are absolute addresses, which **cannot be symbolised** afterwards under address-space randomisation unless the process's mappings are known. A limit, recorded |
| guest thread id and name | which guest thread — LOT-05B saw `0xF800002C` |
| a running count | how many unclaimed faults followed, so the storm stays measurable |

**What it does not do**: it does not make `BUG-007` recur — nothing does (F-083) — and it says
nothing on a session without an unclaimed fault. Windows is not wired (`exception_handler_win.cpp`
is unchanged), and on macOS the module lookup (`/proc/self/maps`) and the thread id are Linux-only:
the report there would carry the PC without its module. Neither platform was built here.

---

## 5. The other patches

| | What it does | Linux | Windows | macOS |
|---|---|---|---|---|
| **0102** | after the existing `BaseHeap::Release failed …` line, which is **kept**, a `[heap-release]` line with the region, its state and protection, the guest thread and `lr`, and the host call chain (`backtrace` + `dladdr`, module basenames and offsets — no folders). Detail for the first 64, a count every 1 000 | built, tested | compiles without the host call chain (`#if !_WIN32`); not built here | same code as Linux, not built |
| **0103** | in SDL's audio callback, atomic counters count the silent chunks spliced in after the first real buffer; the audio worker logs `[audio-underrun]` at most every 5 s and only if silence was spliced; totals at shutdown | built, tested | the same SDL path; not built | same; not built |
| **0104** `87bf97d2` | `!=` → `==` in the condition that picks the conversion on a transfer between an 8888 and a gamma render target, in the Vulkan (`render_target_cache.cpp:3511` at the pin) and the Direct3D 12 (`:3047`) caches. At the pin a gamma target stored as linear unorm16 got the conversion in the wrong direction | built; no test (a GPU-side path), the source check sees it | the D3D12 half **was never compiled** here, like 0010's and 0011's Windows halves | Vulkan (MoltenVK) half, as Linux |
| **0105** `4c26323f` | `DeliverAPCs` no longer frees an APC after delivery: an APC the title queued lives in the title's memory, and the pin freed it with the system heap. APCs the SDK queues itself use the dummy kernel routine and are unaffected | built | same code | same code |
| **0106** `48846eeb` | the guest memory's shared-memory object is named `xenia_memory_<pid>_<16 hex>`; at start-up the names of **that** form whose process no longer exists are removed. Old-form names (`xenia_memory_<ticks>`) are **never** touched. PID ≤ 0 is never taken for dead | built, 2 tests | **unchanged**: Windows keeps the pin's name (`#if REX_PLATFORM_WIN32`) | the new name is created, but the pin's `MakeShmName` folds any name over 30 characters into a hash for macOS's 31-character limit (`src/core/memory_posix.cpp:76`), so the process id is not visible there and **no** clean-up is attempted — as upstream. Not built |

**Hypotheses, not findings**: that 0104 bears on `BUG-003`'s haze, that 0105 is the source of
`BUG-008`'s line (the freed address would not be a region start of the system heap — the exact text
of the line), and that 0103's counter will see `BUG-001`'s crackle. Each is tested by a mandate.

---

## 6. The B-candidate — ReXGlue v0.14.0

### 6.1 Independent by construction

| | |
|---|---|
| source | a **new** flake input, `rexglue-src-v0140`, at `54dc932a01b044847f022810a6abbb9d4f8ca4d4` (the tag v0.14.0) with its submodules. `flake.lock` gains that node; **the `nixpkgs` and `rexglue-src` nodes are byte-identical** |
| derivation | `nix/rexglue-sdk-candidate-b.nix`, a file of its own: it imports nothing of the pin's derivation and carries **no patch** — none of the eleven applies to v0.14.0 (`docs/LOT-05C-A_SDK_STUDY.md` §5) |
| name | `rexglue-sdk-0.14.0-candidate-b`; its `patch-set.txt` is one line naming the release, and `tools/check_sdk_variant.py --expect candidate-b` recognises it and refuses it as anything else |
| figures | its own, measured on this release (§6.2), in `nix/rexglue-sdk-candidate-b-figures.nix` |

### 6.2 Built and measured

F-008 redone: v0.14.0 still ships the VMX128 binutils in `tools/binutils`, still generic Linux
binaries, so they are made runnable the same way; the path is now overridable
(`REXGLUE_PPC_BINUTILS_DIR`) but no stock binutils has VMX128. Two changes of the release matter for
a faithful test run, and both are handled: **the test programs are no longer in the default target**
(they are built by `rexglue_tests`, otherwise ctest lists one placeholder per program) and **the PPC
instruction tests are off by default** (`REXGLUE_BUILD_PPC_TESTS`), so the derivation turns them on.

F-009 redone: **the five failures the pin is known for do not occur** (v0.11.0 fixed them);
the figures below have **no** expected failure.

| Run | Where, as whom | Tests | Passed | Failed | Skipped | Verdict |
|---|---|---|---|---|---|---|
| 1 | outside Nix, this environment, **as root** | 4 522 | 4 508 | 0 | 14 | the suite's own figures, used to write the first expectation |
| 2 | **Nix sandbox**, build user `nixbld` — as in CI | 4 522 | 4 508 | **1** (`install_sdk_times`) | 13 | **refused by the derivation's own checks** — as it should have been |
| 3 | Nix sandbox, after the two corrections below | 4 522 | **4 509** | 0 | 13 | **accepted**: *"OK: 4522 tests, 4509 passed, 0 failed as expected, 13 skipped, 1 name(s) shared as declared"*, the 13 skips the named ones, every family counted; `check_sdk_variant.py --expect candidate-b` accepts the result, `/nix/store/sbya74qxhll6dsvgj1x9gd5iz46dy4lp-rexglue-sdk-0.14.0-candidate-b`. CI is the second measurement |

**What run 2 showed, and what was done about it:**

* **Two skips depend on the user.** As root, *"A read only folder is not writable"* is skipped and,
  root being allowed a privileged port, so is *"… the host refuses binds the port 10000 above it"*.
  As an unprivileged user both run and pass, and *"… the host allows keeps the port"* is skipped
  instead. The expected figures are now the sandbox's — **13 named skips** — and the file records
  both measurements.
* **`install_sdk_times` failed**: *"The install holds only 68 files"*. The test installs the build
  tree with `cmake --install --prefix <folder of its own>`; the nixpkgs CMake hook had configured
  every install folder as an **absolute** path into `$out` (the log shows
  `-DCMAKE_INSTALL_INCLUDEDIR=/nix/store/…-rexglue-sdk-0.14.0-candidate-b/include`), which a
  `--prefix` cannot move, so only `lib/` (already relative here, as for the pin) reached the test's
  folder. **Cause identified from the log, correction made** — the derivation now passes relative
  folders — **and confirmed by run 3**, where the test passes. The test is **not** listed as an
  expected failure, and will not be to make a run pass.

Two further properties of the suite, handled: **no** expected failure (F-009 redone: the pin's five
are fixed upstream), and **one name shared by two different tests** (§8).

### 6.3 What is not done, and why

Stage C6 of the study — what makes the **port** run on v0.14.0 — is **not started**:

| | Why it waits |
|---|---|
| `pc/src` and `pc/CMakeLists.txt` re-targeted to v0.14.0's `REX_TITLE_APP` / `REX_SETTING` | it can only be compiled against generated code, which is not in the cloud |
| 0006's guest-side frame limiter, 0008, 0007's overlay, 0011's tests | each has to be **rewritten** for v0.14.0 (no equivalent upstream for 0008 and 0006's guest side) and validated against the game |
| **the regeneration** | v0.14.0's generator writes different code (§6.4). **A generation of guest code needs the owner's explicit authorisation**, and none has been given for the B-candidate. It is asked in §10 |

### 6.4 Its specific risks

* **`REX_ENTER_GLOBAL_LOCK` is no longer a mutex** at v0.14.0 (`docs/LOT-05C-A_SDK_STUDY.md` §4,
  §6): the B-candidate changes how reservation sequences are serialised. One more reason it is
  compared with the A-candidate and never substituted for it.
* **Nothing of LOT-05B's measurements carries over** to it: a change in an anomaly on B cannot be
  attributed to one cause.
* What camillerobin needed beyond v0.11.0 for our edition (§7.3): the function-table base and the
  `XamAlloc` workspace are covered at v0.14.0; their EDRAM-wrap setting is **not upstream**, even on
  `development`.

---

## 7. camillerobin's Android port — read first, as asked

`camillerobin/wc10-recomp-android` at `4d1eab6` (2026-12-03). **Same edition as ours**: it accepts
only `default.xex` `dce08ce3…6de287` and `fifadllzf.xex` `788474d3…736485`
(`docs/lot-05c-a/ports.md`). Its SDK is a vendored **v0.11.0** with its own changes. Read-only, no
contact.

### 7.1 Its three hooks

| Hook | Module | What it does | For us |
|---|---|---|---|
| `sub_82050908` | `default.xex` | waits up to **2 s**, in 1 ms sleeps, until fields `+76` and `+80` of its argument are non-zero, then calls the original. Its comment: a worker started early sometimes beats the main thread *"and reads guest address 4"* | **the closest public lead to `BUG-007`'s first violation**. Not copied — §7.2 |
| `sub_82658B88` | `fifadllzf.xex` | frame pacing: sleeps until 0.3 ms before the deadline instead of spinning; **changes the cinematic divisor 40 → 120** (cut scenes at a faster tick) | a behaviour change for a phone's power budget; the divisor change alters cut-scene pacing. Not relevant to an anomaly of ours; not proposed |
| `sub_82724130` | `fifadllzf.xex` | sleeps 50 µs between polls of the ring-buffer wait | a CPU saving; not an anomaly of ours |

The two `fifadllzf` addresses are in **our** edition too (same image); they are recorded, not
transposed into anything.

### 7.2 Why its wait is not reproduced

* It **hides** a race by sleeping: on a slow start the worker still wins after 2 s, and the fault comes
  back, rarer — which would make `BUG-007` harder to observe, not fixed.
* Its 2 s and 1 ms are **arbitrary**; nothing in the title says the console's scheduling guarantees
  the order.
* **Nobody has shown that `sub_82050908` is our fault site.** `BUG-007` occurred twice in twenty
  starts on our build, and the guest thread is known (`0xF800002C`) but not the function. Only the PC
  0101 records can land it (M4), and M7 prepares the static reading that would confirm or close the
  lead.
* If it **is** our site, the correction is designed for our build — waiting on the actual condition
  the main thread sets, for instance — and put to the owner, not copied.

### 7.3 Its SDK, against ours and against v0.14.0

| Its change (on v0.11.0) | At the pin | At v0.14.0 |
|---|---|---|
| `function_table_base` | our patch 0003 | upstream equivalent (`55ef3ecc`) |
| `XamAlloc` through the title's workspace | not present | **covered**: the title state looks up `workspace_` on each call |
| `edram_wrap_render_targets` (default on; theirs off fixes *black* replays and half-time) | not present (`pipeline/render_target/cache.cpp:604`–`654`, no setting) | **not present**, nor on `development` |
| `readback_resolve_max_bytes` | not present | not present |
| an audio pacer that spreads SDL callbacks | not present | not present |
| background suspension | Android-only | — |

Their EDRAM-wrap symptom is a **black** screen, not haze or blur; the scenes overlap (replays). It is
a lead for `BUG-003`'s **blur** only, needs code at the pin, and is **not** in any arbitrage: it is
recorded for the owner, not done.

---

## 8. CI

`.github/workflows/linux.yml`, job `checks`: `check_candidate_a.py patches` and `evaluate`. New job
`candidate-a`, one matrix entry per variant: `nix build` (with the derivation's own source, object
and test checks), then `check_sdk_variant.py --expect <variant>`. New job `candidate-b`: the same for
v0.14.0. The rule of arbitrage 13 applies to every job: no automatic retry, one manual re-run for
F-042 alone (a pin test; whether v0.14.0 still has that race is not known).

The tools: `tools/check_candidate_a.py` (four checks of the A-candidate) and
`tools/check_ctest_runs.py` (the B-candidate's test-run check, §6.2) are new, each with its tests
(`tools/test_check_candidate_a.py`, `tools/test_check_ctest_runs.py`), registered with
`tools/run_tool_tests.py`; `tools/check_sdk_variant.py` knows the three new variants and its tests
cover them. **All fourteen tool tests pass** here, `test_rebuild_milestone.py` with the bubblewrap of
the nixpkgs revision `flake.lock` pins, as in CI.

**Why a second test-run checker**: v0.14.0 has two different tests with the same name
(`unit.a text prompt returns the accepted text`, in `tests/unit/ui/prompt_dialog_test.cpp` and
`tests/unit/ui/ui_system_test.cpp`). `tools/check_ctest.py` keys the JUnit report by name, sees one
case fewer than ran, and refuses a complete run. It **cannot be changed**: `nix/rexglue-sdk.nix`
names it, so its bytes are part of the three recorded SDK store paths. `check_ctest_runs.py` makes
the same checks test by test, requires the two records to hold the same names **as many times
each**, and requires every shared name to be **declared** with its exact count; its verdict list
names a shared test by its ctest number so that `check_test_verdicts.py` can still read it.

---

## 9. The anomalies

**All eight stay open.** What this lot adds to each is an instrument or a hypothesis to test:

| | Added | Tested by |
|---|---|---|
| `BUG-001` | 0103's counter | M4/M5, three sessions at least |
| `BUG-002` | — | M3 (capture) |
| `BUG-003` | 0104; the two settings | M2 first, then M5; M3; haze and blur judged apart |
| `BUG-004`, `BUG-005`, `BUG-006` | nothing | — |
| `BUG-007` | 0101 | M4/M5 (only a recurrence says anything), M1, M7 |
| `BUG-008` | 0102, 0105 | M4 then M5: the line's count and callers, before and after 0105 |

---

## 10. For the owner — one authorisation, and grouped questions

**The authorisation the work stopped on — answered.** Building any candidate of the port on a new
SDK **re-runs the code generator** (the build's own rule). Asked whether the guest code may be
generated again, **the owner chose, on 2026-12-13, "Candidat A seulement"** (F-096): regeneration is
authorised for the A-candidate's two builds, in new private trees, **on the condition that M4's
identity check finds the generated code identical**; **not** for the B-candidate, whose port is
therefore not written for now.

**Questions, none blocking what is done** — *answered by the owner on 2026-12-13 (F-097): 1 yes,
in the order M1, M7, M2, M3; 2 prepared now, but as an experimental patch outside the A-candidate,
off by default (§13.2); 3 unchanged; 4 deferred to the Windows validation after LOT-06.*

1. **M1 to M3** use only the current candidate: may they be run in that order, each launch on your
   word as in LOT-05B?
2. **The EDRAM wrap** (§7.3): record it as a later lead for the blur, or prepare it now as a
   setting on the A-candidate (a new patch, so an extension of arbitrage 3)?
3. **The B-candidate's port** (§6.3): by the owner's answer above, it waits; reopened when the owner
   decides, presumably on M4/M5's results.
4. **Windows**: 0104's D3D12 half joins 0010's and 0011's in the list of what has never been
   compiled. Keep it on that list until the Windows check after LOT-06?

---

## 11. Limits

* **Nothing was run with the game**, by instruction and by necessity: no copy of it, no generated
  code, no GPU in the cloud.
* **Windows and macOS were not built.** The platform columns of §4.3 and §5 are from reading.
* The object check reads undefined symbols; it cannot see a non-safe operation done inline (a
  `std::string` constructed in a header-only way would show as `operator new`, which it would catch;
  a raw read through a bad pointer would not). §4.2's reading covers that.
* 0101's report is only as good as the next storm: if `BUG-007` does not recur, the lot learns
  nothing about it, and that is not a sign of a fix.
* The B-candidate's figures were measured on this environment; CI is the second measurement.

---

## 12. The independent review

An independent review of the whole change (code, Nix, CI, tools, documents) was made by a separate
agent with no part in writing it, before publication. **Verdict: favourable with reserves; no
blocking finding; three major and nine minor.** Each is treated:

| | Finding | Treatment |
|---|---|---|
| 1 | major — the B-candidate's skips were measured as root and would not hold in the sandbox | **confirmed** by run 2 (§6.2); figures re-measured in the sandbox; both recorded |
| 2 | major — the documents called builds *done* that were not (B, `-diag`, "in CI") | corrected everywhere: B built only once its sandbox run passed, `-diag` measured by CI first, nothing said of CI before it ran |
| 3 | major — §4.2 described the real-signal test beyond what it checks | the test was **extended** (module name `unit_tests`, stack words, nothing more on stderr, Linux-only fields guarded) and §4.2 now says exactly what it checks, and what it does not |
| 4 | minor — the report does not record the guest function; `lr` is not always the caller; stack words outside the PC's module cannot be symbolised later | §4.3 and the anomaly register reworded as inferences and limits. Resolving each stack word with `dladdr` when the report is logged is **not done**: recorded as a possible improvement |
| 5 | minor — `SIGBUS` does not exist on Windows, in a file every platform compiles | guarded with `#if defined(SIGBUS)` |
| 6 | minor — the real-signal test would fail on macOS (Linux-only fields) | those expectations are under `__linux__` |
| 7 | minor — the 16-word stack copy was not bounded to a known mapping | the copy is now limited to the stack pointer's own mapping, never past its end; nothing is copied where the mapping cannot be read |
| 8 | minor — a patch comment named a tool that does not exist | corrected to `tools/check_candidate_a.py objects` |
| 9 | minor — the patch-scope check read only `diff --git` lines; GNU patch writes what `+++` names | the check reads `---`/`+++` lines too, with a test of a disguised patch |
| 10 | minor — `check_ctest_runs.py` compared names and verdict counts separately: a swap passed | it compares (name, verdict) pairs; a test of a swap is added |
| 11 | minor — "each patch carries its tests"; "a name of another program is never removed" | README and M6 made exact (0104/0105 have no test; another ReXGlue program's dead names are removed too) |
| 12 | minor — `candidate-a-diag`'s figures are derived, never measured | said in F-094 and §3.2; CI is its first measurement |

**After the corrections**: the six patches still apply alone and in sequence; the eleven candidate
tests pass (outside Nix, on the corrected tree); the object check passes (4, 17 and 2 undefined
symbols, none refused); the fourteen tool tests pass.

**The corrected builds, measured twice — in this lot's cloud environment and in CI** (run 49133488084
and its pull-request twin, commit `5d78360`, every job successful at its first attempt, no occurrence
of F-042):

| Build | Store path | Test run |
|---|---|---|
| `rexglue-sdk-candidate-a` | `/nix/store/ffsfyk7rrsb605rl21vipphhnf20wxz5-rexglue-sdk-0.10.1-candidate-a` | 1 693 tests, 1 684 passed, 5 failed as expected, 4 skipped; 16 required tests passed |
| `rexglue-sdk-candidate-a-diag` | `/nix/store/02knrhp6b2xkbni8z1pjr1xm48bgj9xi-rexglue-sdk-0.10.1-candidate-a-diag` | 1 691 tests, 1 682 passed, 5 failed as expected, 4 skipped; 14 required tests passed — **now measured**, no longer derived |
| `rexglue-sdk-candidate-b` | `/nix/store/sbya74qxhll6dsvgj1x9gd5iz46dy4lp-rexglue-sdk-0.14.0-candidate-b` | 4 522 tests, 4 509 passed, 0 failed, 13 skipped |

In each, the source and object checks passed and `check_sdk_variant.py` recognised the variant. The
same store paths in both places: the derivations are what was built.

---

## 13. After the review: the owner's decisions and reserves R-41 to R-46 (F-097)

**Date**: 2026-12-13, evening. The owner, after the independent review (*"favorable avec
réserves"*) and their own check of CI runs 79 to 84 and of the SDK figures, decided four things and
set six reserves (`docs/DECISIONS.md` F-097). Everything below was done **in the cloud**; nothing
was run with the game, nothing is merged, the milestone and the current Linux candidate are not
touched, and **`BUG-001` to `BUG-008` stay open**. Where this section differs from §3 and §12, it
supersedes them.

### 13.1 The decisions

| Decision | Where it is carried |
|---|---|
| M1, M7, M2, M3 authorised, **in that order**, on the owner's machine | the head of `docs/LOT-05C-B_LOCAL_MANDATES.md`. Run by the owner, not from here |
| the experimental EDRAM patch, separate, off by default, outside the A-candidate, neither launched nor turned on | §13.2 |
| 0104's D3D12 validation deferred to the Windows validation after LOT-06 | M5's table; `docs/LOT-06_MACOS_PREPARATION.md` |
| regeneration still for the A-candidate's **two variants only**; B excluded | F-096 unchanged; the experimental build is **not** a third variant (§13.2) |

### 13.2 The experimental patch 0201

`patches/rexglue-sdk-experimental/0201-let-the-last-render-target-stop-at-the-end-of-edram.patch`
adds an init-only GPU setting, `edram_wrap_render_targets` (camillerobin's name for theirs, BSD
3-Clause, credited in the new header `edram_wrap.h`). **The correction is inactive by default**:
the setting's default, `true`, keeps the SDK's behaviour — the last render target's EDRAM range may
wrap round to the first one's base — and only `false` stops it at the end of EDRAM. The call site in
`render_target/cache.cpp` now calls a pure function, `LastRenderTargetEndTiles(base, wrap)`, which
for `true` returns exactly the former expression (`kEdramTileCount + base`, all `uint32_t`) — read
by the reviewer as well — and for `false` what camillerobin's branch returns. It is shared by both
GPU backends.

| | |
|---|---|
| **outside the A-candidate** | its own folder and numbering (02NN; `check_candidate_a.py patches` ties each folder to its numbering); the A-candidate's builds run `check_candidate_a.py source` **without** `--experimental-edram`, which refuses a source that carries it |
| **its own build** | `rexglue-sdk-experimental-edram`: the eleven patches, the A-candidate's six, then 0201. Its source check requires the setting with `true` as default; its test run requires the A-candidate's tests and 0201's own by name; `check_sdk_variant.py --expect experimental-edram` recognises it by its patch set |
| **not done** | no launch, the setting is not turned off, and the port is not built against it: the regeneration authorised for the A-candidate's two variants does not extend to it |
| **what it bears on** | `BUG-003` only as a **weak lead**: camillerobin's symptom is a **black** screen (half-time, replays, training ground), not haze or blur |

### 13.3 R-41 — the stack words of 0101

0101 now records whether the `/proc/self/maps` line holding the stack pointer is readable (`r` in
its permissions), and copies only as many words as that mapping holds above the stack pointer, at
most 16, **none** when the mapping is not found, not readable, or the pointer is not 8-aligned
(`StackWordsToCopy`, pure arithmetic in the signal half: no allocation, no lock; the object check
still passes, 4, 18 and 2 undefined symbols, none refused). Tests: the pure function on readable,
`---p`, `-w-p` and unparsed lines with boundary and alignment cases; and, after the review, **the
handler's own path**, `OnUnclaimedFault` on a real `PROT_NONE` page (nothing copied, nothing
faults) and on a readable page three words from its end (exactly those three). The limits that
remain (a mapping changed by another thread between the read of maps and the copy; SIGBUS on a
file-backed mapping; guard regions absent from maps, but below the stack pointer) are written in
the header.

### 13.4 R-43 — 0106 narrowed

Only the exact form `xenia_memory_<pid>_<16 lowercase hex digits>` is recognised (decimal pid
greater than zero, no sign, no leading zero, at most ten digits; nothing after the sixteen digits).
A name is removed only when `kill(pid, 0)` says `ESRCH`; success or any other error (`EPERM`, a
process of another user; `EINVAL`) keeps it. A refused removal is skipped and the others go on.
Tests: fifteen malformed forms; the reading of `kill`'s answer (`ClassifyKill`: 0, `ESRCH`, `EPERM`,
`EINVAL`); live, unknown and dead names with an injected probe and a remover that **refuses the
first name it is asked to remove, whichever it is**, so that the two removals that follow prove the
loop goes on whatever the listing order (a review finding). The real `kill` and `shm_unlink` are
exercised only on this process's own name. The PID-namespace and PID-reuse limits are in the header
and in M6.

### 13.5 R-45 and R-44 — generated sources, compiled code, and the files set aside

**Identical generated text is not identical compiled code.** The objects also depend on the
compiler, its flags and definitions, and on every header the sources include — the SDK's installed
headers among them. The former wording (*"the objects … cannot differ"*) is withdrawn in §1, §3.3,
the patch README, the derivation's comments and `check_candidate_a.py`. M4 gains a step 5:

* **the SDK's installed interface** — compared here on the SDKs as built (below), and to be
  compared by the owner on the SDKs actually used;
* **the compilation conditions** — the same compiler, and the same command lines for the generated
  sources (`compile_commands.json`, each tree's folder replaced);
* **the objects** *(scope and pairing corrected on 2026-12-22, F-107: the whole build, and a declared
  folder read in the objects' names too)* — `tools/compare_object_code.py`, new, compares the port's objects pair by pair:
  every section's bytes, every relocation by place, type, symbol and target, and the symbol table;
  debug information, `.comment` and file symbols set aside. The review found that `__FILE__` (in
  the SDK's logging and assert macros, which the generated code uses) and inline SDK functions put
  the build folder and the SDK's store path into the objects' strings, which would have made two
  identical builds *different* and stopped M4 for nothing. The tool therefore compares string
  sections as lists of strings, reads the two folders given with `--path` as equal **in strings
  only**, and compares a relocation or symbol that points at a string by the string it points at.
  Its tests build real objects in two folders against a header in two folders, with `__FILE__` in
  both: different in strings only without `--path`, identical with it; and different again for a
  changed header value, a definition, an optimisation level, a constant, a changed string, a path
  in a data section, and an object on one side only.

**R-44**: M4 step 4 now names the three files `tools/compare_generated_trees.py` sets aside —
`codegen.stamp`, `codegen.build.stamp` and `codegen.d` — instead of "two".

**The installed trees, compared in the cloud** (the SDKs as Nix built them here): see §13.7.

### 13.6 R-42 — from a file offset to a symbol, and stderr

0101 reports the PC, and each stack word in the same mapping, as an **ELF file offset**: what a
signal handler can compute from `/proc/self/maps`. llvm-symbolizer and addr2line take the address
the linker gave, which differs by the `p_vaddr − p_offset` of the `PT_LOAD` segment holding the
offset. M4's former instruction (pass the offset to `llvm-symbolizer`) was **wrong** wherever the
two differ, and is replaced:

* `tools/fault_offset_to_address.py` reads the program headers itself (ELF32/ELF64, either byte
  order), converts offsets given on the command line or read from a saved `[unclaimed-fault]`
  report (the PC and every `module+` word), refuses an offset in no segment or in two overlapping
  ones, and prints the symboliser command for each;
* `tools/test_fault_offset_to_address.py` checks it on hand-built headers, and **end to end**: a
  small C program computes the file offset of one of its own functions exactly as 0101 does and
  prints it in the report's format; converted, **addr2line** names the function (and
  **llvm-symbolizer**, where installed — it was here), for a position-independent build and for a
  fixed-address one, where the offset and the address differ by `0x400000` and the raw offset names
  nothing. This runs in CI with every tool test.

**stderr**: 0101 writes its report to stderr from the handler at the moment of the fault, and to
the log later, from the vsync thread. `diag007.sh` lives on the owner's machine and **could not be
read from here**, so whether it keeps stderr is **not verified**: M4 now opens with that check, for
the owner, with a dummy that writes an `[unclaimed-fault]` line to stderr only and must find it in
the kept file after the watch has stopped it. A session does not start until it holds.

### 13.7 The builds, the checks, CI and R-46

**Built in this lot's cloud environment with Nix, after the review's corrections** (each build's
source check, object check and test-run checks passed; `check_sdk_variant.py` recognises each by
its patch set and refuses it as any other; `check_candidate_a.py evaluate` and
`check_sdk_variant.py --evaluate` find the nine-, ten- and eleven-patch SDKs at their recorded
paths):

| Build | Store path | Test run | Required by name |
|---|---|---|---|
| `rexglue-sdk-candidate-a-diag` | `/nix/store/1qd1na95lw02i035w38fmq08cy4lnkvz-rexglue-sdk-0.10.1-candidate-a-diag` | 1 693 tests, 1 684 passed, 5 failed as expected, 4 skipped | 16 (the 11 diagnostic tests and the eleven-patch SDK's 5) |
| `rexglue-sdk-candidate-a` | `/nix/store/8bsjj9irdrh4zlndr9497f5c55x7yaai-rexglue-sdk-0.10.1-candidate-a` | 1 698 tests, 1 689 passed, 5 failed as expected, 4 skipped | 21 (the 16 tests the six patches add, and the 5) |
| `rexglue-sdk-experimental-edram` | `/nix/store/09898jivypay2brdqlgi1gy70av8cb4p-rexglue-sdk-0.10.1-experimental-edram` | 1 699 tests, 1 690 passed, 5 failed as expected, 4 skipped | 22 (the 21 and 0201's) |
| `rexglue-sdk` (eleven patches, for the comparison below) | `/nix/store/wdj0wmbh3l62fyc9zcnpin99b95q31p0-rexglue-sdk-0.10.1-eleven` — the recorded path | its own checks, unchanged | — |

The tests the A-candidate adds: **0101 six**, 0102 three, 0103 two, **0106 five** (0104 and 0105
none). The five failures are the eleven-patch SDK's known ones; the object check reads 4, 18 and 2
undefined symbols, none refused.

**The installed trees, compared with the eleven-patch SDK** (R-45), each A variant and the
experimental build alike:

| Part of the SDK | Result | What it means |
|---|---|---|
| `include/` (1 169 files) | **identical**, byte for byte | the headers the generated code includes, through the precompiled header, are the same |
| `lib/cmake/rexglue/` (5 files) | **identical** once each SDK's own store path is read as the same | the same targets, include folders, definitions and link interface are exported |
| `lib/` static libraries (17) | **identical** | — |
| `libTracyClient.so`, `bin/rexglue` (the code generator) | differ only outside their code: `.text` and `.rodata` identical; `.dynstr` differs (each SDK's own store path in its run path) | the generator that re-runs in M4 is the same program |
| `librexruntime.so`, `librexgpu-xenos.so` | **differ** | where the patches are: the runtime the mandates measure |
| `share/rexglue-sdk/` | differ | the patch-set record and the expected verdicts, by design |

**What this establishes, and what it does not**: the SDK side of the compilation inputs of the
generated code is the same in the cloud builds. It does not show that the owner's two port trees
were compiled under the same conditions, nor that their objects are the same: that is M4 step 5,
on the owner's machine, and `DIFFERENT` there stops M4 whatever this table says.

**Tool tests**: sixteen, all passing (`tools/run_tool_tests.py`), two of them new
(`test_fault_offset_to_address.py`, `test_compare_object_code.py`), with the bubblewrap of the
pinned nixpkgs for `test_rebuild_milestone.py`, as in CI. `tools/check_no_game_data.py` passes.

**CI**: the job `checks` gains the experimental patch's scope check; the matrix of `candidate-a`
gains `experimental-edram`. The results of the run on the last commit, and the rewriting of PR nº
4's description with them (**R-46**), are recorded in the PR itself.

### 13.8 The independent review of this round

A separate agent, with no part in writing it, reviewed the change before publication. **Verdict:
favourable with reserves; nothing blocking; one major finding and eleven minor.** It confirmed that
the seven patches apply alone and in sequence and reproduce the SDK branches exactly, that the
protected files are untouched, and that 0201 with `true` is the former expression.

| | Finding | Treatment |
|---|---|---|
| 1 | major — `compare_object_code.py` would call identical builds in two folders *different*: `__FILE__` and inline SDK headers put the folders and the SDK path in the strings | string sections compared as strings, `--path LEFT=RIGHT` read as equal in strings only, relocations and symbols into strings compared by string; tests with `__FILE__` in source and header, in two folders; a hint when only strings differ; M4 step 5 gives the two `--path` |
| 2 | minor — "both symbolisers" was not enforced where llvm-symbolizer is absent | reworded: addr2line always, llvm-symbolizer where installed |
| 3 | minor — the refusal test could pass if the refused name came last | the remover refuses the first name asked, whichever it is |
| 4 | minor — the real `kill` answer was never read by a test | `ClassifyKill` extracted and tested on 0, `ESRCH`, `EPERM`, `EINVAL`; M6 says what is injected |
| 5 | minor — the stack bound was tested on the pure function only | a test drives `OnUnclaimedFault` on a `PROT_NONE` page and near a readable page's end; residual limits in the header |
| 6 | minor — "objects cannot differ" survived in three places | corrected in `check_candidate_a.py`, the derivation's comment and the experimental README |
| 7 | minor — references to §13 before it existed; stale counts | this section; §3.1 counts annotated |
| 8 | minor — the roadmap still said three questions remained | corrected |
| 9 | minor — R-42's stderr part listed as treated | said to be prepared, the check being the owner's |
| 10 | minor — the patch-name check accepted either numbering in either folder | each folder takes its own; tests added |
| 11 | minor — overlapping segments and module names with spaces | ambiguous offsets refused; names read whole; tests added |
| 12 | minor — M4 step 5 left the object folder as a placeholder | `--under CMakeFiles/fifawc10.dir`, the port's executable. **Wrong, corrected on 2026-12-22 (F-107)**: that folder holds none of the generated code; the whole build is compared |
