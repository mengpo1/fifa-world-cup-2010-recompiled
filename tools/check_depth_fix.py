#!/usr/bin/env python3
"""Checks LOT-05C-D's patch 0107 -- the halving of shader-written (oDepth) float24 depth on the
Vulkan path, back-ported from upstream ReXGlue aee7113c (#794) -- and the A+0107 build.

The patch lives in patches/rexglue-sdk-candidate-a-depth/ and is applied by
nix/rexglue-sdk-candidate-a-depth.nix on top of the A-candidate, never inside it: the A-candidate's
own derivation, patch list and store path do not change. Three checks, one per subcommand:

    check_depth_fix.py patch [--file PATCH]

  The patch touches exactly the three files of the back-port -- the SPIR-V translator's render
  backend (src/graphics/pipeline/shader/spirv_translator_rb.cpp), the unit-test CMake file and the
  new test -- and nothing else: no Direct3D 12 file, no installed header, no code generator, no
  other upstream change of aee7113c. Stricter than check_candidate_a.py patches, which only bounds
  the folders.

    check_depth_fix.py source --source DIR --expect present|absent

  Reads a patched SDK tree. With `present`: in the non-interlock depth block of
  CompleteFragmentShaderInMain, the float24 conversion branch (the path the setting
  depth_float24_convert_in_pixel_shader selects) is as at the pin, and is followed by exactly one
  `else if (current_shader().writes_depth())` branch that stores to gl_FragDepth an OpSelect on
  kSysFlag_DepthFloat24 between the depth times 0.5 and the depth. Being an `else`, it cannot run
  when the conversion ran: no double conversion, by construction. The Direct3D 12 halving is still
  there, untouched. With `absent`: none of this is there (the A-candidate as it was).

    check_depth_fix.py installed --base DIR --variant DIR

  Compares two installed SDK trees, the A-candidate and A+0107, file by file. Each tree's own store
  path is replaced by a placeholder first (the two builds have different output paths, which their
  files name). Every file must be byte-identical except the Xenos GPU module (the fix itself) and
  the two records the build writes about itself (patch-set.txt, test-verdicts.txt) -- or, for an
  ELF file, identical in everything but the loader's string table and dynamic section, where the
  only difference may be the build's own store path: nixpkgs' fixup (patchelf) rewrites RUNPATH,
  and the old, longer or shorter, path is left behind blanked with 'X's, which moves the string
  offsets and the linker's own tables. Then every section's content must still be identical, and
  every section of code or writable data must be at the same address. So the code generator, the
  runtime, every header, template and CMake file are shown unchanged by the patch.

    check_depth_fix.py evaluate [--flake DIR] [--nix NIX]

  The A-candidate still evaluates to the store path nix/candidate-sdk.json records for it
  (candidate_a), and the A+0107 attribute to a path of its own: adding 0107 moved nothing of A.
  Needs nix; without it exits 2.

Exit 0 when everything holds, 1 when something does not, 2 when the question cannot be answered.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CANDIDATE_JSON = REPO / "nix" / "candidate-sdk.json"
PATCH_FILE = (REPO / "patches" / "rexglue-sdk-candidate-a-depth" /
              "0107-halve-shader-written-float24-depth-on-vulkan.patch")

TRANSLATOR = "src/graphics/pipeline/shader/spirv_translator_rb.cpp"
DXBC_OM = "src/graphics/pipeline/shader/dxbc_translator_om.cpp"
TEST_FILE = "tests/unit/graphics/spirv_float24_odepth_test.cpp"
PATCH_FILES = {TRANSLATOR, "tests/unit/CMakeLists.txt", TEST_FILE}

DEPTH_ATTRIBUTE = "rexglue-sdk-candidate-a-depth"

DEPTH_BLOCK = "if (!edram_fragment_shader_interlock_ && output_fragment_depth_ != spv::NoResult) {"
CONVERSION_STORE = "      builder_->createStore(depth, output_fragment_depth_);\n"
# The conversion branch at the pin (and in the A-candidate), from its `if` to its last store, hashed:
# 0107 must leave it exactly as it is.
CONVERSION_SHA256 = "1c3c9ff5fe784415ef17667c1186531729422a79a73513c967de82eb1d47b388"
HALVING_BRANCH = "} else if (current_shader().writes_depth()) {"
NEXT_BLOCK = "if (edram_fragment_shader_interlock_) {"

# What may differ between the installed A and A+0107. The module is the fix; the two records name
# the patch set and the tests that ran, which are what changed.
ALLOWED_DIFFERENCES = {
    "lib/librexgpu-xenos.so",
    "share/rexglue-sdk/patch-set.txt",
    "share/rexglue-sdk/test-verdicts.txt",
}
STORE_PATH = re.compile(rb"/nix/store/[0-9a-z]{32}-[^/\s\"';:]+")


class CannotTell(Exception):
    pass


# ---------------------------------------------------------------------------------------------
# patch

DIFF_LINE = re.compile(r"^diff --git a/(\S+) b/(\S+)$")
FILE_LINE = re.compile(r"^(?:---|\+\+\+) (?:[ab]/)?(\S+)")


def touched_files(patch_text):
    files = set()
    for line in patch_text.splitlines():
        m = DIFF_LINE.match(line)
        if m:
            files.update((m.group(1), m.group(2)))
            continue
        m = FILE_LINE.match(line)
        if m and m.group(1) != "/dev/null":
            files.add(m.group(1))
    return files


def check_patch(args):
    path = Path(args.file)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CannotTell(f"cannot read {path}: {exc}") from exc
    files = touched_files(text)
    extra = sorted(files - PATCH_FILES)
    missing = sorted(PATCH_FILES - files)
    for name in sorted(files & PATCH_FILES):
        print(f"ok    {name}")
    for name in extra:
        print(f"BAD   {name}: not one of the back-port's three files")
    for name in missing:
        print(f"BAD   {name}: the back-port's file is not touched")
    if "aee7113c" not in text:
        print("BAD   the patch does not name its upstream commit, aee7113c")
        extra.append("attribution")
    if extra or missing:
        print(f"REFUSED: {path.name} is not the narrow back-port of aee7113c's oDepth halving")
        return 1
    print(f"OK: {path.name} touches the SPIR-V render backend, the unit-test CMake file and its "
          "test, and nothing else")
    return 0


# ---------------------------------------------------------------------------------------------
# source

def read(root, relative):
    path = Path(root) / relative
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise CannotTell(f"cannot read {path}: {exc}") from exc


def depth_block(text):
    """The non-interlock depth block of CompleteFragmentShaderInMain, or None."""
    start = text.find(DEPTH_BLOCK)
    if start < 0 or text.find(DEPTH_BLOCK, start + 1) >= 0:
        return None
    end = text.find(NEXT_BLOCK, start)
    return text[start:end] if end > start else None


def check_source(args):
    root = Path(args.source)
    present = args.expect == "present"
    results = []

    def need(label, condition, detail):
        results.append((label, bool(condition), detail))

    text = read(root, TRANSLATOR)
    block = depth_block(text)
    need("depth block", block is not None,
         "the non-interlock depth block of CompleteFragmentShaderInMain is found, once")
    block = block or ""

    conversion = block.find("    if (depth_stencil_mode == Modification::DepthStencilMode::kFloat24Truncating")
    conversion_end = block.find(CONVERSION_STORE)
    if 0 <= conversion < conversion_end:
        conversion_end += len(CONVERSION_STORE)
        branch_text = block[conversion:conversion_end]
        digest = hashlib.sha256(branch_text.encode()).hexdigest()
    else:
        conversion_end, digest = -1, None
    need("conversion", digest == args.conversion_sha256,
         "the float24 conversion branch (depth_float24_convert_in_pixel_shader) is, byte for byte, "
         f"the pin's (sha256 {(digest or 'not found')[:12]}…)")

    branches = block.count(HALVING_BRANCH)
    if present:
        at = block.find(HALVING_BRANCH)
        branch = block[at:] if at >= 0 else ""
        between = block[conversion_end:at] if 0 <= conversion_end <= at else "x"
        need("halving branch", branches == 1 and between.strip() == "",
             "one `else if (writes_depth)` branch, and it is the `else` of the conversion branch "
             f"itself (found {branches})")
        flag = branch.find("makeUintConstant(kSysFlag_DepthFloat24)")
        half = branch.find("makeFloatConstant(0.5f)")
        select = branch.find("spv::OpSelect")
        store = branch.find("output_fragment_depth_);", max(half, select))
        need("halving", min(flag, half, select) >= 0 and store > 0,
             "it stores to gl_FragDepth an OpSelect on kSysFlag_DepthFloat24 between depth * 0.5 "
             "and depth")
        need("attribution", "aee7113c" in branch, "the branch names its upstream commit")
        need("test", (root / TEST_FILE).exists(), f"{TEST_FILE} is there")
    else:
        need("halving branch", branches == 0, "no oDepth halving on the Vulkan path, as at the pin")
        need("test", not (root / TEST_FILE).exists(), f"{TEST_FILE} is not there")

    # The Direct3D 12 path has halved oDepth since before the pin; the back-port does not touch it.
    dxbc = read(root, DXBC_OM)
    need("d3d12", "LoadFlagsSystemConstant(),\n               dxbc::Src::LU(kSysFlag_DepthFloat24));"
         in dxbc and "dxbc::Src::LF(0.5f));" in dxbc,
         "the Direct3D 12 oDepth halving is there, as at the pin")

    for label, ok, detail in results:
        print(f"{'ok   ' if ok else 'BAD  '} {label}: {detail}")
    bad = [r for r in results if not r[1]]
    if bad:
        print(f"REFUSED: {len(bad)} check(s) failed: the 0107 back-port is not {args.expect} as "
              "expected")
        return 1
    print(f"OK: the 0107 back-port is {args.expect}")
    return 0


# ---------------------------------------------------------------------------------------------
# installed

def own_store_path(root):
    real = Path(os.path.realpath(root))
    m = STORE_PATH.fullmatch(str(real).encode())
    return m.group(0) if m else None


def tree(root):
    root = Path(root)
    if not root.is_dir():
        raise CannotTell(f"not a folder: {root}")
    entries = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            path = Path(dirpath) / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                entries[rel] = ("link", os.readlink(path))
            elif path.is_file():
                entries[rel] = ("file", path)
    return entries


def normalised(path, own):
    data = path.read_bytes()
    return data.replace(own, b"@OUT@") if own else data


# ELF64 little-endian, the only kind the SDK installs on x86_64 Linux.
DT_STRING_TAGS = {1, 14, 15, 29}  # DT_NEEDED, DT_SONAME, DT_RPATH, DT_RUNPATH
# Tags that locate the loader's own tables, which patchelf may move; their contents are compared
# as sections.
DT_TABLE_TAGS = {4, 5, 6, 7, 10, 17, 23, 0x6FFFFEF5, 0x6FFFFFF0, 0x6FFFFFFC, 0x6FFFFFFE}
SHF_WRITE, SHF_EXECINSTR = 0x1, 0x4
PF_X = 0x1
# The loader's own tables, which patchelf rewrites or moves when it rewrites RUNPATH. Every other
# allocated section must stay at its address.
LOADER_TABLES = {".interp", ".hash", ".gnu.hash", ".dynsym", ".dynstr", ".gnu.version",
                 ".gnu.version_r", ".gnu.version_d", ".rela.dyn", ".rela.plt", ".dynamic"}


def elf_header(data):
    """(e_type, e_machine, e_version, e_entry, e_flags) and the program headers, or None."""
    try:
        e_type, e_machine, e_version, e_entry = struct.unpack_from("<HHIQ", data, 0x10)
        e_phoff = struct.unpack_from("<Q", data, 0x20)[0]
        e_flags = struct.unpack_from("<I", data, 0x30)[0]
        e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x36)
        programs = [struct.unpack_from("<IIQQQQQQ", data, e_phoff + i * e_phentsize)
                    for i in range(e_phnum)]
    except struct.error:
        return None
    return (e_type, e_machine, e_version, e_entry, e_flags), programs


def programs_equivalent(a, b):
    """Program headers equal, except the file and memory sizes of non-executable segments, which
    grow or shrink with the loader's string table."""
    if len(a) != len(b):
        return False
    for (type_a, flags_a, off_a, vaddr_a, paddr_a, filesz_a, memsz_a, align_a), \
            (type_b, flags_b, off_b, vaddr_b, paddr_b, filesz_b, memsz_b, align_b) in zip(a, b):
        if (type_a, flags_a, off_a, vaddr_a, paddr_a, align_a) != \
                (type_b, flags_b, off_b, vaddr_b, paddr_b, align_b):
            return False
        if flags_a & PF_X and (filesz_a, memsz_a) != (filesz_b, memsz_b):
            return False
    return True


