#!/usr/bin/env python3
"""Checks LOT-05C's A-candidate: what its patches may touch, what they did to the source, what the
signal-handler code may call, and that the builds it must not disturb have not moved.

The A-candidate is the eleven-patch SDK plus patches/rexglue-sdk-candidate-a/ (three diagnostics,
then three back-ports), built by nix/rexglue-sdk-candidate-a.nix. Four checks, one per subcommand:

    check_candidate_a.py patches [--dir patches/rexglue-sdk-candidate-a]

  (also run on patches/rexglue-sdk-experimental, the experimental patch 0201 built on top of the
  A-candidate by the experimental-edram attribute, outside it)

  Every file a patch touches is under src/ (but not src/codegen/) or tests/. So no installed
  header, no code generation template and nothing of the code generator changes, and the game's
  generated text cannot change. (Whether the objects compiled from it are the same also depends
  on the compiler, its flags and the installed headers as built: the owner's machine checks that,
  docs/LOT-05C-B_LOCAL_MANDATES.md M4 step 5.) A patch that touches anything else is refused.
  The A-candidate's patches are numbered 01NN, the experimental ones 02NN: each folder accepts
  only its own numbering.

    check_candidate_a.py source --source DIR --expect diagnostics|full [--experimental-edram]

  Reads a patched SDK tree (the derivation runs it after patching, before compiling). The three
  diagnostics must be wired where they belong. With --expect full the three back-ports must be in
  place; with --expect diagnostics the code they replace must still be as at the pin, so the
  diagnostic variant cannot silently carry a back-port. Without --experimental-edram the
  experimental patch 0201 must be absent (the A-candidate excludes it); with it, it must be present
  with its setting defaulting to the SDK's behaviour.

    check_candidate_a.py objects --build DIR [--nm NM]

  Reads the undefined symbols of the object files that run inside the SIGSEGV handler (the signal
  half of patch 0101). Each must be on the allow-list below -- functions POSIX lists as
  async-signal-safe, memcpy/memset, and the two thread-local readers the code was read to use --
  or be defined by one of those same objects. Anything else (a logger, malloc, a mutex, dladdr,
  backtrace) is refused. The derivation runs it after compiling.

    check_candidate_a.py evaluate [--flake DIR] [--nix NIX]

  The eleven-patch SDK -- the one the current Linux candidate was built against -- still
  evaluates to the store path nix/candidate-sdk.json records, and the two candidate attributes
  evaluate to their own names, different from every recorded build. Needs nix; without it exits 2.

Exit 0 when everything holds, 1 when something does not, 2 when the question cannot be answered.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PATCH_DIR = REPO / "patches" / "rexglue-sdk-candidate-a"
CANDIDATE_JSON = REPO / "nix" / "candidate-sdk.json"
REFERENCE_JSON = REPO / "nix" / "reference-sdk.json"

ALLOWED_PREFIXES = ("src/", "tests/")
REFUSED_PREFIXES = ("src/codegen/",)

SIGNAL_OBJECTS = (
    "src/core/CMakeFiles/rexcore.dir/unclaimed_fault_state.cpp.o",
    "src/core/CMakeFiles/rexcore.dir/unclaimed_fault_posix.cpp.o",
    "src/system/CMakeFiles/rexruntime.dir/guest_fault_snapshot.cpp.o",
)

# Undefined symbols the signal half may reference, demangled. The C library ones are on the POSIX
# list of async-signal-safe functions (open, read, write, close) or are as good as on it on Linux
# (syscall for SYS_gettid, memcpy, memset; __errno_location only returns the thread's errno). The
# two C++ functions were read for this: each returns a thread-local of the runtime library and
# does nothing else (src/core/threading.cpp and src/system/thread_state.cpp at the pin).
# __stack_chk_fail is reached only on a smashed stack, where the process is lost anyway.
ALLOWED_UNDEFINED = {
    "_GLOBAL_OFFSET_TABLE_",
    "memcpy",
    "memset",
    "open",
    "open64",
    "read",
    "write",
    "close",
    "syscall",
    "__errno_location",
    "__stack_chk_fail",
    "rex::thread::current_thread_id()",
    "rex::runtime::ThreadState::Get()",
}


class CannotTell(Exception):
    pass


# ---------------------------------------------------------------------------------------------
# patches

DIFF_LINE = re.compile(r"^diff --git a/(\S+) b/(\S+)$")


# The lines GNU patch -- what nixpkgs applies a patch with -- takes a file's name from. A patch
# whose `diff --git` line names one file and whose `---`/`+++` lines name another would otherwise
# pass this check and write the other.
FILE_LINE = re.compile(r"^(?:---|\+\+\+) (?:[ab]/)?(\S+)")


def touched_files(patch_text):
    files = []
    for line in patch_text.splitlines():
        m = DIFF_LINE.match(line)
        if m:
            files.extend({m.group(1), m.group(2)})
            continue
        m = FILE_LINE.match(line)
        if m and m.group(1) != "/dev/null":
            files.append(m.group(1))
    return files


def check_patches(args):
    folder = Path(args.dir)
    patches = sorted(folder.glob("*.patch"))
    series = "02" if folder.resolve().name == "rexglue-sdk-experimental" else "01"
    if not patches:
        raise CannotTell(f"no *.patch in {folder}")
    problems = []
    for patch in patches:
        if not re.match(rf"^{series}\d\d-[a-z0-9-]+\.patch$", patch.name):
            problems.append(f"{patch.name}: not named {series}NN-<words>.patch, the numbering of "
                            f"{folder.name}")
        files = touched_files(patch.read_text(encoding="utf-8"))
        if not files:
            problems.append(f"{patch.name}: touches no file")
        for name in sorted(set(files)):
            if name.startswith(REFUSED_PREFIXES) or not name.startswith(ALLOWED_PREFIXES):
                problems.append(f"{patch.name}: touches {name}, outside src/ (less src/codegen/) "
                                "and tests/")
        print(f"ok    {patch.name}: {len(set(files))} file(s)" if not any(
            p.startswith(patch.name) for p in problems) else f"BAD   {patch.name}")
    if problems:
        print(f"REFUSED: {len(problems)} problem(s)")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print(f"OK: the {len(patches)} patches touch only src/ (less src/codegen/) and tests/: no "
          "installed header, template or code generator changes")
    return 0


# ---------------------------------------------------------------------------------------------
# source

def read(root, relative):
    path = Path(root) / relative
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise CannotTell(f"cannot read {path}: {exc}") from exc


def read_if(root, relative):
    """The file's text, or "" when the tree does not have it (a file a patch adds)."""
    return read(root, relative) if (Path(root) / relative).exists() else ""


