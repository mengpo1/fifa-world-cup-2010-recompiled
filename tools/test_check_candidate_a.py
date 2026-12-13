#!/usr/bin/env python3
"""Tests for tools/check_candidate_a.py, on synthetic patches, source trees, an nm and a nix.

Nothing is compiled or evaluated: a "source tree" holds only the files the checker reads, written
in the pin's form or in the patched form; "nm" and "nix" are small scripts answering from a table.
What is tested is the decision, and above all the refusals.

    python3 tools/test_check_candidate_a.py
"""

import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_candidate_a.py"
failures = []


def run(args, env=None):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                       env=env)
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def patch_touching(*files):
    return "".join(f"diff --git a/{f} b/{f}\n--- a/{f}\n+++ b/{f}\n@@ -1 +1 @@\n-a\n+b\n"
                   for f in files)


# ---------------------------------------------------------------------------- source fixtures

GAMMA = """          // Color space conversion between k_8_8_8_8 and
          // k_8_8_8_8_GAMMA.
          if (dest_color_format {op} xenos::ColorRenderTargetFormat::k_8_8_8_8) {{
            convert();
          }}
"""

APC_PIN = """void XThread::DeliverAPCs() {
    bool needs_freeing = apc->kernel_routine != XAPC::kDummyKernelRoutine;
    } else {
      mem->SystemHeapFree(apc_ptr);
      needs_freeing = false;
    }
    if (needs_freeing) {
      mem->SystemHeapFree(apc_ptr);
    }
}

void XThread::RundownAPCs() {
  mem->SystemHeapFree(apc_ptr);
}
"""

APC_FIXED = """void XThread::DeliverAPCs() {
    } else {
      mem->SystemHeapFree(apc_ptr);
    }
}

void XThread::RundownAPCs() {
  mem->SystemHeapFree(apc_ptr);
}
"""

EDRAM = ("REXCVAR_DEFINE_BOOL(edram_wrap_render_targets, true, \"GPU\", \"...\");\n"
         ": LastRenderTargetEndTiles(edram_bases_sorted[0].first, wrap)) -\n")

RELEASE = ('    REXSYS_ERROR("BaseHeap::Release failed because address is not a region start");\n'
           '{report}    return false;\n')


def source_tree(root, diagnostics=True, backports=False, edram=False, **override):
    """A tree with only what the checker reads. `override` replaces whole files."""
    files = {
        "src/core/exception_handler_posix.cpp":
            "for (size_t i = 0; i < rex::countof(handlers_) && handlers_[i].first; ++i) {}\n" +
            ("rex::arch::unclaimed_fault::OnUnclaimedFault(signal_number);\n" if diagnostics else ""),
        "src/graphics/graphics_system.cpp":
            "rex::arch::unclaimed_fault::LogPendingReport();\n" if diagnostics else "vblank();\n",
        "src/system/xmemory.cpp":
            ("SetGuestSnapshotProvider(&x);\n" if diagnostics else "") +
            ('rex::memory::RemoveStaleFileMappings("xenia_memory_");\n'
             'file_name_ = rex::memory::CreateFileMappingName("xenia_memory_");\n' if backports
             else 'file_name_ = fmt::format("xenia_memory_{}", ticks);\n') +
            RELEASE.format(report="    release_report::Report(failure);\n" if diagnostics else ""),
        "src/audio/sdl/sdl_audio_driver.cpp":
            "GlobalUnderrunCounter().OnCallback(f, s);\n" if diagnostics else "pop();\n",
        "src/audio/audio_system.cpp": "sdl::UnderrunReporter r;\n" if diagnostics else "loop();\n",
        "src/graphics/vulkan/render_target_cache.cpp": GAMMA.format(op="==" if backports else "!="),
        "src/graphics/d3d12/render_target_cache.cpp": GAMMA.format(op="==" if backports else "!="),
        "src/system/xthread.cpp": APC_FIXED if backports else APC_PIN,
        "src/core/unclaimed_fault_posix.cpp":
            "size_t words = StackWordsToCopy(*mapping, sp);\n" if diagnostics else "",
        "src/core/unclaimed_fault_report.h": "bool readable = false;\n" if diagnostics else "",
        "src/core/stale_file_mappings.cpp":
            "if (!ParseFileMappingName(n, prefix, &pid)) continue;\nif (errno == ESRCH) {}\n"
            if backports else "",
        "src/graphics/pipeline/render_target/cache.cpp":
            (EDRAM if edram else "") + "REXCVAR_DEFINE_BOOL(mrt_edram_used_range_clamp_to_min, true,\n",
    }
    if edram:
        files["src/graphics/pipeline/render_target/edram_wrap.h"] = "LastRenderTargetEndTiles\n"
    files.update(override)
    for relative, text in files.items():
        write(root / relative, text)
    return root


