> **Annex B (table)** — the exhaustive commit table behind `kernel_audio_memory.md`; the *detail* column points to that annex's sections.


### First contained in v0.11.0 (259 commits)

| hash | date | cat | subject | detail |
|---|---|---|---|---|
| `6757b29b51` | 2026-11-14 | O | fix(base): load modules on their interface versions and raise the interfaces that changed |  |
| `cf76aa0a51` | 2026-11-11 | C | fix(build): build the Linux packages against libstdc++ 13 and install libraries to lib |  |
| `a5341fdac8` | 2026-11-09 | O | fix(settings): skip the change calls when a write keeps the value |  |
| `85e607f3ed` | 2026-11-08 | O | fix: clear the clang-tidy findings |  |
| `baa260edbb` | 2026-11-08 | O | fix: make the static registrations non throwing |  |
| `9e44439026` | 2026-11-08 | C | refactor(filesystem): initialize every field of a mount entry at the call |  |
| `2fe071ced8` | 2026-11-07 | O | fix(kernel): log the processor core count warning once |  |
| `b5a50d4c05` | 2026-11-07 | O | refactor(xam): take the five per title interfaces from the app factory |  |
| `21421dccbe` | 2026-11-07 | O | refactor(kernel): serve the five per title interfaces from the kernel module |  |
| `1308505ab0` | 2026-11-07 | O | refactor(kernel): keep TitleState, StateOf and Dispatcher out of the rexkernel exports |  |
| `8cae2f33e3` | 2026-11-07 | O | refactor(xbdm): serve the XBDM export bodies from the rexxbdm module |  |
| `e15f4d2b77` | 2026-11-07 | O | refactor(base): move the input key vocabulary into rexbase as rex::VirtualKey and friends |  |
| `2d147ee7b4` | 2026-11-07 | K | refactor(kernel): forward declare the filesystem types in module.h and file_object.h |  |
| `8dee452584` | 2026-11-07 | C | refactor(base): move the path helpers into rex::string |  |
| `60f6d14504` | 2026-11-07 | O | refactor(base): move NativeWindow, IOverlayRenderer, IUIThread and AppInfo into rexbase |  |
| `e00a720fbc` | 2026-11-07 | M | feat(kernel): serve the title workspace from a best fit range allocator | §C |
| `f224515e96` | 2026-11-07 | M | build: replace o1heap with TLSF in GuestAllocator and the shim heap | §C |
| `36088f11b7` | 2026-11-07 | M | feat(xam): add XamAllocEx with the heap and physical paths |  |
| `f305a28191` | 2026-11-07 | M | fix(xam): return the console HRESULTs from XamAlloc and make XamFree return void |  |
| `4125924664` | 2026-11-07 | M | fix(xam): let XamAlloc with flags 0 use the title workspace |  |
| `652e4bcf0e` | 2026-11-07 | O | fix(kernel): report no more files after the first directory query |  |
| `ba6b0b783f` | 2026-11-07 | C | fix(kernel): return the console statuses for a missing file, folder, device and link | §F2 BUG-004 |
| `3a03761c32` | 2026-11-07 | O | fix(filesystem): report a missing or non folder parent as kPathNotFound |  |
| `75f15af443` | 2026-11-07 | M | fix(base): release a failed placeholder with size zero | §C |
| `90888a9b29` | 2026-11-07 | O | fix(xam): take keystrokes from any user and from the devices the flags select |  |
| `5b8f1e5a17` | 2026-11-07 | C | fix(xam): create one directory level and set the last error on failure |  |
| `993bfb436d` | 2026-11-07 | O | fix(xam): store and compare FILETIME with the high word first |  |
| `7e5a31e8c0` | 2026-11-07 | M | fix(kernel): raise the shim heap minimum to 4 MiB and correct the fill shim descriptions |  |
| `2c55fd8870` | 2026-11-07 | O | fix(kernel): match the CRT results of the secure copy and compare shims |  |
| `10acc0dafe` | 2026-11-07 | M | fix(memory): decide the 0xE0000000 offset from the host page size at build time |  |
| `34f99234a9` | 2026-11-07 | M | fix(memory): map file views through placeholders on Windows |  |
| `3821d8a9e7` | 2026-11-07 | T | fix(kernel): wake a suspended thread when a stop is requested | §E |
| `5e5f7361e5` | 2026-11-07 | O | fix(kernel): stop a spinning host worker only on the CheckStop condition |  |
| `e3bdbaad37` | 2026-11-07 | E | fix(kernel): initialize the file object body the console sets on open, with its event signaled | §F |
| `cc6f243c52` | 2026-11-07 | T | fix(kernel): order mutant release, acquire and reinitialization under one lock | §E |
| `1a285b95e7` | 2026-11-07 | K | fix(kernel): give each NtCreate object a console guest body that a Ke initializer rewrites in place | §B2 |
| `2904bf1c19` | 2026-11-07 | M | fix(kernel): read XEX header fields as guest addresses in XamGetExecutionId and the workspace size |  |
| `1f03b9006b` | 2026-11-07 | M | fix(memory): unprotect a watched host page by the access of every guest page in it | §C |
| `9c792bba8a` | 2026-11-07 | O | test(kernel): check FP masking against the masked state of each host |  |
| `8757a9ad2d` | 2026-11-06 | M | fix(memory): read the access of every guest page in a larger host page | §C |
| `58db52c2ab` | 2026-11-06 | K | fix(kernel): implement ObReferenceObject | §B2 |
| `89b2b2da30` | 2026-11-06 | K | fix(kernel): give file, IO completion, link and notify objects a guest body | §B2 BUG-007 |
| `a24434a276` | 2026-11-04 | O | refactor: rename misleading names in the public API |  |
| `8cc7c7b2b6` | 2026-11-05 | K | fix(kernel): give every open its own handle and follow OBJ_OPENIF | §B2 |
| `52a1c386bd` | 2026-11-05 | O | refactor(ppc): hold VSCR in one register type |  |
| `6e31745f1f` | 2026-11-05 | O | feat(settings): accept the old flat setting names |  |
| `f3ae610c70` | 2026-11-05 | T | feat(platform): set the priority of the current thread |  |
| `8ef45f5b98` | 2026-11-05 | M | feat(kernel): read a GuestVector element through a memory view |  |
| `a2f7fc18b1` | 2026-11-05 | M | fix(memory): keep the 0x1000 offset of the 0xE0000000 view on 4 KiB hosts |  |
| `56cad34b44` | 2026-11-05 | M | fix(memory): check the physical range before clearing write watches |  |
| `4d6a19d574` | 2026-11-05 | O | fix(kernel): flag the stub shims and warn on a shim with no function |  |
| `cdfedde058` | 2026-11-05 | O | build: install module libraries beside the executables |  |
| `a795c933f7` | 2026-11-05 | C | fix(kernel): return the operation status from file reads and writes |  |
| `f1bba984f9` | 2026-11-05 | A | fix(kernel): make XAudioGetSpeakerConfig follow the host channel count | §D3 BUG-001 |
| `6da0681b4d` | 2026-11-04 | O | refactor(log): write the log through spdlog and give each category its own macros |  |
| `ca1432fae9` | 2026-11-04 | T | fix(kernel): keep the shim strtok position per guest thread |  |
| `22023c3c46` | 2026-11-04 | O | build: give every library a precompiled header and verify the public headers |  |
| `15e5db88b4` | 2026-11-04 | O | fix(ppc): evaluate the REX_STUB_RETURN value once |  |
| `e5b484816e` | 2026-11-03 | O | fix(codegen): mask mtmsrd to the EE and RI bits |  |
| `71d87f88ac` | 2026-11-02 | O | feat(gpu): add the graphics system and the Xenos drivers |  |
| `f80eb587af` | 2026-11-02 | A | feat(apu): add the audio system and its driver | §D3 BUG-001 |
| `d6f1ddbe7f` | 2026-11-02 | O | feat(hid): add the input system and its drivers |  |
| `5ae338c2db` | 2026-11-02 | C | feat(xam): build XAM as the rexxam module and install content packages |  |
| `b0b39a819b` | 2026-11-02 | K | feat(kernel): add TitleRuntime and serve kernel objects through the object table | §B2/§D3 R |
| `77b1a8c622` | 2026-11-01 | C | refactor(filesystem): build the file system as rexfilesystem |  |
| `13175cbc29` | 2026-11-01 | M | feat(memory): add checked guest memory and mapped pointers |  |
| `9c8a216266` | 2026-11-01 | O | refactor(ppc): split the ppc headers and add kernel hooks |  |
| `20157132bf` | 2026-11-01 | O | feat(base): add rexbase with modules, settings, logging and the platform layer |  |
| `afe4313320` | 2026-10-31 | K | fix(kernel): fail object type mismatches and test only bit 31 in XSUCCEEDED |  |
| `4c31c2e9ae` | 2026-10-31 | T | fix(kernel): match the console in Ke timers, events, mutants and semaphores | §E |
| `8f52fbbc90` | 2026-10-31 | T | fix(kernel): pick the highest set affinity bit and round TLS slots like the console |  |
| `d0de6950b1` | 2026-10-31 | M | fix(kernel): match the console in the virtual memory and image header exports | §C2 BUG-008 |
| `9e49fe7336` | 2026-10-31 | O | fix(kernel): lower Latin 1 capitals in RtlLowerChar |  |
| `8c4f27e849` | 2026-10-31 | O | fix(kernel): print an unknown printf conversion character |  |
| `2b168be0af` | 2026-10-29 | C | fix(fs): preserve on-disk names in macOS file stats |  |
| `773e345563` | 2026-10-27 | T | fix(core): initialize the clock globals at setup |  |
| `13d0b06137` | 2026-10-26 | C | fix(core): clear the process runtime at Shutdown and exit nonzero on startup failure |  |
| `4d1aff7f14` | 2026-10-25 | O | fix: run the unit tests clean under ThreadSanitizer |  |
| `66b7312338` | 2026-10-25 | T | perf(ppc): read the thread state and detour frame from the context |  |
| `55dd9b0b56` | 2026-10-25 | O | perf(codegen): forward stack stores, fuse vector stores and tail call functions |  |
| `9740cacfd7` | 2026-10-24 | O | feat(codegen): choose fast or exact vector math per instruction |  |
| `9f9a778475` | 2026-10-24 | C | fix(filesystem): read game_mount_flags when the standard mounts are made |  |
| `088cf07f1c` | 2026-10-24 | M | feat(memory): add the host allocator and allocation profiling |  |
| `9198699510` | 2026-10-23 | O | docs: document the remaining public members with Doxygen |  |
| `8603477220` | 2026-10-24 | O | feat(cli): add --modules and enforce cvar types, locks and init only |  |
| `db68c5460a` | 2026-10-24 | O | refactor(runtime): move the status types into xstatus.h |  |
| `48b522c615` | 2026-10-24 | C | fix(core): escape control characters in saved config strings |  |
| `259dba8de4` | 2026-10-24 | O | fix(codegen): reject conflicting midasm hooks and accept the macro spellings |  |
| `bea77ed2e1` | 2026-10-24 | C | fix(kernel): accept the DOS device prefix and open a symbolic link whatever the attributes |  |
| `c2c9526d89` | 2026-10-23 | C | feat(core): share one unwind between App and rex::Shutdown and add IsTitleLaunched |  |
| `46f069e477` | 2026-10-23 | O | feat(cvar): report reads of unregistered cvars and config values no cvar received |  |
| `48bc75b530` | 2026-10-24 | C | fix(modules): order the module requirements and disconnect a failed GPU module |  |
| `e4cb749088` | 2026-10-22 | O | build: install runtime files and modules beside the executables |  |
| `5fb8cc3f4f` | 2026-10-23 | T | fix(xam): publish an overlapped receive and its event together through one helper |  |
| `9817b33c64` | 2026-10-23 | O | build(tests): precompile the common headers and compile shared sources once |  |
| `c322b28795` | 2026-10-23 | O | feat(log): format log messages in rexcore and keep run numbers after a prune |  |
| `b123ebfb65` | 2026-10-23 | O | feat(runtime): map the host language and add the missing languages |  |
| `8902706ce2` | 2026-10-23 | O | feat(hid): add input bindings, key capture and pad info |  |
| `53bfe5d89a` | 2026-10-23 | O | feat(kernel): add math and DebugPrint shims and fix the wide string shims |  |
| `99343fed43` | 2026-10-23 | O | feat(string): add wide string and Shift-JIS conversions |  |
| `1dd00e9fa5` | 2026-10-22 | C | feat(platform): add Relaunch, host path helpers and a higher open file limit |  |
| `c680b3b64c` | 2026-10-22 | M | feat(runtime): add checked guest memory access, be_ptr resolution and guest globals |  |
| `728d828559` | 2026-10-22 | O | feat(codegen): declare mid asm hooks in C++ |  |
| `0c04449be3` | 2026-10-21 | O | feat(ppc): add StackFrame and REX_DETOUR for hooks that run their original |  |
| `e2fb9fd99b` | 2026-10-17 | M | fix(kernel): fail the memory exports for an address outside every heap | §C |
| `ded24d4d11` | 2026-10-21 | E | fix(core): stop reading the process map on page commits and write watch faults | §C |
| `0d1fd9d4fa` | 2026-10-20 | O | fix: read unaligned fields through memcpy and add the UBSan option |  |
| `d95d9091f2` | 2026-10-20 | M | fix(core): refuse a misplaced fixed mapping on older Linux kernels |  |
| `fa241bfc1f` | 2026-10-19 | O | refactor: rename misleading public names |  |
| `6069ba19ad` | 2026-10-20 | O | fix(ppc): limit the ARM64 flush mask to FZ |  |
| `efcd130d5f` | 2026-10-18 | O | refactor: use named casts and make moves and key reads noexcept |  |
| `3906b75362` | 2026-10-19 | O | docs: document the public declarations with Doxygen |  |
| `925a88daf1` | 2026-10-18 | O | fix(ppc): align the vector mask and shift tables to 16 bytes |  |
| `d7b6c78456` | 2026-10-18 | O | build(cmake): format and lint the SDK CMake files and pin the tool versions |  |
| `86af3211d9` | 2026-10-18 | O | fix(kernel): convert Rtl strings like the console and print unsigned 64-bit printf values |  |
| `fa6b73b353` | 2026-10-18 | O | feat(runtime): follow the PPC calling convention for host calls into recompiled code |  |
| `f11c36bd07` | 2026-10-18 | E | fix(kernel): ignore thread name exceptions of another type and cut unterminated names |  |
| `a7d3aeb5c7` | 2026-10-17 | A | fix(runtime): reject a malformed ELF, a bad XDBF block and a fake XMA context | §D |
| `b04dc4f565` | 2026-10-17 | O | fix(kernel): limit the printf digit buffers and format counted strings like the CRT |  |
| `c7265dea05` | 2026-10-17 | C | fix(xam): show the message box in XamShowMessageBoxUIEx and add the stats enumerator |  |
| `bd46ded31a` | 2026-10-17 | E | fix(kernel): end the title on a bug check and reject bad NtCreateTimer types | §F4 |
| `e9c1a0f669` | 2026-10-17 | O | fix(codegen): fix jump tables, noreturn calls, function ends and funclet saves |  |
| `ddcb8c7fcf` | 2026-10-17 | A | refactor: rename the XMA packet, known function, interface and xcontent headers by contents |  |
| `3afb04580d` | 2026-10-17 | O | fix(core): report failed host file writes and keep invalid UTF-8 and UTF-16 bytes |  |
| `c273dd8537` | 2026-10-17 | M | feat(runtime): add GuestAllocator and the title guest pool | §C |
| `d05d8c06b3` | 2026-10-17 | O | fix(core): keep round_up of 0 at 0 and add round_up_nonzero |  |
| `e20291e385` | 2026-10-17 | O | fix(kernel): copy the byte length and respect a zero capacity in Rtl string copies |  |
| `1937b7e3ff` | 2026-10-17 | C | fix(kernel): check NT path characters in one function |  |
| `1306322b48` | 2026-10-17 | M | refactor(kernel): name the guest page sizes and reuse the kernel list and hash helpers |  |
| `0cedc9b876` | 2026-10-17 | O | refactor: reuse shared helpers instead of local copies |  |
| `2a3b4dda6c` | 2026-10-17 | O | feat(app): declare command line actions with REX_CLI_ACTION |  |
| `07b6be0dd0` | 2026-10-17 | T | fix(core): hold timed waits to their deadline and round timeouts up to milliseconds | §E |
| `6141731bbe` | 2026-10-17 | C | fix: find host files, content and mounts without regard to case |  |
| `6f7c95e212` | 2026-10-16 | O | fix(runtime): refuse modules from another SDK build and skip unloaded importers |  |
| `1da9e1eaa0` | 2026-10-16 | O | feat(kernel): implement NetDll_getsockname and fix the net tests |  |
| `23e79f9d1c` | 2026-10-16 | O | refactor: reorganize the public headers by what they own |  |
| `725e176eb3` | 2026-10-16 | O | fix(build): build the POSIX core and the unit tests on macOS |  |
| `1481965a11` | 2026-10-16 | O | refactor(build): rename SDK libraries and split the Xenos module per host API |  |
| `9ddbc331aa` | 2026-10-16 | C | fix(core): keep the shutdown request and exit code in one value |  |
| `099fafcd8c` | 2026-10-16 | M | fix(runtime): resolve user module imports by ordinal and decode the XEX image in host memory |  |
| `1f58bea5bf` | 2026-10-16 | O | feat(kernel): use ExCrypt for the XeCrypt exports and remove the vendored crypto sources |  |
| `48846eeb67` | 2026-10-15 | M | fix(memory): remove shared memory names left behind by dead processes |  |
| `0272e2ed87` | 2026-10-15 | M | feat(runtime): zero the PE header pages of a module after its headers are parsed |  |
| `80c6aba856` | 2026-10-15 | O | fix(codegen): fix AltiVec decoding, vpkd3d128 packing and fctiw NaN results |  |
| `f52b398e3f` | 2026-10-15 | O | fix(gpu): attach to RenderDoc only if loaded and build the paint pipeline once per format |  |
| `5bb891c788` | 2026-10-15 | O | fix: load recompiled DLLs by platform name, one module at a time |  |
| `4677f75c7b` | 2026-10-15 | O | refactor(core): use SIMDe for SIMD on every architecture |  |
| `6ab36718c0` | 2026-10-15 | C | fix(kernel): report the device type of the volume under a content root |  |
| `c68a084273` | 2026-10-15 | O | fix(kernel): document the XeKeys console sign and verification exports |  |
| `4756b07683` | 2026-10-15 | C | fix(xam): fix enumerate results, empty profile settings and XMP playback | §F |
| `95bd047f12` | 2026-10-15 | O | fix(kernel): set overlapped WSA status after its data and add getsockopt and setsockopt |  |
| `95159d25d1` | 2026-10-15 | T | fix(core): wait on POSIX objects without polling | §D4 BUG-001/007 |
| `23a625ed4a` | 2026-10-15 | O | fix(codegen): saturate out of range vpkd3d128 fields and fix vB reads |  |
| `dc3b73515e` | 2026-10-14 | O | feat(codegen): add mtvscr and mfvscr, set VSCR saturation and fix vmsum results |  |
| `6de395a70d` | 2026-10-14 | O | feat(codegen): add vpkpx and match hardware rounding in vmaddfp and vnmsubfp |  |
| `95f546eb52` | 2026-10-14 | O | feat(ppc): compute the estimate instructions exactly and run hardware tested cases |  |
| `4ac26c0961` | 2026-10-14 | C | refactor: rename methods, accessors, constants, enumerators and hiding parameters |  |
| `a5925a1c23` | 2026-10-13 | T | fix(core): initialize, lock and scale the tick clock without overflow |  |
| `a50fa82195` | 2026-10-10 | T | fix(runtime): report QueueUserAPC failures and deliver queued APCs at waits | §E |
| `9dc907a2f7` | 2026-10-13 | C | fix(xam): report missing content and bound the XDBF reader | §F |
| `aec25767b4` | 2026-10-13 | M | fix(kernel): fix memory reset, root directory and event lookups |  |
| `1dca6c8779` | 2026-10-13 | O | fix(kernel): fix socket lifetimes, select set sizes and overlapped WSA receives |  |
| `94eb89dcc5` | 2026-10-11 | K | refactor(kernel): make the kernel object functions methods of their objects |  |
| `653e71728a` | 2026-10-11 | K | refactor: rename value builders, kernel object names and macros |  |
| `878765e958` | 2026-10-11 | O | refactor: check the size of every guest layout struct at compile time |  |
| `72f6f9863e` | 2026-10-10 | O | refactor: size enums to their range and make every conversion explicit |  |
| `4bbe7ef0ad` | 2026-10-10 | K | fix: handle every ignored result and failed object lookup |  |
| `5e0f4e59cc` | 2026-10-10 | E | fix: stop assertions, logging and teardown from throwing and report main exceptions |  |
| `dabe9043f9` | 2026-10-10 | M | fix(runtime): give every process its own ReX memory mapping |  |
| `abd17e875f` | 2026-10-10 | K | fix(kernel): handle an empty playlist in the XMP app |  |
| `ce403aa29b` | 2026-10-09 | O | fix(kernel): check socket address lengths and use network byte order |  |
| `973fe888ff` | 2026-10-10 | O | fix(kernel): treat the character as unsigned in RtlUpperChar and RtlLowerChar |  |
| `42df464f5b` | 2026-10-10 | T | fix(core): keep scaled relative waits negative and carry microseconds into seconds |  |
| `e007b1d6b2` | 2026-10-10 | O | fix(ppc): read the ARM64 FPCR rounding mode back as the matching PowerPC mode |  |
| `df45fc20ea` | 2026-10-10 | O | fix: build and run the SDK and its unit tests on macOS |  |
| `157be0e7c5` | 2026-10-10 | O | fix(core): build with libc++ |  |
| `fdbdc7f429` | 2026-10-10 | O | fix: reject out of range file dispositions, socket arguments and language ids |  |
| `ae08321686` | 2026-10-10 | T | fix(gpu): fix D3D12 pipeline threads, cache insertion and render target depth |  |
| `36624ca160` | 2026-10-09 | O | refactor: use rex types in place of std types |  |
| `4c26323f0a` | 2026-10-10 | T | fix(runtime): stop freeing guest APCs after they are delivered | §C1 BUG-008 |
| `24f61a9794` | 2026-10-09 | O | docs: add the copyright block and Doxygen documentation to every file |  |
| `9553afc1d9` | 2026-10-09 | O | build: compile with warnings as errors and remove the MSVC only branches |  |
| `0134d5505e` | 2026-10-09 | C | feat(kernel): format XAM dates and times from a filetime on POSIX |  |
| `48eafbbca3` | 2026-10-09 | O | fix(ppc): read 64-bit export arguments as a whole |  |
| `d2432795c9` | 2026-10-09 | O | fix(core): write BitStream data in big endian and include cstddef |  |
| `c0070f842a` | 2026-10-09 | T | fix: use atomics for overlapped results, spinlock owners and GPU completion words |  |
| `cc1856f9de` | 2026-10-09 | E | fix(platform): fix POSIX SEH scopes, suspend signals, alertable waits and mapped memory | §B1 BUG-007 |
| `5bcc01016d` | 2026-10-09 | C | fix(xam): return the enumeration items that fit the buffer the title passes | §F |
| `e64978c0ee` | 2026-10-09 | O | fix(core): initialize missing fields and compare RtlCompareStringN lengths |  |
| `2666f95139` | 2026-10-09 | T | feat(runtime): stop guest threads on request and fix thread teardown order | §E/§F4 |
| `3bfd774c88` | 2026-10-08 | T | fix(runtime): run host calls into recompiled code on the thread's own registers |  |
| `77bbb7d333` | 2026-10-07 | O | fix(ppc): shift vsl lanes by a runtime count on every architecture |  |
| `d61deac481` | 2026-10-07 | O | refactor: apply the clang-tidy modernize checks |  |
| `5b67937750` | 2026-10-07 | O | refactor: replace fmt with std::format |  |
| `824c95dcc0` | 2026-10-06 | O | refactor(core): replace utfcpp with a UTF codec in core |  |
| `67d673431b` | 2026-10-06 | O | refactor(ui): move the window and overlays into rex-ui-sdl3 and add key chords |  |
| `104a70529b` | 2026-10-06 | O | refactor(core): export only marked symbols and rewrite the timer queue |  |
| `83fe5039ca` | 2026-10-04 | O | feat(gpu): add a null GPU to the runtime and a null host path to rex-gpu-xenos |  |
| `772e7fd3f5` | 2026-10-03 | A | refactor: move audio and input into the rex-apu and rex-hid modules |  |
| `cdd4afb944` | 2026-10-03 | O | refactor(gpu): split the register table and host code into separate modules |  |
| `a795de17b8` | 2026-10-05 | O | build: use dashes in SDK binary names and pick the GPU host API at runtime |  |
| `b025c4a8fd` | 2026-10-02 | M | feat(xam): allocate XamAlloc and enumerator memory from a title workspace | §C |
| `32d2c0c8b5` | 2026-10-02 | C | fix(filesystem): match NT behavior for wildcards, rename, exclusive create and flush |  |
| `b236301455` | 2026-10-04 | O | refactor(core): return Result from lookups and use be_ aliases |  |
| `420e9ecdd2` | 2026-10-02 | M | fix(kernel): match XDK thread, mutant and file behavior and add stack guard pages and TLS | §C2 BUG-008 |
| `23cf91e06d` | 2026-10-02 | M | feat(memory): add a title memory budget and keep the XEX heap intact on load | §C |
| `ded3f1e7a9` | 2026-10-02 | T | feat(kernel): add DPC dispatch, Ke mutants, timers and interrupts |  |
| `506e6a419b` | 2026-10-01 | E | feat(core): report crashes from core for every kind of fault | §B1 BUG-007 |
| `d632b464a6` | 2026-10-01 | C | refactor(filesystem)!: parse XEX images in core and shrink XexModule |  |
| `1f2fabafdb` | 2026-10-01 | K | refactor(mmio)!: classify MMIO at recompile time and remove the runtime MMIO handler | §B1 BUG-007 (+BUG-001: MMIO) |
| `35291b43c1` | 2026-10-01 | A | refactor(audio): run the XMA decoder on a std::jthread | §D |
| `bd7520010d` | 2026-10-01 | M | perf(runtime): speed up address translation and add MemoryView |  |
| `b75ca55251` | 2026-10-01 | O | refactor(runtime)!: replace KernelState with runtime interfaces owned by Runtime |  |
| `a07615e0ce` | 2026-10-01 | K | refactor(kernel)!: replace the XObject classes with a handle table and KernelThread | §B2/R |
| `9974535735` | 2026-09-30 | O | refactor(kernel)!: replace the crt layer with a shim registry and checked export tables |  |
| `f1ac0c9d54` | 2026-09-30 | O | feat(log)!: replace spdlog with the core logger |  |
| `bc4d43e6f8` | 2026-10-01 | T | feat(platform): add ranked mutexes with a debug lock order check and an interrupt mask |  |
| `ae24076928` | 2026-09-30 | C | feat(filesystem)!: move the filesystem into rexfilesystem.dll and switch the kernel to it |  |
| `e8499c422f` | 2026-09-30 | C | feat(core): add container descriptions, host file helpers and a flag enum trait |  |
| `b726cdd175` | 2026-09-30 | M | refactor!: remove the leftover JIT code, the save state code and the bump allocator |  |
| `2a85be418b` | 2026-09-30 | O | feat!: split rexcore.dll out of rexruntime |  |
| `70e34cc14e` | 2026-09-30 | O | refactor(gpu): move the Xenos description into rex::xenos |  |
| `a027590ede` | 2026-09-30 | O | refactor: merge the root and platform namespaces and rename the profiling macros |  |
| `7185173482` | 2026-09-30 | C | feat!: replace ReXApp with rex::App and TitleApp and fix shutdown and relaunch |  |
| `6bcd7f053b` | 2026-09-29 | O | feat(core): add the cvar registry and register Config structs through rex::Init |  |
| `646ab23998` | 2026-09-28 | O | feat(core): add the module loader and load the Xenos GPU plugin through rex::Init |  |
| `a3e1d82678` | 2026-11-14 | C | fix(app): open the log file before startup ends on a restart request |  |
| `c5dc398d36` | 2026-11-14 | C | fix(app): end startup when a restart was requested before the drivers load |  |
| `351bc94d80` | 2026-11-11 | O | build: set a project up with find_package and rexglue_project |  |
| `d98cd270ed` | 2026-11-08 | O | refactor(codegen): rename the image config the title defines to kPPCImageConfig |  |
| `83a2e8d204` | 2026-11-06 | O | test: remove duplicate and restating tests and merge small test files |  |
| `73175d1db8` | 2026-11-03 | O | refactor(codegen): build the recompiler and tool on the module libraries |  |
| `8aea9e17c6` | 2026-11-03 | C | feat(app): own the process lifecycle in rexapp |  |
| `5b03365698` | 2026-10-25 | M | perf(memory): read page protection without the heap lock | §C |
| `d72a25d119` | 2026-10-24 | O | test: remove wall time checks, CMake script tests and redundant unit tests |  |
| `ecf56926f2` | 2026-10-25 | T | perf: wait for work instead of spinning in the Xenos workers and the null GPU |  |
| `a336aff03d` | 2026-10-24 | O | refactor(codegen): remove the unused analysis settings and REX_MEMORY_SIZE |  |
| `7bc6e12879` | 2026-10-24 | M | fix(runtime): end the title heap range below the system range | §C |
| `e0ff7508e6` | 2026-10-24 | C | fix(runtime): read the content license from the header of the package owner | §F |
| `ac3bdd94da` | 2026-10-24 | O | fix(cli): reject bad init project names and report recompile-tests failures |  |
| `02c4cb5faf` | 2026-10-17 | E | fix(runtime): treat an empty wait as signaled and keep affinity inside the six hardware threads | §E |
| `1ed1f08ce4` | 2026-10-16 | O | fix(codegen): apply top level manifest keys to every binary and match DLL imports by name |  |
| `35b5502f50` | 2026-10-16 | O | feat(rexglue): build host code as an object library and optimize recompiled code in Debug |  |
| `66660e55a8` | 2026-10-15 | T | fix(runtime): start every thread with VSCR NJ set like the hardware |  |
| `2d6cdeb535` | 2026-10-15 | C | fix: find the entry XEX through the guest file system and keep host path case in init |  |
| `c7395903a2` | 2026-10-15 | C | fix(runtime): unload a recompiled module with the key it was loaded with |  |
| `ab7f1903c6` | 2026-10-15 | O | fix(runtime): reuse a user module thunk for the same caller and ordinal |  |
| `ac825b74d0` | 2026-10-15 | K | fix(runtime): give each enumerator body its own handle |  |
| `0bc0077098` | 2026-10-15 | T | fix(runtime): run timer completion APCs from the dispatch thread and the timer queue | §E |
| `57b701b579` | 2026-10-14 | O | fix(codegen): match hardware in vupkd3d128 and fctiwz and run all assembly tests |  |
| `a6494c30c8` | 2026-10-13 | O | fix(rexglue): run the init module without the init only options |  |
| `64107f2f86` | 2026-10-11 | A | fix(runtime): fix ELF and XMA includes and free the loaded module with its object |  |
| `f9d9d45483` | 2026-10-11 | O | feat(rexglue): read init template overrides from a directory |  |
| `f80b0e8015` | 2026-10-11 | O | refactor(codegen): name the manifest module path key and test the manifest loader |  |
| `bcb05fea81` | 2026-10-11 | T | fix(kernel): lay out the processor control block and object header like the kernel | §B2 |
| `5a5aec5b6d` | 2026-10-10 | C | fix(filesystem): close only a content's own files and match its root by whole path part | §F1 BUG-005 |
| `6134fe2408` | 2026-10-10 | O | fix(runtime): register an achievement batch all or none and report a rejected batch |  |
| `336f6bdded` | 2026-10-10 | T | fix(runtime): unlink the KTHREAD of a thread that fails to launch | §E |
| `bc6218469b` | 2026-10-05 | C | fix(runtime): read content data file names within the 42 character field | §F |