def function_body(text, signature, next_signature):
    start = text.find(signature)
    if start < 0:
        return None
    end = text.find(next_signature, start)
    return text[start:end if end >= 0 else len(text)]


def gamma_branch(text):
    """The comparison that opens the 8888 <-> 8888_GAMMA conversion, or None."""
    anchor = text.find("// Color space conversion between k_8_8_8_8 and")
    if anchor < 0:
        return None
    m = re.search(r"if \(dest_color_format (==|!=) xenos::ColorRenderTargetFormat::k_8_8_8_8\) \{",
                  text[anchor:anchor + 400])
    return m.group(1) if m else None


def check_source(args):
    root = Path(args.source)
    full = args.expect == "full"
    results = []

    def need(label, condition, detail):
        results.append((label, bool(condition), detail))

    # 0101: the handler reports, after the handlers, and the report is logged from the vsync thread.
    handler = read(root, "src/core/exception_handler_posix.cpp")
    loop = handler.find("for (size_t i = 0; i < rex::countof(handlers_) && handlers_[i].first; ++i)")
    call = handler.find("rex::arch::unclaimed_fault::OnUnclaimedFault(")
    need("0101 handler", loop >= 0 and call > loop,
         "OnUnclaimedFault is called after the loop over the handlers")
    need("0101 log", "rex::arch::unclaimed_fault::LogPendingReport();" in
         read(root, "src/graphics/graphics_system.cpp"),
         "the vsync thread logs the recorded report")
    memory = read(root, "src/system/xmemory.cpp")
    need("0101 provider", "SetGuestSnapshotProvider(" in memory,
         "the runtime registers the guest snapshot provider")

    # 0101, reserve R-41: stack words are copied only as far as the readable mapping that holds the
    # stack pointer allows.
    posix = read_if(root, "src/core/unclaimed_fault_posix.cpp")
    need("0101 stack", "StackWordsToCopy(" in posix and "readable" in
         read_if(root, "src/core/unclaimed_fault_report.h"),
         "the stack words copied are bounded by a readable mapping (StackWordsToCopy)")

    # 0102: the original line stays, and the report follows it before the refusal returns.
    original = 'REXSYS_ERROR("BaseHeap::Release failed because address is not a region start");'
    at = memory.find(original)
    report_at = memory.find("release_report::Report(failure);", at)
    return_at = memory.find("return false;", at)
    need("0102 heap release", memory.count(original) == 1 and 0 <= report_at < return_at,
         "the original line is kept once and the report follows it")

    # 0103: the callback counts, the worker reports.
    need("0103 audio", "GlobalUnderrunCounter().OnCallback(" in
         read(root, "src/audio/sdl/sdl_audio_driver.cpp") and
         "UnderrunReporter" in read(root, "src/audio/audio_system.cpp"),
         "the SDL callback counts and the audio worker reports")

    # 0104: the gamma conversion direction, both backends.
    for backend in ("vulkan", "d3d12"):
        op = gamma_branch(read(root, f"src/graphics/{backend}/render_target_cache.cpp"))
        want = "==" if full else "!="
        need(f"0104 gamma {backend}", op == want,
             f"the conversion opens with dest_color_format {want} k_8_8_8_8 "
             f"({'back-ported' if full else 'as at the pin'}); found {op or 'nothing'}")

    # 0105: DeliverAPCs frees only the SDK's own APCs.
    body = function_body(read(root, "src/system/xthread.cpp"), "void XThread::DeliverAPCs() {",
                         "void XThread::RundownAPCs()")
    if body is None:
        need("0105 apc", False, "XThread::DeliverAPCs not found")
    else:
        frees = body.count("SystemHeapFree(apc_ptr)")
        if full:
            need("0105 apc", "needs_freeing" not in body and frees == 1,
                 f"one free, of the SDK's own APC, and no needs_freeing (found {frees} free(s))")
        else:
            need("0105 apc", "needs_freeing" in body and frees == 2,
                 f"as at the pin: needs_freeing and two frees (found {frees} free(s))")

    # 0106: stale names removed before the new name is made.
    remove_at = memory.find('RemoveStaleFileMappings("xenia_memory_")')
    create_at = memory.find('CreateFileMappingName("xenia_memory_")')
    if full:
        need("0106 shm", 0 <= remove_at < create_at,
             "the stale names are removed before the new name is created")
    else:
        need("0106 shm", remove_at < 0 and create_at < 0, "as at the pin: no stale-name removal")

    if full:
        # Reserve R-43: only the exact name form, and a name is removed only for a dead process.
        stale = read_if(root, "src/core/stale_file_mappings.cpp")
        need("0106 exact form", "ParseFileMappingName(" in stale and "ESRCH" in stale,
             "names are parsed in their exact form, and removed only when kill says ESRCH")

    # 0201, experimental: absent from the A-candidate; when asked for, present with the SDK's
    # behaviour as its default.
    cache = read(root, "src/graphics/pipeline/render_target/cache.cpp")
    default_on = "REXCVAR_DEFINE_BOOL(edram_wrap_render_targets, true," in cache
    present = "edram_wrap_render_targets" in cache or \
        (root / "src/graphics/pipeline/render_target/edram_wrap.h").exists()
    if args.experimental_edram:
        need("0201 edram", default_on and "LastRenderTargetEndTiles(" in cache,
             "the experimental setting is there, and on by default (the SDK's behaviour)")
    else:
        need("0201 edram", not present, "the experimental patch 0201 is not there")

    for label, ok, detail in results:
        print(f"{'ok   ' if ok else 'BAD  '} {label}: {detail}")
    bad = [r for r in results if not r[1]]
    if bad:
        print(f"REFUSED: {len(bad)} check(s) of the {args.expect} variant failed")
        return 1
    print(f"OK: the source is the {args.expect} variant of the A-candidate")
    return 0


