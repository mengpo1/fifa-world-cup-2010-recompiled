# LOT-05C-A — Annex B: upstream ReXGlue, kernel / audio / memory / exceptions / threading / content, `bd833a2..origin/development`

> **Status of this annex.** A working annex of the LOT-05C-A dossier (`docs/LOT-05C-A_SDK_STUDY.md`),
> prepared by a read-only research pass over the public upstream clone. The exhaustive table of the
> 444 in-scope commits is `kernel_audio_memory_table.md`; its *category* column (A audio, M memory,
> E exception, T threading, K kernel objects, C content/fs/exit, O out of scope) is a heuristic from
> the subject line. The commits the dossier relies on were re-read by the dossier's author (its §2).
> **Nothing here claims to fix any BUG**: every link to an anomaly is a lead.

**Corpus.** 675 non-merge commits in `bd833a2..origin/development` (`0e2b759a`); 444 touch the
in-scope paths in their old and new layouts (`src/system` → `src/runtime` → `src/kernel`, `src/xam`,
`src/base`). By first containing tag: v0.11.0 259, v0.12.0 48, v0.13.0 56, v0.14.0 26, untagged on
`development` 35. `v0.13.1` and `v0.14.0` are tagged on `main` and are **not** ancestors of
`development`; every key commit below is in both lines unless said otherwise.

## 1. BUG-007 — the repeat mechanism and the missing PC

**ESTABLISHED, upstream:**

- `1f2fabafdb6007aec3c61d35fc8dcf742fa1d68b` (2026-10-01, v0.11.0, *refactor(mmio)!: classify MMIO at
  recompile time and remove the runtime MMIO handler*) adds `ForwardUnclaimed()` after the POSIX
  handler loop: an unclaimed fault goes to the saved previous `sigaction`, or the signal is reset to
  `SIG_DFL`.
- `506e6a419b71fbe4536a24c2bb8ad2950d523767` (2026-10-01, v0.11.0, *report crashes from core for
  every kind of fault*) adds `ForwardSignal()`: repeats of the same signal at the same `si_addr` are
  counted, and after `kMaxRepeatedFaults = 64` (or when the previous action is `SIG_DFL`)
  `ReportFatalSignal` then `DieWithDefaultDisposition` are called. The report gives the **host PC**
  as module+offset, registers, stack code addresses, a backtrace, the guest fault address and
  *"guest thread {id} {name}"*.
- `cc1856f9de9c13525a544de88678acf008994445` (2026-10-09, v0.11.0) removes the *"Unhandled guest
  access violation"* log line and records a `GuestFault{kUnhandled}` that the crash report prints.

**ESTABLISHED, at the pin:** the saved `original_sigsegv_handler_` is never called for an unclaimed
fault (`src/core/exception_handler_posix.cpp`), so the faulting instruction runs again; on Windows
the pin returns `EXCEPTION_CONTINUE_SEARCH`, so the loop is POSIX-only; `seh_initialize()` installs
a second SIGSEGV handler without chaining, so the order of installation matters.

**Consequence.** With upstream's dispatcher the storm would become **one crash report after at most
65 faults**, and that report carries the PC `docs/BUG-007_DIAGNOSIS.md` §5 lists as the single
biggest missing datum. **Nothing upstream addresses the cause of the first fault.**
**Backport**: the essential part — forward the unclaimed fault and log `ex->pc()` — is about 25
lines; the full reporter is medium effort.

## 2. BUG-007 — the first fault (HYPOTHESIS only)

`89b2b2da30625a52146a3dfa458cc8ad00e88c1a` (2026-11-08, v0.11.0, *give file, IO completion, link
and notify objects a guest body*): notify listeners get a 0x30-byte guest body.

- ESTABLISHED at the pin: `XNotifyListener` never calls `CreateNative`, so its `guest_object()` is
  0; `ObReferenceObjectByHandle_entry` then returns SUCCESS and writes **0** to `*out_object_ptr`.
  Upstream's new test checks `body != 0` after `XamNotifyCreateListener` followed by
  `ObReferenceObjectByHandle`. `RegisterNotifyListener` enqueues 8 start-up notifications
  synchronously, only to the first listener with mask bit 0; the storm's listener has mask `0x1`.
- HYPOTHESIS: if title code references its listener and reads `+4` (`DISPATCHER_HEADER.SignalState`),
  the read is at exactly guest `0x00000004`. A host-side `GetNativeObject` would fault at `+0` first,
  so host kernel code is unlikely to be the first reader. **This does not explain the 2-in-20
  frequency.** Check: `__imp__ObReferenceObjectByHandle` near the callers of
  `XamNotifyCreateListener` in the generated tree.
- `58db52c2ab`: `ObReferenceObject` was only a stub at the pin.

## 3. The threading commits, re-confirmed

`d48a36c41347` (2026-12-06), `858574528f1a` (2026-12-05) and `5899c927517e` (2026-12-06) are all
first in **v0.14.0**, files as already known (`docs/BUG-007_DIAGNOSIS.md` §3ter). **No later commit
reverts or fixes them.** Companion or later: `50afe3e70b` (development only, host-thread counting);
test-only `c1c9dada`, `d6d006a4`, `a7388bac`, `796d9db6`, `7518a6ed`, `ce86f371`; earlier related
`3dfaf6d922` (v0.13.0, suspend counts), `3821d8a9e7` (v0.11.0), `1a8d419984`, `ccc231e9a8` (v0.12.0).

New items whose defect is present at the pin:

| commit | first tag | at the pin | relevance (HYPOTHESIS) |
|---|---|---|---|
| `a04d6fcf13ee` | v0.12.0 | the critical section's `LockCount` is a **host-endian** int32 in guest memory | H3/H8, only if title code reads that word |
| `a7cae75631b8` | v0.12.0 | a Set immediately followed by a Reset can lose a POSIX wakeup; `XNotifyListener` uses exactly such a host event | hangs rather than faults |
| `95159d25d106` | v0.11.0 (#500) | multi-object waits poll with `sleep_for(1ms)` | timing; also the audio worker (§5) |

Nothing in this range touches the `lwarx`/`stwcx.` lowering (annex C).

## 4. BUG-008 — `BaseHeap::Release failed because address is not a region start`

At the pin the line comes from `BaseHeap::Release` (`src/system/xmemory.cpp`, ~l. 1595) and prints
neither the address nor the caller.

| | commit | at the pin (ESTABLISHED) | lead (HYPOTHESIS) | backport |
|---|---|---|---|---|
| C1 | `4c26323f0ab54cf7f2d22b4bc100ab0854704bfb` (2026-10-10, v0.11.0, *stop freeing guest APCs after they are delivered*) | `XThread::DeliverAPCs` calls `SystemHeapFree(apc_ptr)` for every APC whose kernel routine is not the SDK's dummy — i.e. **title-owned KAPCs** (`if (needs_freeing) mem->SystemHeapFree(apc_ptr);`, `src/system/xthread.cpp:779`; the frees at `:708` and `:756` are of SDK-owned APCs and upstream keeps the second) | if the KAPC sits inside a larger block the release fails with **exactly this line**; if it happens to be a region start, title memory is freed. Or the title's own routine frees it and the SDK's second free lands off a region start. Check: `__imp__KeInsertQueueApc` in the generated code; the debug line *"Completed delivery of APC"* just before each occurrence | delete ~5 lines |
| C2 | `420e9ecdd229` then `d0de6950b1d2` (v0.11.0) | `NtFreeVirtualMemory` with `MEM_RELEASE` ignores the size and calls `Release(base)`; upstream uses `ReleaseRange` | a release of a sub-range | medium |
| C3 | `971e765a8fec` (2026-12-06, v0.14.0, #715) | a physical-heap release can race an allocation between the parent heap and the view | weak: the likelier symptom is *"PhysicalHeap::Alloc unable to pin"* | medium |

Upstream still logs the same line; `420e9ecd` also rejects freeing a free page.

## 5. BUG-001 — audio (defects ESTABLISHED as present at the pin; effect HYPOTHESIS)

- **`7e3ecfa5600e6f9f9b7a47890997ce0b532d0c73`** (2026-12-09, **development only**, #738, *free the
  AVPacket, keep the init read offset and fix the context merge and drain*). Present at the pin:
  `StoreContextMerged` writes back a stale `output_buffer_read_offset`, rolling back the title's
  consumer pointer; the drain stops while subframes remain; `output_buffer_valid` is cleared even
  when nothing was written; `XMAInitializeContext` writes the clear register after setting the init
  read offset, wiping it; the AVPacket leaks. Backport: low, ~30 lines.
- **`c170d3fdb85e`** (2026-12-02, v0.13.0, #707): at the pin `XMASetLoopData` reads `XMA_LOOP_DATA`
  through the context-data layout, so loop points come from the wrong bits. Trivial.
- `f4ed3d73748b` (v0.12.0, #637): a loop end of 0..31 is turned into 32 at the pin.
- `7098dd813fd6` (development only, #737): XMA1 streams only; the title's format is not known here.
- *"XMA: Write to unknown register"*: upstream does not handle those registers either; it logs
  once per register (`b0b39a819b`, v0.11.0). At the pin every write is logged at debug level and
  reaches the APU through **fault-based MMIO**, and a kick write runs the FFmpeg decode **inside
  the SIGSEGV handler, on the title's thread**. `1f2fabaf` moves MMIO classification to recompile
  time — backport effort very high.
- Driver, at the pin: the SDL callback inserts a full silent frame whenever its queue is empty and
  nothing counts these underruns. Upstream's rewrite `f80eb587af4c` (v0.11.0) adds an underrun
  counter and per-stream queues.
- The pin's audio worker `WaitAny` takes the 1 ms polling path (`95159d25`) while an audio frame
  lasts 5.33 ms (256 samples at 48 kHz).
- `f1bba984f9` (speaker configuration from the host channel count) and `1c62f2c961`
  (`apu.force_stereo`) change nothing with a 6-channel endpoint.

## 6. BUG-004 and BUG-005

- **BUG-004**: `ba6b0b783f` (v0.11.0) removes the *"ResolvePath … device not found"* error and
  returns a console status instead; `4b75f4ef48` (v0.14.0) resolves through the longest matching
  link where the pin takes the first match. **No change to the order of registration was found.**
- **BUG-005** (HYPOTHESIS): `5a5aec5b6d68` (v0.11.0) — at the pin `CloseOpenedFilesFromContent`
  uses `resolved_path = ""` when the link is missing, so every open title file can lose a handle;
  trivial. `3755349dab48` (v0.12.0) — at the pin a host file's cached size is not updated after a
  write. **Nothing upstream adds a flush or a delay before exit**; exit-path changes: `55dfbdd5`,
  `93f853af`, `8328622d`, `cd1c020f`.
- **Patch 0008 is not upstream**: the development `XamContentAggregateCreateEnumerator` still
  passes the raw xuid (annex D).