def make_script(path, body):
    write(path, "#!" + sys.executable + "\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()

    # ------------------------------------------------------------------------ patches
    good = root / "good"
    write(good / "0101-a-diagnostic.patch", "Header text.\n\n" +
          patch_touching("src/core/x.cpp", "tests/unit/core/x_test.cpp"))
    write(good / "0102-a-backport.patch", patch_touching("src/system/xthread.cpp"))
    write(good / "README.md", patch_touching("include/rex/not-a-patch.h"))
    code, out = run(["patches", "--dir", str(good)])
    expect("patches under src/ and tests/ are accepted", code, out, 0, "touch only src/")

    for label, files in (
        ("an installed header", ["include/rex/memory/utils.h"]),
        ("a code generation template", ["resources/templates/codegen/pch_h.inja"]),
        ("the code generator", ["src/codegen/builders/memory.cpp"]),
        ("the build system outside src/", ["cmake/rexglue_target.cmake"]),
        ("a third-party file", ["thirdparty/SDL/src/x.c"]),
    ):
        bad = root / ("bad-" + label.replace(" ", "-"))
        write(bad / "0101-x.patch", patch_touching("src/core/x.cpp", *files))
        code, out = run(["patches", "--dir", str(bad)])
        expect(f"a patch touching {label} is refused", code, out, 1, files[0])

    # A `diff --git` line naming one file and `---`/`+++` lines naming another: GNU patch, which
    # applies the patch in the derivation, writes the file the `+++` line names.
    disguised = root / "disguised"
    write(disguised / "0101-x.patch",
          "diff --git a/src/core/x.cpp b/src/core/x.cpp\n"
          "--- a/include/rex/memory/utils.h\n+++ b/include/rex/memory/utils.h\n"
          "@@ -1 +1 @@\n-a\n+b\n")
    code, out = run(["patches", "--dir", str(disguised)])
    expect("a patch whose +++ line names an installed header is refused", code, out, 1,
           "include/rex/memory/utils.h")

    misnamed = root / "misnamed"
    write(misnamed / "0012-x.patch", patch_touching("src/core/x.cpp"))
    code, out = run(["patches", "--dir", str(misnamed)])
    expect("a patch not numbered 01NN is refused", code, out, 1, "not named 01NN")
    experimental_in_a = root / "a-folder" / "rexglue-sdk-candidate-a"
    write(experimental_in_a / "0201-x.patch", patch_touching("src/core/x.cpp"))
    code, out = run(["patches", "--dir", str(experimental_in_a)])
    expect("an experimental 02NN patch in the A-candidate's folder is refused", code, out, 1,
           "not named 01NN")
    a_in_experimental = root / "e-folder" / "rexglue-sdk-experimental"
    write(a_in_experimental / "0107-x.patch", patch_touching("src/core/x.cpp"))
    code, out = run(["patches", "--dir", str(a_in_experimental)])
    expect("a 01NN patch in the experimental folder is refused", code, out, 1, "not named 02NN")
    write(a_in_experimental.parent / "ok" / "rexglue-sdk-experimental" / "0201-x.patch",
          patch_touching("src/core/x.cpp"))
    code, out = run(["patches", "--dir",
                     str(a_in_experimental.parent / "ok" / "rexglue-sdk-experimental")])
    expect("a 02NN patch in the experimental folder is accepted", code, out, 0, "touch only src/")

    empty = root / "empty"
    empty.mkdir()
    code, out = run(["patches", "--dir", str(empty)])
    expect("a folder without patches cannot be checked", code, out, 2, "no *.patch")

    # ------------------------------------------------------------------------ source
    diag = source_tree(root / "src-diag", diagnostics=True, backports=False)
    full = source_tree(root / "src-full", diagnostics=True, backports=True)
    pin = source_tree(root / "src-pin", diagnostics=False, backports=False)

    code, out = run(["source", "--source", str(diag), "--expect", "diagnostics"])
    expect("the diagnostic variant is recognised", code, out, 0, "diagnostics variant")
    code, out = run(["source", "--source", str(full), "--expect", "full"])
    expect("the full variant is recognised", code, out, 0, "full variant")
    code, out = run(["source", "--source", str(full), "--expect", "diagnostics"])
    expect("a diagnostic build that carries the back-ports is refused", code, out, 1, "0104 gamma")
    code, out = run(["source", "--source", str(diag), "--expect", "full"])
    expect("a full build without the back-ports is refused", code, out, 1, "0105 apc")
    code, out = run(["source", "--source", str(pin), "--expect", "diagnostics"])
    expect("the pin itself is not the diagnostic variant", code, out, 1, "0101 handler")

    half_gamma = source_tree(root / "src-half-gamma", diagnostics=True, backports=True, **{
        "src/graphics/d3d12/render_target_cache.cpp": GAMMA.format(op="!=")})
    code, out = run(["source", "--source", str(half_gamma), "--expect", "full"])
    expect("a gamma back-port on one backend only is refused", code, out, 1, "0104 gamma d3d12")

    early = source_tree(root / "src-early", diagnostics=True, backports=False, **{
        "src/core/exception_handler_posix.cpp":
            "rex::arch::unclaimed_fault::OnUnclaimedFault(signal_number);\n"
            "for (size_t i = 0; i < rex::countof(handlers_) && handlers_[i].first; ++i) {}\n"})
    code, out = run(["source", "--source", str(early), "--expect", "diagnostics"])
    expect("a report made before the handlers had their say is refused", code, out, 1,
           "0101 handler")

    lost_line = source_tree(root / "src-lost-line", diagnostics=True, backports=False, **{
        "src/system/xmemory.cpp": "SetGuestSnapshotProvider(&x);\n"
                                  "file_name_ = fmt::format(\"xenia_memory_{}\", ticks);\n"
                                  "    release_report::Report(failure);\n    return false;\n"})
    code, out = run(["source", "--source", str(lost_line), "--expect", "diagnostics"])
    expect("a heap report that drops the original line is refused", code, out, 1,
           "0102 heap release")

    two_frees = source_tree(root / "src-two-frees", diagnostics=True, backports=True, **{
        "src/system/xthread.cpp": APC_FIXED.replace(
            "    }\n}\n\nvoid XThread::RundownAPCs",
            "    }\n    mem->SystemHeapFree(apc_ptr);\n}\n\nvoid XThread::RundownAPCs")})
    code, out = run(["source", "--source", str(two_frees), "--expect", "full"])
    expect("an APC back-port that still frees the title's APC is refused", code, out, 1,
           "found 2 free(s)")

    reversed_shm = source_tree(root / "src-reversed-shm", diagnostics=True, backports=True, **{
        "src/system/xmemory.cpp": "SetGuestSnapshotProvider(&x);\n"
                                  'x = CreateFileMappingName("xenia_memory_");\n'
                                  'RemoveStaleFileMappings("xenia_memory_");\n' +
                                  RELEASE.format(report="    release_report::Report(failure);\n")})
    code, out = run(["source", "--source", str(reversed_shm), "--expect", "full"])
    expect("stale names removed after the new name is made are refused", code, out, 1, "0106 shm")

    unbounded = source_tree(root / "src-unbounded", diagnostics=True, backports=False, **{
        "src/core/unclaimed_fault_posix.cpp": "memcpy(words, sp, kStackWords * 8);\n"})
    code, out = run(["source", "--source", str(unbounded), "--expect", "diagnostics"])
    expect("stack words copied without asking the mapping are refused (R-41)", code, out, 1,
           "0101 stack")

    loose = source_tree(root / "src-loose-names", diagnostics=True, backports=True, **{
        "src/core/stale_file_mappings.cpp": "if (starts_with(n, prefix)) shm_unlink(n);\n"})
    code, out = run(["source", "--source", str(loose), "--expect", "full"])
    expect("stale names matched by prefix only are refused (R-43)", code, out, 1,
           "0106 exact form")

    edram = source_tree(root / "src-edram", diagnostics=True, backports=True, edram=True)
    code, out = run(["source", "--source", str(edram), "--expect", "full",
                     "--experimental-edram"])
    expect("the experimental build is recognised", code, out, 0, "full variant")
    code, out = run(["source", "--source", str(edram), "--expect", "full"])
    expect("an A-candidate carrying the experimental patch is refused", code, out, 1,
           "0201 edram")
    code, out = run(["source", "--source", str(full), "--expect", "full", "--experimental-edram"])
    expect("an experimental build without its patch is refused", code, out, 1, "0201 edram")
    off = source_tree(root / "src-edram-off", diagnostics=True, backports=True, edram=True, **{
        "src/graphics/pipeline/render_target/cache.cpp":
            EDRAM.replace("render_targets, true", "render_targets, false")})
    code, out = run(["source", "--source", str(off), "--expect", "full", "--experimental-edram"])
    expect("an experimental setting that is off by default is refused", code, out, 1,
           "0201 edram")

    code, out = run(["source", "--source", str(root / "nowhere"), "--expect", "full"])
    expect("a tree that cannot be read cannot be checked", code, out, 2, "cannot read")

    # ------------------------------------------------------------------------ objects
    build = root / "build"
    objects = {
        "src/core/CMakeFiles/rexcore.dir/unclaimed_fault_state.cpp.o":
            (["memcpy", "memset", "__stack_chk_fail"],
             ["rex::arch::unclaimed_fault::BeginFirst()",
              "rex::arch::unclaimed_fault::FormatReport(Report const&, char*, unsigned long)"]),
        "src/core/CMakeFiles/rexcore.dir/unclaimed_fault_posix.cpp.o":
            (["open", "read", "write", "close", "syscall", "__errno_location",
              "rex::thread::current_thread_id()", "rex::arch::unclaimed_fault::BeginFirst()",
              "rex::arch::unclaimed_fault::FormatReport(Report const&, char*, unsigned long)"],
             ["rex::arch::unclaimed_fault::OnUnclaimedFault(int)"]),
        "src/system/CMakeFiles/rexruntime.dir/guest_fault_snapshot.cpp.o":
            (["rex::runtime::ThreadState::Get()"], ["rex::runtime::Snapshot(GuestSnapshot*)"]),
    }

    def fake_nm(table_name, table):
        table_file = root / f"{table_name}.json"
        table_file.write_text(json.dumps(table), encoding="utf-8")
        return make_script(root / f"nm-{table_name}", f"""
import json, sys
table = json.load(open({str(table_file)!r}))
name = sys.argv[-1].replace(chr(92), "/")
key = next(k for k in table if name.endswith(k))
undefined, defined = table[key]
if "-u" in sys.argv:
    print("\\n".join("                 U " + s for s in undefined))
else:
    print("\\n".join("0000000000000000 T " + s for s in defined))
""")

    for relative in objects:
        write(build / relative, "object\n")
    nm = fake_nm("clean", objects)
    code, out = run(["objects", "--build", str(build), "--nm", str(nm)])
    expect("a signal half calling only safe functions is accepted", code, out, 0,
           "only async-signal-safe")

    for label, symbol in (("the logger", "rex::log::sys()"), ("malloc", "malloc"),
                          ("a mutex", "pthread_mutex_lock"), ("dladdr", "dladdr"),
                          ("operator new", "operator new(unsigned long)"),
                          ("fprintf", "fprintf")):
        dirty = dict(objects)
        undefined, defined = dirty["src/core/CMakeFiles/rexcore.dir/unclaimed_fault_posix.cpp.o"]
        dirty["src/core/CMakeFiles/rexcore.dir/unclaimed_fault_posix.cpp.o"] = (
            undefined + [symbol], defined)
        nm = fake_nm("dirty-" + label.replace(" ", "-"), dirty)
        code, out = run(["objects", "--build", str(build), "--nm", str(nm)])
        expect(f"a signal half that calls {label} is refused", code, out, 1, symbol)

    (build / "src/system/CMakeFiles/rexruntime.dir/guest_fault_snapshot.cpp.o").unlink()
    code, out = run(["objects", "--build", str(build), "--nm", str(nm)])
    expect("a missing object cannot be checked", code, out, 2, "not found")

    # ------------------------------------------------------------------------ evaluate
    record = root / "candidate-sdk.json"
    record.write_text(json.dumps({
        "eleven": {"attribute": "sdk", "out_path": "/nix/store/aaaa-rexglue-sdk-0.10.1-eleven"},
        "candidates": {"sdk-a-diag": "-rexglue-sdk-0.10.1-candidate-a-diag",
                       "sdk-a": "-rexglue-sdk-0.10.1-candidate-a"},
    }), encoding="utf-8")
    refs = root / "reference-sdk.json"
    refs.write_text(json.dumps({"references": {
        "ten": {"attribute": "sdk-ten", "out_path": "/nix/store/bbbb-rexglue-sdk-0.10.1"},
        "nine": {"attribute": "sdk-nine", "out_path": "/nix/store/cccc-rexglue-sdk-0.10.1-nine"},
    }}), encoding="utf-8")

    def fake_nix(name, table):
        return make_script(root / f"nix-{name}", f"""
import sys
table = {table!r}
attribute = sys.argv[-1].split("#", 1)[1].rsplit(".outPath", 1)[0]
if attribute not in table:
    sys.stderr.write("error: no attribute " + attribute)
    sys.exit(1)
sys.stdout.write(table[attribute])
""")

    good_table = {"sdk": "/nix/store/aaaa-rexglue-sdk-0.10.1-eleven",
                  "sdk-a-diag": "/nix/store/dddd-rexglue-sdk-0.10.1-candidate-a-diag",
                  "sdk-a": "/nix/store/eeee-rexglue-sdk-0.10.1-candidate-a"}
    common = ["--candidate-json", str(record), "--reference-json", str(refs), "--flake", "/flake"]
    code, out = run(["evaluate", "--nix", str(fake_nix("good", good_table)), *common])
    expect("an unmoved eleven and two candidates of their own are accepted", code, out, 0,
           "has not moved")

    moved = dict(good_table, sdk="/nix/store/ffff-rexglue-sdk-0.10.1-eleven")
    code, out = run(["evaluate", "--nix", str(fake_nix("moved", moved)), *common])
    expect("an eleven-patch SDK that moved is refused", code, out, 1, "was built against")

    aliased = dict(good_table, **{"sdk-a": "/nix/store/aaaa-rexglue-sdk-0.10.1-eleven"})
    code, out = run(["evaluate", "--nix", str(fake_nix("aliased", aliased)), *common])
    expect("a candidate that is the eleven-patch SDK is refused", code, out, 1, "a recorded build")

    misnamed_table = dict(good_table, **{"sdk-a-diag": "/nix/store/gggg-rexglue-sdk-0.10.1-x"})
    code, out = run(["evaluate", "--nix", str(fake_nix("misnamed", misnamed_table)), *common])
    expect("a candidate under another name is refused", code, out, 1, "does not end in")

    missing = {k: v for k, v in good_table.items() if k != "sdk-a"}
    code, out = run(["evaluate", "--nix", str(fake_nix("missing", missing)), *common])
    expect("an attribute that does not evaluate cannot be checked", code, out, 2, "failed")

    env = dict(os.environ, PATH=str(root / "empty-path"))
    code, out = run(["evaluate", *common], env=env)
    expect("without nix the flake cannot be evaluated", code, out, 2, "nix is not on the path")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for failure in failures:
        print(f"  - {failure}")
    sys.exit(1)
print("OK: check_candidate_a.py accepts the right patches, sources, objects and paths, and "
      "refuses every case above")