### First contained in v0.12.0 (51 commits)

| hash | date | cat | subject | detail |
|---|---|---|---|---|
| `80d48f47ea` | 2026-11-27 | O | fix(xam): convert resource locator names to host byte order |  |
| `8e53fff3dc` | 2026-11-27 | O | fix(kernel): continue the format string after a %n conversion |  |
| `47bf20b898` | 2026-11-27 | O | feat(kernel): log title debug text as whole lines through a public debug output |  |
| `dd16b5f4bc` | 2026-11-27 | C | fix(kernel): return pending for asynchronous unbuffered file reads and writes | §F |
| `a7cae75631` | 2026-11-26 | E | fix(base): keep POSIX wakeups from a signal and wait or a pulse | §E BUG-007 |
| `f4ed3d7374` | 2026-11-26 | A | fix(apu): ignore an XMA loop end inside the packet header | §D2 BUG-001 |
| `3755349dab` | 2026-11-26 | C | fix(filesystem): keep a host file's size current after a write | §F3 BUG-005 |
| `1c62f2c961` | 2026-11-25 | A | feat(apu): add apu.force_stereo to fold to stereo in the SDK | §D3 BUG-001 |
| `55ef3eccef` | 2026-11-25 | O | feat(codegen): place a binary's function table with function_table_base |  |
| `b5c771f95f` | 2026-11-25 | O | fix(kernel): succeed when a title signs or verifies with the console key |  |
| `4dd9c9c1de` | 2026-11-25 | C | fix(kernel): find a recompiled module named through the game partition path |  |
| `e0add8129f` | 2026-11-25 | O | fix(xam): remap a bind to a privileged port to the port 10000 above it |  |
| `f816a457f3` | 2026-11-25 | O | fix(xam): fail a receive on an unbound datagram socket with WSAEINVAL |  |
| `5b8e119ea9` | 2026-11-22 | M | fix(kernel): keep the raw physical view writable when an alias page is protected | §C |
| `d8a93be745` | 2026-11-21 | O | fix(ppc): start every context with a masked floating point control word |  |
| `ab7ed503f7` | 2026-11-21 | O | fix(xam): write the address in XNetXnAddrToInAddr |  |
| `7171f7bca1` | 2026-11-21 | M | fix(kernel): give XAM a title workspace that follows the current heap |  |
| `d6315951e1` | 2026-11-21 | E | fix(kernel): log an exception RtlRaiseException does not handle | §B |
| `6937495b0f` | 2026-11-21 | T | fix(base): keep the calling thread's current fiber when another thread's fiber is destroyed |  |
| `7a60e45cef` | 2026-11-21 | T | fix(kernel): end the thread from its own fiber when a created fiber deletes itself |  |
| `37149d6a15` | 2026-11-21 | T | fix(base): order the host tick read against the tick sequence on ARM64 |  |
| `1493466330` | 2026-11-20 | T | perf(base): read the guest tick count without a shared write |  |
| `73951e9aa3` | 2026-11-20 | O | refactor(settings): queue pending changes in one list |  |
| `5a20323052` | 2026-11-20 | T | refactor(settings): remove the unused watch thread deadlock detection |  |
| `ccc231e9a8` | 2026-11-18 | T | perf(kernel): stop the critical section spin once waiters exist | §E |
| `1a8d419984` | 2026-11-18 | T | perf(kernel): hand a contended critical section to a spinning waiter | §E |
| `29cdfce6e1` | 2026-11-18 | A | fix(app): load UI and audio drivers only when the program requires them |  |
| `db6835d4ec` | 2026-11-18 | O | fix(settings): call OnChange only after a change and return the current value, and call Bind at subscribe and after each change |  |
| `0d647d3839` | 2026-11-17 | O | perf(settings): take the watch list of a setting without copying it and call the first round without the queue |  |
| `8ba401c0e0` | 2026-11-18 | T | fix(settings): give settings a thread model with batches, group watches and a fair change call |  |
| `f043bab4f7` | 2026-11-17 | O | perf(kernel): return from DbgPrint before formatting when Dev is off |  |
| `67c435a1fd` | 2026-11-17 | T | perf(kernel): skip the DPC lock when the queue is empty |  |
| `65e491d814` | 2026-11-17 | T | perf(kernel): sample the thread kernel time once per millisecond |  |
| `a6fe899122` | 2026-11-17 | T | perf(kernel): resolve a registered kernel object without the identity lock |  |
| `a04d6fcf13` | 2026-11-17 | T | fix(kernel): keep the critical section lock count as a big endian word | §E BUG-007 (H3/H8) |
| `0dde5ed895` | 2026-11-17 | T | fix(base): log and count when the high resolution sleep timer fails |  |
| `c3b6e08c5d` | 2026-11-17 | T | perf(base): read the guest tick count without the tick lock |  |
| `63c38c45d2` | 2026-11-16 | O | perf(base): compile ranked mutex rank calls out of release builds |  |
| `00e5914ac5` | 2026-11-16 | T | perf(base): read the guest clock scalar and frequency without the tick lock |  |
| `f28c65b46f` | 2026-11-16 | O | perf(base): read the log level of a category inline |  |
| `ce511b35e7` | 2026-11-16 | O | perf(base): warn once per stub site and format stub values only when logged |  |
| `7c41a3c69d` | 2026-11-16 | T | perf(base): count host allocations in per thread shards |  |
| `4c29f92b1f` | 2026-11-18 | M | fix(kernel): count title heap and pool pages against the title memory cap | §C |
| `93f853af3d` | 2026-11-18 | M | fix(kernel): wait for every host thread before teardown frees guest memory | §F4 |
| `115171b419` | 2026-11-15 | O | docs: update docs for consistency across site and code |  |
| `92d46161c0` | 2026-11-15 | O | refactor(base): rename SettingLife to SettingMode |  |
| `03a7699667` | 2026-11-15 | O | perf(base): resolve an interface only from the modules that list it |  |
| `f910cc2a16` | 2026-11-14 | E | fix(base): read the uncaught exception in the terminate handler without copying it |  |
| `eae80aa3cb` | 2026-11-26 | T | perf(codegen): generate function bodies on several threads with a codegen --threads option |  |
| `769f8e9b53` | 2026-11-18 | O | docs: add the third party licenses, install them, and distribute the rexglue tool under GPL 2.0 or later |  |
| `917139a020` | 2026-11-15 | O | fix(cmake): remove absolute paths from project init and register the installed SDK on every install |  |