def elf_sections(data):
    """{name: (flags, address, content, size)} of an ELF64 LE file, or None if it is not one."""
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        return None
    try:
        shoff = struct.unpack_from("<Q", data, 0x28)[0]
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
        headers = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
                   for i in range(shnum)]
        names_at = headers[shstrndx][4]
        sections = {}
        for name_off, kind, flags, address, offset, size, *_ in headers:
            end = data.index(b"\0", names_at + name_off)
            name = data[names_at + name_off:end].decode("ascii", "replace")
            content = b"" if kind == 8 else data[offset:offset + size]  # SHT_NOBITS
            sections[name] = (flags, address, content, size)
        return sections
    except (struct.error, ValueError, IndexError):
        return None


def dynamic_entries(sections, own):
    """The dynamic section as (tag, value), string values read from .dynstr and normalised."""
    dynstr = sections.get(".dynstr", (0, 0, b"", 0))[2]
    content = sections.get(".dynamic", (0, 0, b"", 0))[2]
    entries = []
    for at in range(0, len(content) - 15, 16):
        tag, value = struct.unpack_from("<qQ", content, at)
        if tag in DT_STRING_TAGS:
            end = dynstr.find(b"\0", value)
            text = dynstr[value:end if end >= 0 else len(dynstr)]
            entries.append((tag, text.replace(own, b"@OUT@") if own else text))
        elif tag in DT_TABLE_TAGS:
            entries.append((tag, None))
        else:
            entries.append((tag, value))
        if tag == 0:
            break
    return entries