# ---------------------------------------------------------------------------------------------
# objects

def nm_symbols(nm, obj, defined):
    cmd = [nm, "-C", "--defined-only" if defined else "-u", str(obj)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CannotTell(f"could not run {' '.join(cmd)}: {exc}") from exc
    if r.returncode != 0:
        raise CannotTell(f"{' '.join(cmd)} failed: {r.stderr.strip()}")
    names = set()
    for line in r.stdout.splitlines():
        line = line.rstrip()
        if not line or line.endswith(":"):
            continue
        parts = line.split(None, 2) if defined else line.split(None, 1)
        if defined and len(parts) == 3:
            names.add(parts[2])
        elif not defined and len(parts) == 2:
            names.add(parts[1])
    return names


def check_objects(args):
    build = Path(args.build)
    nm = args.nm or os.environ.get("NM") or shutil.which("nm")
    if not nm:
        raise CannotTell("no nm on the path")
    objects = [build / relative for relative in SIGNAL_OBJECTS]
    missing = [str(o) for o in objects if not o.is_file()]
    if missing:
        raise CannotTell("object file(s) not found: " + ", ".join(missing))
    defined = set()
    for obj in objects:
        defined |= nm_symbols(nm, obj, True)
    problems = []
    for obj in objects:
        undefined = nm_symbols(nm, obj, False)
        refused = sorted(name for name in undefined
                         if name not in ALLOWED_UNDEFINED and name not in defined)
        for name in refused:
            problems.append(f"{obj.name} calls {name}")
        print(f"{'ok   ' if not refused else 'BAD  '} {obj.name}: {len(undefined)} undefined "
              f"symbol(s), {len(refused)} refused")
    if problems:
        print(f"REFUSED: the signal half calls {len(problems)} function(s) that are not known to be "
              "async-signal-safe")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print("OK: the signal half calls only async-signal-safe functions and its own")
    return 0


# ---------------------------------------------------------------------------------------------
# evaluate

def check_evaluate(args):
    try:
        data = json.loads(Path(args.candidate_json).read_text(encoding="utf-8"))
        eleven = data["eleven"]
        candidates = data["candidates"]
        refs = json.loads(Path(args.reference_json).read_text(encoding="utf-8"))["references"]
        recorded = {eleven["out_path"]} | {entry["out_path"] for entry in refs.values()}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise CannotTell(f"the record could not be read: {exc}") from exc
    nix = args.nix or shutil.which("nix")
    if not nix:
        raise CannotTell("nix is not on the path, so the flake cannot be evaluated here")

    def out_path(attribute):
        cmd = [nix, "eval", "--raw", f"{args.flake}#{attribute}.outPath"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise CannotTell(f"could not run {' '.join(cmd)}: {exc}") from exc
        if r.returncode != 0 or not r.stdout.strip():
            raise CannotTell(f"{' '.join(cmd)} failed:\n{r.stderr.strip()}")
        return r.stdout.strip()

    problems = []
    got = out_path(eleven["attribute"])
    if got == eleven["out_path"]:
        print(f"ok    {eleven['attribute']} still evaluates to {got}")
    else:
        problems.append(f"{eleven['attribute']} evaluates to {got}, and the current candidate was "
                        f"built against {eleven['out_path']}")
    for attribute, suffix in sorted(candidates.items()):
        got = out_path(attribute)
        if got in recorded:
            problems.append(f"{attribute} evaluates to a recorded build, {got}")
        elif not got.endswith(suffix):
            problems.append(f"{attribute} evaluates to {got}, whose name does not end in '{suffix}'")
        else:
            print(f"ok    {attribute} evaluates to {got}, its own")
    if problems:
        print(f"REFUSED: {len(problems)} problem(s)")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print("OK: the eleven-patch SDK has not moved, and each candidate is a build of its own")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("patches")
    p.add_argument("--dir", default=str(PATCH_DIR))
    s = sub.add_parser("source")
    s.add_argument("--source", required=True)
    s.add_argument("--expect", required=True, choices=("diagnostics", "full"))
    s.add_argument("--experimental-edram", action="store_true")
    o = sub.add_parser("objects")
    o.add_argument("--build", required=True)
    o.add_argument("--nm")
    e = sub.add_parser("evaluate")
    e.add_argument("--flake", default=str(REPO))
    e.add_argument("--nix")
    e.add_argument("--timeout", type=int, default=900)
    e.add_argument("--candidate-json", default=str(CANDIDATE_JSON), help=argparse.SUPPRESS)
    e.add_argument("--reference-json", default=str(REFERENCE_JSON), help=argparse.SUPPRESS)
    args = ap.parse_args(argv[1:])
    handlers = {"patches": check_patches, "source": check_source, "objects": check_objects,
                "evaluate": check_evaluate}
    try:
        return handlers[args.command](args)
    except CannotTell as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
