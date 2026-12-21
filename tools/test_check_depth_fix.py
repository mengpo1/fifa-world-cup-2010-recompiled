#!/usr/bin/env python3
"""Tests for tools/check_depth_fix.py, on synthetic patches, source trees, installed trees and a nix.

Nothing is compiled or evaluated: a "source tree" holds only the two files the checker reads,
written in the pin's form or in the patched form; an "installed tree" is a few small files; "nix"
is a small script answering from a table. What is tested is the decision, and above all the
refusals.

    python3 tools/test_check_depth_fix.py
"""

import hashlib
import json
import os
import stat
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_depth_fix.py"
failures = []


def run(args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


def write(path, text, binary=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if binary:
        path.write_bytes(text)
    else:
        path.write_text(text, encoding="utf-8")


def patch_touching(*files, note="Back-port of aee7113c.\n\n"):
    return note + "".join(f"diff --git a/{f} b/{f}\n--- a/{f}\n+++ b/{f}\n@@ -1 +1 @@\n-a\n+b\n"
                          for f in files)


# ---------------------------------------------------------------------------- source fixtures

CONVERSION = """  if (!edram_fragment_shader_interlock_ && output_fragment_depth_ != spv::NoResult) {
    Modification::DepthStencilMode depth_stencil_mode = mode();
    if (depth_stencil_mode == Modification::DepthStencilMode::kFloat24Truncating ||
        depth_stencil_mode == Modification::DepthStencilMode::kFloat24Rounding) {
      depth = SpirvShaderTranslator::Depth20e4To32(*builder_, depth_float24, 0, true, false,
                                                   ext_inst_glsl_std_450_);
      builder_->createStore(depth, output_fragment_depth_);
"""
HALVING = """    } else if (current_shader().writes_depth()) {
      // Float24 oDepth ... Back-ported from upstream aee7113c (#794).
      spv::Id depth = builder_->createLoad(output_fragment_depth_, spv::NoPrecision);
      spv::Id depth_is_float24 = builder_->createBinOp(spv::OpINotEqual, type_bool_,
          builder_->createBinOp(spv::OpBitwiseAnd, type_uint_, main_system_constant_flags_,
                                builder_->makeUintConstant(kSysFlag_DepthFloat24)),
          const_uint_0_);
      builder_->createStore(builder_->createTriOp(spv::OpSelect, type_float_, depth_is_float24,
                                                  builder_->createNoContractionBinOp(
                                                      spv::OpFMul, type_float_, depth,
                                                      builder_->makeFloatConstant(0.5f)),
                                                  depth),
                            output_fragment_depth_);
"""
CLOSE = """    }
  }

  if (edram_fragment_shader_interlock_) {
  }
"""
DXBC = """      a_.OpAnd(dxbc::Dest::R(system_temp_depth_stencil_, 0b0010), LoadFlagsSystemConstant(),
               dxbc::Src::LU(kSysFlag_DepthFloat24));
      a_.OpMul(dxbc::Dest::R(system_temp_depth_stencil_, 0b0001),
               dxbc::Src::R(system_temp_depth_stencil_, dxbc::Src::kXXXX), dxbc::Src::LF(0.5f));
"""


def source_tree(root, translator, dxbc=DXBC, test=True):
    write(root / "src/graphics/pipeline/shader/spirv_translator_rb.cpp", translator)
    write(root / "src/graphics/pipeline/shader/dxbc_translator_om.cpp", dxbc)
    if test:
        write(root / "tests/unit/graphics/spirv_float24_odepth_test.cpp", "// test\n")
    return root


# The fixture's conversion branch, from its `if` to its store, as the checker hashes it.
CONVERSION_SHA = hashlib.sha256(
    CONVERSION[CONVERSION.index("    if (depth_stencil_mode"):].encode()).hexdigest()


def source_case(name, root, want, want_code, needle=None):
    code, out = run(["source", "--source", str(root), "--expect", want,
                     "--conversion-sha256", CONVERSION_SHA])
    expect(name, code, out, want_code, needle)


# ---------------------------------------------------------------------------- nix stand-in

def fake_nix(folder, table, index=[0]):
    index[0] += 1
    script = folder / f"fake-nix-{index[0]}"
    script.write_text("#!/usr/bin/env python3\nimport sys\n"
                      f"table = {table!r}\n"
                      "attr = sys.argv[-1].split('#', 1)[1].rsplit('.outPath', 1)[0]\n"
                      "if attr not in table:\n    sys.exit(1)\n"
                      "print(table[attr], end='')\n", encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script


with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()

    # ---- patch: exactly the three files, and the upstream commit named.
    files = ["src/graphics/pipeline/shader/spirv_translator_rb.cpp", "tests/unit/CMakeLists.txt",
             "tests/unit/graphics/spirv_float24_odepth_test.cpp"]
    write(root / "p/good.patch", patch_touching(*files))
    code, out = run(["patch", "--file", str(root / "p/good.patch")])
    expect("the narrow back-port is accepted", code, out, 0, "and nothing else")
    write(root / "p/d3d12.patch",
          patch_touching(*files, "src/graphics/pipeline/shader/dxbc_translator_om.cpp"))
    code, out = run(["patch", "--file", str(root / "p/d3d12.patch")])
    expect("a patch that also touches Direct3D 12", code, out, 1, "not one of the back-port's")
    write(root / "p/header.patch", patch_touching(*files, "include/rex/graphics/xenos.h"))
    code, out = run(["patch", "--file", str(root / "p/header.patch")])
    expect("a patch that also touches an installed header", code, out, 1, "REFUSED")
    write(root / "p/codegen.patch", patch_touching(*files, "src/codegen/emit.cpp"))
    code, out = run(["patch", "--file", str(root / "p/codegen.patch")])
    expect("a patch that also touches the code generator", code, out, 1, "REFUSED")
    write(root / "p/notest.patch", patch_touching(files[0]))
    code, out = run(["patch", "--file", str(root / "p/notest.patch")])
    expect("a patch without its test", code, out, 1, "is not touched")
    write(root / "p/anon.patch", patch_touching(*files, note=""))
    code, out = run(["patch", "--file", str(root / "p/anon.patch")])
    expect("a patch that does not name aee7113c", code, out, 1, "upstream commit")
    # A `diff --git` line naming one file and `+++` another: both count.
    sneaky = patch_touching(*files) + ("diff --git a/tests/unit/x.cpp b/tests/unit/x.cpp\n"
                                       "--- a/src/graphics/vulkan/render_target_cache.cpp\n"
                                       "+++ b/src/graphics/vulkan/render_target_cache.cpp\n")
    write(root / "p/sneaky.patch", sneaky)
    code, out = run(["patch", "--file", str(root / "p/sneaky.patch")])
    expect("a patch whose ---/+++ lines name another file", code, out, 1, "render_target_cache")
    code, out = run(["patch", "--file", str(root / "p/missing.patch")])
    expect("an unreadable patch", code, out, 2, "cannot read")

    # ---- source.
    present = source_tree(root / "s/present", CONVERSION + HALVING + CLOSE)
    absent = source_tree(root / "s/absent", CONVERSION + CLOSE, test=False)
    source_case("the patched tree, expected present", present, "present", 0, "is present")
    source_case("the A-candidate's tree, expected absent", absent, "absent", 0, "is absent")
    source_case("the patched tree, expected absent", present, "absent", 1, "REFUSED")
    source_case("the A-candidate's tree, expected present", absent, "present", 1, "REFUSED")
    # The halving inside the conversion branch would be a double conversion.
    inside = CONVERSION + HALVING.replace("    } else if (current_shader().writes_depth()) {",
                                          "      if (current_shader().writes_depth()) {") + CLOSE
    source_case("the halving inside the conversion branch",
                source_tree(root / "s/inside", inside), "present", 1, "halving branch")
    source_case("the halving branch twice",
                source_tree(root / "s/twice", CONVERSION + HALVING + HALVING + CLOSE), "present", 1,
                "found 2")
    source_case("a halving on another flag",
                source_tree(root / "s/flag", CONVERSION + HALVING.replace(
                    "kSysFlag_DepthFloat24", "kSysFlag_WNotReciprocal") + CLOSE), "present", 1,
                "BAD   halving")
    source_case("a halving that is not by 0.5",
                source_tree(root / "s/factor", CONVERSION + HALVING.replace("0.5f", "2.0f") + CLOSE),
                "present", 1, "BAD   halving")
    code, out = run(["source", "--source", str(present), "--expect", "present"])
    expect("the fixture's branch is not the pin's (the real hash is the default)", code, out, 1,
           "BAD   conversion")
    source_case("something between the conversion branch and the halving",
                source_tree(root / "s/between", CONVERSION + "    }\n    if (x) {\n" + HALVING[6:] +
                            CLOSE), "present", 1, "BAD   halving branch")
    source_case("the conversion branch changed",
                source_tree(root / "s/conv", CONVERSION.replace("0, true, false,", "0, false, false,")
                            + HALVING + CLOSE), "present", 1, "BAD   conversion")
    source_case("the Direct3D 12 halving removed",
                source_tree(root / "s/dxbc", CONVERSION + HALVING + CLOSE, dxbc="// gone\n"),
                "present", 1, "BAD   d3d12")
    source_case("the halving without its test",
                source_tree(root / "s/notest", CONVERSION + HALVING + CLOSE, test=False),
                "present", 1, "BAD   test")
    source_case("the halving without its attribution",
                source_tree(root / "s/anon", CONVERSION + HALVING.replace(
                    " Back-ported from upstream aee7113c (#794).", "") + CLOSE), "present", 1,
                "BAD   attribution")
    source_case("no depth block at all", source_tree(root / "s/none", "// nothing\n"), "absent", 1,
                "BAD   depth block")
    source_case("an unreadable tree", root / "s/nowhere", "present", 2, "cannot read")

    # ---- installed: two trees, each naming its own store path.
    def installed(name, own, module=b"gpu", verdicts="ok\n", extra=None, header="int x;\n"):
        tree = root / "i" / name
        write(tree / "bin/rexglue", b"codegen " + own.encode() + b"/lib", binary=True)
        write(tree / "lib/librexruntime.so", b"runtime rpath=" + own.encode() + b"/lib",
              binary=True)
        write(tree / "lib/librexgpu-xenos.so", module, binary=True)
        write(tree / "include/rex/graphics/xenos.h", header)
        write(tree / "lib/cmake/rexglue/rexglueConfig.cmake", f"set(PREFIX \"{own}\")\n")
        write(tree / "share/rexglue-sdk/patch-set.txt", "0101\n" if "depth" not in name else
              "0101\n0107\n")
        write(tree / "share/rexglue-sdk/test-verdicts.txt", verdicts)
        os.symlink("librexruntime.so", tree / "lib/librexruntime.so.0")
        if extra:
            write(tree / extra, "extra\n")
        return tree

    base_own = "/nix/store/" + "a" * 32 + "-rexglue-sdk-0.10.1-candidate-a"
    variant_own = "/nix/store/" + "b" * 32 + "-rexglue-sdk-0.10.1-candidate-a-depth"
    base = installed("base", base_own)

    def installed_case(name, variant, want_code, needle=None):
        code, out = run(["installed", "--base", str(base), "--variant", str(variant)])
        expect(name, code, out, want_code, needle)

    # The fake store paths are not real store paths of the trees, so the placeholder is applied
    # through a link named like one. Real trees are compared by their real path.
    store = root / "nix/store"
    store.mkdir(parents=True)

    def as_store(tree, own):
        link = store / Path(own).name
        os.symlink(tree, link)
        return link

    base = as_store(base, base_own)
    good = as_store(installed("depth-good", variant_own, module=b"gpu+0107", verdicts="ok+5\n"),
                    variant_own)
    code, out = run(["installed", "--base", str(base), "--variant", str(good)])
    # The links resolve to the temporary folder, not to /nix/store: without the normalisation the
    # files naming their own path differ, and that is refused, which is the safe answer.
    expect("trees outside /nix/store keep their own paths, and differ", code, out, 1, "differs")

    same_own_base = installed("same-base", base_own)
    same_own_variant = installed("same-depth", base_own, module=b"gpu+0107", verdicts="ok+5\n")
    code, out = run(["installed", "--base", str(same_own_base), "--variant",
                     str(same_own_variant)])
    expect("only the module and the records differ", code, out, 0, "byte for byte")
    changed_header = installed("depth-header", base_own, module=b"gpu+0107",
                               header="int y;\n")
    code, out = run(["installed", "--base", str(same_own_base), "--variant", str(changed_header)])
    expect("a changed installed header", code, out, 1, "include/rex/graphics/xenos.h: differs")
    with_extra = installed("depth-extra", base_own, module=b"gpu+0107", extra="share/new.txt")
    code, out = run(["installed", "--base", str(same_own_base), "--variant", str(with_extra)])
    expect("a file only in the variant", code, out, 1, "only in the variant")
    changed_codegen = installed("depth-codegen", base_own, module=b"gpu+0107")
    write(changed_codegen / "bin/rexglue", b"codegen changed", binary=True)
    code, out = run(["installed", "--base", str(same_own_base), "--variant",
                     str(changed_codegen)])
    expect("a changed code generator", code, out, 1, "bin/rexglue: differs")
    code, out = run(["installed", "--base", str(same_own_base), "--variant", str(root / "nowhere")])
    expect("a variant that is not a folder", code, out, 2, "not a folder")

    # ---- installed, ELF files: patchelf's RUNPATH bookkeeping apart, code and data identical.
    def elf(own, text=b"\x90" * 16, text_address=0x1000, needed=b"libc.so.6", blank=0, entry=0x1000,
            stack_flags=6):
        """A minimal ELF64 LE: .text, .dynstr (a blanked old RUNPATH, then the needed library and
        the RUNPATH naming `own`), .dynamic, .shstrtab."""
        old = b"X" * blank
        runpath = own.encode() + b"/lib:/nix/store/" + b"c" * 32 + b"-gcc/lib"
        dynstr = b"\0" + old + b"\0" + needed + b"\0" + runpath + b"\0"
        needed_at = 2 + len(old)
        runpath_at = needed_at + len(needed) + 1
        dynamic = struct.pack("<qQqQqQqQ", 1, needed_at, 29, runpath_at, 5, 0x400 + blank, 0, 0)
        names = b"\0.text\0.dynstr\0.dynamic\0.shstrtab\0"
        body = text + dynstr + dynamic + names
        offsets = [64, 64 + len(text), 64 + len(text) + len(dynstr),
                   64 + len(text) + len(dynstr) + len(dynamic)]
        shoff = 64 + len(body)
        header = bytearray(64)
        header[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HHIQ", header, 0x10, 3, 62, 1, entry)
        struct.pack_into("<Q", header, 0x28, shoff)
        struct.pack_into("<HHH", header, 0x3A, 64, 5, 4)
        # Two program headers after the section headers: an executable LOAD and PT_GNU_STACK.
        phoff = shoff + 5 * 64
        struct.pack_into("<Q", header, 0x20, phoff)
        struct.pack_into("<HH", header, 0x36, 56, 2)
        programs = (struct.pack("<IIQQQQQQ", 1, 5, 0, 0x1000, 0x1000, 0x100, 0x100, 0x1000) +
                    struct.pack("<IIQQQQQQ", 0x6474E551, stack_flags, 0, 0, 0, 0, 0, 16))
        sections = [struct.pack("<IIQQQQIIQQ", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)]
        for name_at, kind, flags, address, offset, size in (
                (1, 1, 0x6, text_address, offsets[0], len(text)),
                (7, 3, 0x2, 0x400 + blank, offsets[1], len(dynstr)),
                (15, 6, 0x3, 0x2000, offsets[2], len(dynamic)),
                (24, 3, 0x0, 0, offsets[3], len(names))):
            sections.append(struct.pack("<IIQQQQIIQQ", name_at, kind, flags, address, offset, size,
                                        0, 0, 1, 0))
        return bytes(header) + body + b"".join(sections) + programs

    def elf_trees(name, base_elf, variant_elf):
        base_tree = installed(f"{name}-base", base_own)
        variant_tree = installed(f"{name}-depth", base_own, module=b"gpu+0107")
        write(base_tree / "lib/librexruntime.so", base_elf, binary=True)
        write(variant_tree / "lib/librexruntime.so", variant_elf, binary=True)
        code, out = run(["installed", "--base", str(base_tree), "--variant", str(variant_tree)])
        return code, out

    other_own = "/nix/store/" + "d" * 32 + "-rexglue-sdk-0.10.1-candidate-a-depth"
    # The trees are not in /nix/store, so their own paths are not normalised by the checker: give
    # both ELF files the same RUNPATH, and let the blanked old string differ in length, as
    # patchelf leaves it when the two builds' own paths differ in length.
    code, out = elf_trees("elf-ok", elf(base_own, blank=60), elf(base_own, blank=66))
    expect("ELF files differing only by the blanked old RUNPATH", code, out, 0,
           "same code and data: lib/librexruntime.so")
    code, out = elf_trees("elf-text", elf(base_own), elf(base_own, text=b"\xcc" * 16))
    expect("ELF files whose code differs", code, out, 1, "section .text differs")
    code, out = elf_trees("elf-moved", elf(base_own), elf(base_own, text_address=0x1100))
    expect("ELF files whose code moved", code, out, 1, "section .text moved")
    code, out = elf_trees("elf-needed", elf(base_own), elf(base_own, needed=b"libm.so.6"))
    expect("ELF files needing another library", code, out, 1, ".dynstr holds other strings")
    code, out = elf_trees("elf-entry", elf(base_own), elf(base_own, entry=0x1010))
    expect("ELF files with another entry point", code, out, 1, "the ELF header differs")
    code, out = elf_trees("elf-stack", elf(base_own), elf(base_own, stack_flags=7))
    expect("ELF files whose stack became executable", code, out, 1, "program headers differ")
    # A link whose target differs is a difference, never "the same code".
    link_base = installed("link-base", base_own)
    link_variant = installed("link-depth", base_own, module=b"gpu+0107")
    os.remove(link_variant / "lib/librexruntime.so.0")
    os.symlink("libEVIL.so.9", link_variant / "lib/librexruntime.so.0")
    code, out = run(["installed", "--base", str(link_base), "--variant", str(link_variant)])
    expect("a link to another file", code, out, 1, "libEVIL.so.9")
    code, out = elf_trees("elf-runpath", elf(base_own), elf(other_own))
    expect("ELF files whose RUNPATH names another build, unnormalised", code, out, 1, "differs")

    # ---- evaluate, against a stand-in for nix.
    a_path = "/nix/store/" + "8" * 32 + "-rexglue-sdk-0.10.1-candidate-a"
    record = root / "candidate-sdk.json"
    record.write_text(json.dumps({
        "candidates": {"rexglue-sdk-candidate-a": "-rexglue-sdk-0.10.1-candidate-a",
                       "rexglue-sdk-candidate-a-depth": "-rexglue-sdk-0.10.1-candidate-a-depth"},
        "candidate_a": {"attribute": "rexglue-sdk-candidate-a", "out_path": a_path},
    }), encoding="utf-8")
    depth_path = "/nix/store/" + "2" * 32 + "-rexglue-sdk-0.10.1-candidate-a-depth"

    def evaluate_case(name, table, want_code, needle=None, json_path=record):
        nix = fake_nix(root, table)
        code, out = run(["evaluate", "--nix", str(nix), "--flake", str(root),
                         "--candidate-json", str(json_path)])
        expect(name, code, out, want_code, needle)

    evaluate_case("A where recorded, A+0107 its own",
                  {"rexglue-sdk-candidate-a": a_path, "rexglue-sdk-candidate-a-depth": depth_path},
                  0, "has not moved")
    evaluate_case("A moved",
                  {"rexglue-sdk-candidate-a": a_path.replace("8" * 32, "9" * 32),
                   "rexglue-sdk-candidate-a-depth": depth_path}, 1, "the recorded A-candidate")
    evaluate_case("A+0107 evaluating to A",
                  {"rexglue-sdk-candidate-a": a_path, "rexglue-sdk-candidate-a-depth": a_path}, 1,
                  "the A-candidate's own path")
    evaluate_case("A+0107 under another name",
                  {"rexglue-sdk-candidate-a": a_path,
                   "rexglue-sdk-candidate-a-depth": depth_path.replace("-depth", "-other")}, 1,
                  "does not end in")
    evaluate_case("A+0107 that does not evaluate", {"rexglue-sdk-candidate-a": a_path}, 2,
                  "failed")
    evaluate_case("an unreadable record", {}, 2, "could not be read",
                  json_path=root / "missing.json")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for failure in failures:
        print(f"  - {failure}")
    sys.exit(1)
print("OK: the narrow patch, the source with and without 0107, the installed trees and the "
      "evaluation are each accepted when right and refused when not")