def dynstr_strings(sections, own):
    strings = sections.get(".dynstr", (0, 0, b"", 0))[2].split(b"\0")
    if own:
        strings = [text.replace(own, b"@OUT@") for text in strings]
    # patchelf blanks the RUNPATH it replaces with 'X's of the old length.
    return sorted(text for text in strings if text and text.strip(b"X"))


def elf_equivalent(data_b, own_b, data_v, own_v):
    """None when the two are ELF files with the same code and data, else why not."""
    a = elf_sections(data_b)
    b = elf_sections(data_v)
    if a is None or b is None:
        return "not two ELF files"
    if sorted(a) != sorted(b):
        return "different sections"
    header_a, header_b = elf_header(data_b), elf_header(data_v)
    if header_a is None or header_b is None or header_a[0] != header_b[0]:
        return "the ELF header differs"
    if not programs_equivalent(header_a[1], header_b[1]):
        return "the program headers differ beyond the loader's tables"
    for name in a:
        flags, address_a, content_a, size_a = a[name]
        flags_b, address_b, content_b, size_b = b[name]
        if flags != flags_b:
            return f"section {name} has other flags"
        if name not in LOADER_TABLES and (address_a != address_b or size_a != size_b):
            return f"section {name} moved"
        if name == ".dynstr":
            if dynstr_strings(a, own_b) != dynstr_strings(b, own_v):
                return ".dynstr holds other strings"
            continue
        if name == ".dynamic":
            if dynamic_entries(a, own_b) != dynamic_entries(b, own_v):
                return ".dynamic differs"
            continue
        if own_b:
            content_a = content_a.replace(own_b, b"@OUT@")
        if own_v:
            content_b = content_b.replace(own_v, b"@OUT@")
        if content_a != content_b:
            return f"section {name} differs"
    return None