### First contained in v0.13.0 (60 commits)

| hash | date | cat | subject | detail |
|---|---|---|---|---|
| `798e6c8796` | 2026-12-03 | C | fix(base): flush to disk only in settings Save, not on every host file write | §F3 |
| `600d3211e4` | 2026-12-03 | A | chore(base): raise the audio, graphics, input and UI interface versions |  |
| `2f9f23ec17` | 2026-12-03 | O | fix(xam): stub results for XNetLogonGetTitleID and XamUserGetAgeGroup to match an offline console (#697) |  |
| `111eba929f` | 2026-12-03 | C | fix(xam): retry a refused package folder move | §F |
| `c9621efc54` | 2026-12-03 | O | fix(base): resolve setting aliases one way and load config as one batch |  |
| `e9542dc423` | 2026-12-03 | O | fix(base): deliver every setting change and check numbers exactly |  |
| `300b558abc` | 2026-12-03 | C | fix(base): save only the settings the player changed |  |
| `ecadf2ac1e` | 2026-12-03 | C | fix(base): write host files under a unique temporary name | §F3 |
| `9185dbc97e` | 2026-12-03 | T | perf(base): keep the caller's priority when it yields on macOS (#679) |  |
| `1e9fe168cc` | 2026-12-02 | T | fix(base): catch ThreadStop at the Windows thread entry and return its exit code |  |
| `f66814675b` | 2026-12-02 | T | fix(kernel): return previous counts from mutant and semaphores, and write timer state as one byte (#693) | §E |
| `6514222391` | 2026-12-02 | T | fix(kernel): reject a wait for all that names an object twice (#694) | §E |
| `c170d3fdb8` | 2026-12-02 | A | fix(kernel): read the title's XMA_LOOP_DATA in XMASetLoopData (#707) | §D2 BUG-001 |
| `950b32f16a` | 2026-12-02 | O | fix(base): export ThreadStop so a stop thrown outside rexbase is caught (#714) |  |
| `0eec4fa790` | 2026-12-02 | O | fix(kernel): read NtOpenFile's arguments in order and ignore the attributes of a basic information set (#691) |  |
| `4ef76e1021` | 2026-12-01 | O | fix(kernel): accept a parenthesized type in REX_GUEST_GLOBAL |  |
| `db52a295de` | 2026-12-01 | O | feat(kernel): read title vectors that store an allocator first |  |
| `85285a154c` | 2026-12-01 | M | refactor(kernel): rename GuestVector to GuestStdVector |  |
| `8c2e351963` | 2026-12-01 | C | feat(base): expose IsDeviceName in rex/platform/file.h |  |
| `c49dae94bd` | 2026-12-01 | O | feat(kernel): Allocate host functions a runtime helper (#703) |  |
| `2c8e36eb99` | 2026-12-01 | O | fix: keep non-ASCII paths as UTF-8 on Windows (#673) |  |
| `55dfbdd5d1` | 2026-12-01 | A | fix(kernel): silence a title's audio as soon as it starts terminating (#700) | §F4 BUG-005 |
| `c26ba91436` | 2026-12-01 | M | fix(base): unlink a file mapping's shared memory name at creation on macOS (#699) |  |
| `d027cc84fd` | 2026-12-01 | O | fix(kernel): report old protection as page flags and size baseless regions in pages (#696) | §C |
| `3dfaf6d922` | 2026-12-01 | T | fix(kernel): return and limit thread suspend counts like the console (#695) | §E |
| `25d7997687` | 2026-12-01 | O | fix(xam): fix accept, FIONREAD and privileged port binds for title sockets (#692) |  |
| `f2632b5963` | 2026-11-30 | O | fix(ui): load achievement icons directly from title's XDBF if icon file doesn't exist |  |
| `e2d2bee990` | 2026-11-29 | O | fix(kernel): return the previous signal state from the event set, reset and pulse exports | §E |
| `8b1933da87` | 2026-11-29 | E | fix(base): decode macOS faults from the exception state without reading a pc that cannot be fetched | §B1 (macOS) |
| `1d5997b178` | 2026-11-29 | O | fix(kernel): report the page of a queried address and no protection for reserved pages | §C |
| `5cc6653ee5` | 2026-11-29 | E | fix(settings): return the settings of unregistered owners to their defaults when a session ends |  |
| `a22bd97527` | 2026-11-29 | T | fix(kernel): wake a waiting writer when the exclusive owner releases a read/write lock | §E |
| `1266bae540` | 2026-11-29 | O | fix(kernel): keep all 64 bits of the NtRemoveIoCompletion timeout |  |
| `a114a9b667` | 2026-11-30 | T | fix(kernel): yield on a zero delay at normal guest priority instead of sleeping on POSIX hosts | §E |
| `f160828dc5` | 2026-11-28 | O | refactor(hid): use rex::EnumSet for pad button masks |  |
| `6a7c84365a` | 2026-11-28 | O | feat(ui): show messages through the platform box when there is no window |  |
| `c627174fd8` | 2026-11-28 | O | perf(base): cache REX_INTERFACE lookups per interface |  |
| `81e184c168` | 2026-11-28 | C | fix: use the error code overloads of std::filesystem |  |
| `0f0a53328f` | 2026-11-28 | T | fix(xam): install content without holding the leaf lock | §F |
| `1e492a8c9e` | 2026-11-28 | O | fix(base): resolve old names in the settings registry Find |  |
| `1660e61804` | 2026-11-28 | T | refactor(kernel): log the critical section spin bound at trace level |  |
| `dda5fb1035` | 2026-11-28 | O | feat(base): report logging while a leaf lock is held |  |
| `c71abdf25d` | 2026-11-28 | M | refactor(kernel): fold the workspace range bookkeeping into WorkspaceHeap |  |
| `e118973da2` | 2026-11-28 | O | refactor(base): find an interface only in the modules that list it |  |
| `61f35e1120` | 2026-11-14 | M | fix(base): check a pointer in the host allocator before freeing it in every build |  |
| `1ee4530370` | 2026-11-28 | C | fix(filesystem): run the whole delta list of a XEX header patch |  |
| `eb30785cf4` | 2026-11-28 | O | fix(xam): return the console language from XamGetLanguage |  |
| `f24653ae99` | 2026-11-22 | C | feat(filesystem): accept a disc image as the game root |  |
| `a1374fdfcb` | 2026-11-27 | C | feat(kernel): add GetTitleExitReasonName for a lowercase name of each exit reason |  |
| `a559480509` | 2026-11-27 | O | fix(app): warn on a refused or unknown setting and keep the earlier value |  |
| `90f3089477` | 2026-11-27 | O | fix(settings): check Allowed for every setting type |  |
| `41816f9e40` | 2026-11-27 | O | feat(xam): add GetLanguageForLocales with the languages a title accepts |  |
| `f355a700af` | 2026-11-27 | O | feat(platform): add GetPreferredLocales for the host locales without the UI driver |  |
| `4b37110be0` | 2026-11-27 | O | feat(perf): add REX_PROFILE_PLOT_CONFIG to set a plot's format |  |
| `cdc279bec9` | 2026-11-27 | O | feat(logging): add REXLOG_CAT_FIRST and WARN_FIRST to log the first hits of a site |  |
| `df6e75829d` | 2026-11-27 | O | feat(settings): retire the old flat setting names of earlier SDKs |  |
| `4499a3821a` | 2026-12-03 | T | fix(app): take the instance lock after the config loads |  |
| `9a57a89abb` | 2026-11-28 | E | fix(rexglue): show SDK log lines at warn and above by default |  |
| `3fb2f3cb7d` | 2026-11-28 | O | feat(app): let a title app override OnStop |  |
| `e551f93009` | 2026-11-27 | O | feat(app): add GetCommandLine for the named command line values |  |

### First contained in v0.14.0 (32 commits)

| hash | date | cat | subject | detail |
|---|---|---|---|---|
| `47f1115bb5` | 2026-12-07 | O | docs: update and cleanup docs |  |
| `d624a315d9` | 2026-12-07 | C | feat: add standard exit codes |  |
| `b4c8217146` | 2026-12-06 | O | fix(base): stop on an interface lookup that finds the name at another version |  |
| `6196b96e3f` | 2026-12-06 | E | fix: stop copying exceptions in settings, codegen, the terminate wait and the test harnesses |  |
| `28d9c13321` | 2026-12-06 | O | fix(kernel): set the last error when MoveFileA or RemoveDirectoryA fails |  |
| `6899cb12e2` | 2026-12-07 | O | feat(hid): let a modifier key alone be a key binding (#710) |  |
| `971e765a8f` | 2026-12-06 | M | fix(kernel): release, decommit and protect a physical heap range under one lock | §C3 BUG-008 |
| `18aca7451e` | 2026-12-06 | K | fix(kernel): check the handle in IoDismountVolumeByFileHandle |  |
| `5899c92751` | 2026-12-06 | K | fix(xam): return a task handle from XamTaskSchedule and close it in XamTaskCloseHandle | §E BUG-007 (H9) |
| `c2ffbd0dec` | 2026-12-06 | O | feat(hid): add a setting for pad input while the window is not focused |  |
| `d48a36c413` | 2026-12-06 | T | fix(base): park a POSIX thread that is suspended after it was created suspended (#719) | §E BUG-007 (H7) |
| `05e0dbd0fd` | 2026-12-06 | C | fix(kernel): return pending for asynchronous reads and writes on an STFS device (#659) | §F |
| `dd8edce3e1` | 2026-12-06 | O | feat(kernel): implement StfsCreateDevice and StfsControlDevice for a cache partition |  |
| `6eae09b0d9` | 2026-12-06 | K | fix(kernel): return the volume size of the handle from the disk geometry and partition ioctls |  |
| `6ee998d0d5` | 2026-12-06 | M | feat(filesystem): mount Partition0 and the cache partitions of Harddisk0 in host memory |  |
| `0d34ecf989` | 2026-12-06 | M | feat(filesystem): add a mount type that holds its files in host memory |  |
| `9bbd10c0cb` | 2026-12-05 | C | feat(filesystem): mount a project's file tree as the game |  |
| `b9b8aacafc` | 2026-12-05 | C | feat(filesystem): take the writes of a read only game source in a write overlay |  |
| `9549bb3a82` | 2026-12-05 | C | feat(filesystem): add and remove VFS overlays on a live mount |  |
| `b674adc16a` | 2026-12-05 | C | feat(filesystem): lay ordered read only sources over a mount |  |
| `9b5625193f` | 2026-12-05 | C | feat(filesystem): mount a disc image or package as the game |  |
| `26545410ee` | 2026-12-05 | C | refactor(filesystem): build every mount from layers over one node tree |  |
| `5db99adff6` | 2026-12-05 | C | fix(kernel): return a failure status for every file error |  |
| `4b75f4ef48` | 2026-12-05 | C | fix(filesystem): resolve a path through the longest matching mount and link | §F2 BUG-004 |
| `858574528f` | 2026-12-05 | E | fix(kernel): hand a released critical section and an auto-reset signal to the queued waiter | §E BUG-007 (H8) |
| `a15e8cc1c7` | 2026-12-05 | C | fix(xam): implement disc swap kernel functions (#656) |  |
| `67003f1e3c` | 2026-12-07 | O | fix(hid): select no input drivers in a tool run |  |
| `e7d7a6fcf3` | 2026-12-07 | C | fix(app): end a command line error with an exit code and no dialog |  |
| `b7b00a3039` | 2026-12-06 | O | fix(app): report unknown settings before a tool action runs |  |
| `1067d550fd` | 2026-12-06 | O | docs(app): reword comments in the action and app headers |  |
| `67f0ce9e44` | 2026-12-06 | C | feat(app): add tool actions that run with no driver and exit |  |
| `1448fde372` | 2026-12-06 | O | fix(app): read the environment and the command line before the modules load |  |

### First contained in dev-only (42 commits)

| hash | date | cat | subject | detail |
|---|---|---|---|---|
| `7c22a5c443` | 2026-12-12 | O | feat(base): order a module after a named module with REX_AFTER_MODULE |  |
| `e371fe601a` | 2026-12-12 | C | feat(kernel): send title launch and unload to modules that serve ITitleEvents |  |
| `8328622d12` | 2026-12-12 | C | feat(kernel): unload a title with a reason | §F4 BUG-005 |
| `9882047b23` | 2026-12-12 | O | docs(kernel): document title.update_root as the update: mount only |  |
| `c039547d16` | 2026-12-12 | O | feat(kernel): require the XAM interfaces at Connect |  |
| `47ca3c8dcd` | 2026-12-12 | O | feat(base): start modules in the order of their declared needs |  |
| `fcc64b31cb` | 2026-12-12 | O | feat(base): declare a module in its class with rex::Module and the REX_SERVES and REX_NEEDS macros |  |
| `a8d5bf297c` | 2026-12-12 | O | refactor(base): hold the core boundary in ModuleGroup |  |
| `50afe3e70b` | 2026-12-12 | E | fix(base): count a host thread from its creation until its exit signal | §E |
| `71a2d5c354` | 2026-12-06 | O | feat(perf): add per frame counter CSV, run limits and GPU timing to the command processors (#736) |  |
| `a40b6280fe` | 2026-12-11 | O | feat(app): reload the runtime above core in the same process with rex::app::RequestReload |  |
| `9cdb797951` | 2026-12-11 | O | feat(base): keep core modules loaded across runs with Config::core_modules and rex::UnloadToCore |  |
| `704ff3b581` | 2026-12-11 | C | feat(base): stop the modules after a mark in ModuleGroup and skip disconnected modules in lookups |  |
| `96dfcc1741` | 2026-12-11 | C | refactor(kernel): require only settings, logger and filesystem and unbind XAM forwards on a failed Init |  |
| `a7ab7c5ad0` | 2026-12-11 | O | feat(app): add REX_UI, REX_INPUT, REX_GRAPHICS, REX_AUDIO and REX_FILES |  |
| `17f450d53d` | 2026-12-11 | O | fix(ui): return from DrawOverlays while a title unloads |  |
| `26cd19ee34` | 2026-12-11 | M | feat(kernel): REX_GUEST_PTR and REX_GUEST_LOAD read guest memory through the process runtime from any thread |  |
| `ff5423b858` | 2026-12-11 | T | fix(kernel): GuestGlobal GetHost and TryGetHost read through the process runtime on a thread with no ThreadState |  |
| `505d9c644a` | 2026-12-11 | C | fix(kernel): TitleState::Shutdown clears the process runtime after the title stopped callback |  |
| `e3d2e94938` | 2026-12-11 | O | refactor(base): remove the REX_COMPILER_MSVC branches |  |
| `fcf7cb5d2c` | 2026-12-11 | O | fix(xam): route RtlDebugPrint to the title debug output |  |
| `445a8a53e2` | 2026-12-10 | O | feat(app): select the variant module by section digest |  |
| `e8b0271175` | 2026-12-10 | O | feat(codegen): resolve named guest addresses per variant |  |
| `40c7f18c4d` | 2026-12-10 | O | feat(ppc): bind hooks and host calls to the selected variant |  |
| `576ec3d382` | 2026-12-10 | O | feat(codegen): write one generated tree per variant of the manifest |  |
| `17e5ac0ff5` | 2026-12-10 | O | fix(base): skip a module in lookups until its Init returns |  |
| `f490093f28` | 2026-12-09 | O | feat(kernel): load the recompiled code through a module that TitleApp adds to the module group |  |
| `d21d8a725b` | 2026-12-09 | O | feat(kernel): add IRecompiledImage and RecompiledModule |  |
| `fa3a7cff85` | 2026-12-09 | T | feat(base): add IModuleLoader and a lock over the module group lists |  |
| `c2cc6aef7a` | 2026-12-09 | O | feat(kernel): refuse a game executable whose section digest differs from the recompiled code |  |
| `8080d38e82` | 2026-12-09 | O | feat(codegen): write the section digest of each binary into its PPCImage |  |
| `2737103a29` | 2026-12-09 | C | feat(filesystem): read the section digest of an XEX and of a game executable |  |
| `2e70d747a6` | 2026-12-09 | O | feat(app): add the OnTitleUnload hook and TitleRuntime::OnTitleStopped |  |
| `7e3ecfa560` | 2026-12-07 | A | fix(xma): free the AVPacket, keep the init read offset and fix the context merge and drain (#738) | §D1 BUG-001 |
| `7098dd813f` | 2026-12-08 | A | fix(xma): handle split XMA1 frame headers across 2 KB packets (#737) | §D2 BUG-001 |
| `00ff242a9c` | 2026-12-12 | O | test(app): select another variant after a reload |  |
| `4603464f09` | 2026-12-12 | O | docs(app): document the module lists as sets |  |
| `bcc3e9d57b` | 2026-12-09 | O | feat(rexglue): discover project manifests and allow init without an existing XEX (#745) |  |
| `d218021973` | 2026-12-11 | C | feat(app): add SaveSettings |  |
| `737aed2998` | 2026-12-11 | O | feat(app): add RequestTitleRestart |  |
| `cd1c020f0a` | 2026-12-11 | C | fix(app): discard a title exit queued by an earlier launch in TitleApp | §F4 |
| `5f7e1d4b6f` | 2026-12-08 | O | fix(codegen): take a jump table bound from the branch before the dispatch |  |