def check_installed(args):
    base_root = Path(os.path.realpath(args.base))
    variant_root = Path(os.path.realpath(args.variant))
    base_own = own_store_path(base_root)
    variant_own = own_store_path(variant_root)
    base = tree(base_root)
    variant = tree(variant_root)

    problems = []
    for rel in sorted(set(base) - set(variant)):
        problems.append(f"{rel}: only in the base")
    for rel in sorted(set(variant) - set(base)):
        problems.append(f"{rel}: only in the variant")
    same = elf_same = differ_allowed = 0
    for rel in sorted(set(base) & set(variant)):
        kind_b, value_b = base[rel]
        kind_v, value_v = variant[rel]
        if kind_b != kind_v:
            problems.append(f"{rel}: a {kind_b} in the base, a {kind_v} in the variant")
            continue
        if kind_b == "link":
            b = value_b.encode().replace(base_own or b"\0", b"@OUT@")
            v = value_v.encode().replace(variant_own or b"\0", b"@OUT@")
            if b != v:
                problems.append(f"{rel}: a link to {value_b} in the base, to {value_v} in the "
                                "variant")
                continue
            equal = True
        else:
            equal = normalised(value_b, base_own) == normalised(value_v, variant_own)
        why = None
        if not equal and kind_b == "file" and rel not in ALLOWED_DIFFERENCES:
            why = elf_equivalent(value_b.read_bytes(), base_own, value_v.read_bytes(), variant_own)
        if equal:
            same += 1
        elif why is None and rel not in ALLOWED_DIFFERENCES:
            elf_same += 1
            print(f"same code and data: {rel} (only the loader's RUNPATH bookkeeping differs)")
        elif rel in ALLOWED_DIFFERENCES:
            differ_allowed += 1
            print(f"differs, as expected: {rel}")
        else:
            problems.append(f"{rel}: differs ({why})" if why != "not two ELF files" else
                            f"{rel}: differs")
    for rel in sorted(ALLOWED_DIFFERENCES - set(base)):
        problems.append(f"{rel}: expected in both trees, absent")
    print(f"{same} entries identical, {elf_same} ELF file(s) with identical code and data, "
          f"{differ_allowed} different where allowed")
    if problems:
        print(f"REFUSED: {len(problems)} difference(s) outside the GPU module and the build's own "
              "records")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print("OK: A and A+0107 install the same files except the Xenos GPU module and the build's "
          "own records -- byte for byte, or for ELF files the same code and data with only the "
          "loader's RUNPATH bookkeeping apart: the code generator, the runtime, the headers and "
          "the templates are unchanged")
    return 0


# ---------------------------------------------------------------------------------------------
# evaluate

def check_evaluate(args):
    try:
        data = json.loads(Path(args.candidate_json).read_text(encoding="utf-8"))
        a_attribute = data["candidate_a"]["attribute"]
        a_recorded = data["candidate_a"]["out_path"]
        depth_suffix = data["candidates"][DEPTH_ATTRIBUTE]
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
    got_a = out_path(a_attribute)
    if got_a == a_recorded:
        print(f"ok    {a_attribute} still evaluates to {got_a}")
    else:
        problems.append(f"{a_attribute} evaluates to {got_a}, and the recorded A-candidate is "
                        f"{a_recorded}")
    got_depth = out_path(DEPTH_ATTRIBUTE)
    if got_depth == got_a or got_depth == a_recorded:
        problems.append(f"{DEPTH_ATTRIBUTE} evaluates to the A-candidate's own path, {got_depth}")
    elif not got_depth.endswith(depth_suffix):
        problems.append(f"{DEPTH_ATTRIBUTE} evaluates to {got_depth}, whose name does not end in "
                        f"'{depth_suffix}'")
    else:
        print(f"ok    {DEPTH_ATTRIBUTE} evaluates to {got_depth}, its own")
    if problems:
        print(f"REFUSED: {len(problems)} problem(s)")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print("OK: the A-candidate has not moved, and A+0107 is a build of its own")
    return 0


# ---------------------------------------------------------------------------------------------

def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("patch")
    p.add_argument("--file", default=str(PATCH_FILE))
    s = sub.add_parser("source")
    s.add_argument("--source", required=True)
    s.add_argument("--expect", required=True, choices=("present", "absent"))
    s.add_argument("--conversion-sha256", default=CONVERSION_SHA256, help=argparse.SUPPRESS)
    i = sub.add_parser("installed")
    i.add_argument("--base", required=True)
    i.add_argument("--variant", required=True)
    e = sub.add_parser("evaluate")
    e.add_argument("--flake", default=str(REPO))
    e.add_argument("--nix")
    e.add_argument("--timeout", type=int, default=900)
    e.add_argument("--candidate-json", default=str(CANDIDATE_JSON), help=argparse.SUPPRESS)
    args = ap.parse_args(argv[1:])
    try:
        return {"patch": check_patch, "source": check_source,
                "installed": check_installed, "evaluate": check_evaluate}[args.command](args)
    except CannotTell as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
