#!/usr/bin/env python3
"""Rebuilds a milestone from a pristine private tree and compares the result with its manifest.

A milestone is a read-only snapshot of a validated state: three binaries, the private
configuration they were generated from, and a MANIFEST.txt of hashes. This script answers one
question about it -- can the same executable be produced again from nothing but its recorded
inputs? -- and keeps that question apart from two others it is easily mistaken for:

  1. SDK reproducibility      the same SDK derivation built twice gives the same bytes.
                              Measured separately (`nix build --rebuild`); here the SDK is only
                              *identified*, by its store path and patch set.
  2. Incremental stability    a second generator run in the SAME output tree writes nothing.
                              Measured on 2026-12-07; it says the generator is idempotent, not
                              that the tree can be produced again.
  3. Complete reproducibility a NEW tree, built from the recorded inputs alone, gives the same
                              generated code and the same three binaries. This is what this
                              script measures, and nothing had measured it before.

    rebuild_milestone.py --milestone M --work W --repo R (--image ISO | --modules DIR)
                         [--sdk SDK] [--steps check,prepare,generate,build,compare]
                         [--same-path [--original-root DIR]] [--candidate] [--jobs N]
                         [--bwrap PATH]

  check     reads the manifest, verifies the milestone against it, the SDK, the commit, the
            toolchain. Writes nothing anywhere. It runs first in EVERY invocation, whatever
            --steps says: no step runs on inputs that were not checked in the same run.
  prepare   creates W, which must not exist: an export of the milestone's commit, the staged
            game modules, the configuration copied out of the milestone, and the links.
  generate  runs the code generator in W. The output tree must not exist yet: it is made here,
            empty, because the generator writes through the link pc/generated and does not
            make the folder that link leads to.
  build     configures and builds in W. The build tree must not exist yet.
  compare   compares modules, generated code and binaries with the manifest, lists what the
            milestone's binaries depend on, and writes W/REBUILD_REPORT.md.

The milestone is never written to, and never changed in order to protect it. Every file in it
is opened for reading only, W may not be inside it, and its state -- every path, size, mode and
hash -- is recorded before the first step and compared after the last; any difference decides
the verdict whatever else succeeded.

That comparison notices a write; it does not prevent one. So the run does not go on unless the
milestone is effectively protected from what the run starts, in one of three ways:

  * it is on a read-only mount;
  * its permissions deny this user and this user cannot lift them (the files are someone
    else's, and the user is not root). Permissions the same user set are NOT protection: any
    command running as that user can lift them;
  * otherwise every command this run starts -- staging, the generator, the configuration, the
    build -- runs confined by bubblewrap: the whole file system is read-only there and the
    one writable place is W. Before anything is started a probe run inside that confinement
    must report that the milestone cannot be written, that nothing outside W can, and that
    what appears at W's place is W. No bubblewrap, or a probe that fails: the run stops.

A tree prepared in one invocation and continued in another is verified again each time: the
modules and the configuration against the manifest, the exported repository and the links
against what 'prepare' recorded, the generated code against what 'generate' recorded, the
binaries against what 'build' recorded, the SDK by evidence, and the milestone's seal against
the one taken when the tree was prepared. A tree also keeps what it was prepared with: another
--sdk, --same-path or --original-root on a later invocation stops the run.

W mirrors the layout of the private environment (W/game, W/fifawc10-ours/...), so the relative
paths written in the manifest of the code generator resolve inside W and nowhere else.

--same-path runs the generator and the build inside the same confinement, with W appearing at
the path of the original private environment instead of its own. A compiler can embed the
absolute path of what it compiles; when it does, a tree at another path cannot give the same
bytes, and that would say nothing about reproducibility. The first run should be WITHOUT this
flag: if the binaries match at a different path, they are path-independent and this flag is
not needed. The place W is shown at must already exist as a directory -- nothing here creates a
directory outside W -- must be the root the milestone recorded, and may not be inside W or
inside the milestone. Whatever is at that place stays as it is and is only hidden, inside the
namespace, for the duration of a command.

--candidate is another use of the same pristine tree, and NOT a rebuild of the milestone: the
same commit, the same modules and the same configuration, built against the current SDK (the
eleven-patch build, given with --sdk and identified by its recorded patch set). It produces the
executable the validation trials of LOT-05B run, away from the milestone and from the tree the
milestone was built in. The generated code is still compared with the milestone's fingerprints,
because the generator is expected to be unchanged; the binaries are reported and NOT compared as
mismatches, because a build against another SDK is not expected to give the same bytes. A
candidate run says nothing about the reproducibility of the milestone.

Every run ends with one of four verdicts, and each has its own exit status:

  0  COMPLETE SUCCESS   all five steps are done in W, everything compared is identical and
                        nothing was left unchecked. For a rebuild this is the measurement of
                        complete reproducibility; for a candidate it says the candidate was
                        built and nothing more.
  3  PARTIAL SUCCESS    everything this run did succeeded and matched, and it is not the whole
                        answer: steps remain to be done in W, or something is marked NOT DONE.
  1  DIVERGENCE         a difference is established: generated code, a binary, the milestone
                        against its own manifest -- or the milestone changed, which outranks
                        every other outcome.
  2  CANNOT CONCLUDE    the run stopped, or what it found does not settle the question: a
                        binary that differs at another path while the milestone's embeds the
                        original one is neither reproducible nor irreproducible until it has
                        been rebuilt with --same-path.
"""

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_sdk_variant  # noqa: E402

STEPS = ("check", "prepare", "generate", "build", "compare")
MODULES = ("default.xex", "fifadllzf.xex")
BINARIES = ("fifawc10", "libfifawc10_fifadllzf.so", "librexgpu-xenos.so")
GENERATED_MODULES = ("default", "fifadllzf")
TREE = "fifawc10-ours"          # the private build tree, under the private root
STATE = ".rebuild-state.json"
# Where each file of the milestone's config/ goes in a private build tree (docs/BUILDING_LINUX.md
# section 3). host-fifawc10.toml is the runtime configuration: not an input of the build.
RUNTIME_ONLY = ("host-fifawc10.toml",)
SHA = re.compile(r"^[0-9a-f]{64}$")
PROBE_FILE = ".rebuild-probe"
# The links of docs/BUILDING_LINUX.md section 3, relative so they hold at any path.
LINKS = (("VERSION", "../repo/VERSION"),
         ("pc/CMakeLists.txt", "../../repo/pc/CMakeLists.txt"),
         ("pc/CMakePresets.json", "../../repo/pc/CMakePresets.json"),
         ("pc/src", "../../repo/pc/src"),
         ("pc/res", "../../repo/pc/res"),
         ("pc/config", "../config"),
         ("pc/generated", "../generated"))
VERDICTS = {0: "COMPLETE SUCCESS", 3: "PARTIAL SUCCESS", 1: "DIVERGENCE", 2: "CANNOT CONCLUDE"}

# Run inside the confinement, before anything else is. It looks and does not touch: outside the
# work folder it only asks whether a write would be permitted (access(2) answers no on a
# read-only mount, for root too), and the one file it creates is inside the work folder.
PROBE = r"""
import json, os, sys
a = json.loads(sys.argv[1])
out = {}
def writable(root):
    found = []
    for d, subs, names in os.walk(root):
        for n in [""] + subs + names:
            p = os.path.join(d, n) if n else d
            if not os.path.islink(p) and os.access(p, os.W_OK):
                found.append(p)
    return found
out["milestone"] = writable(a["milestone"])[:5] if os.path.isdir(a["milestone"]) else "hidden"
out["outside"] = [p for p in a["outside"] if os.path.exists(p) and os.access(p, os.W_OK)]
if a["dest"]:
    try:
        out["token"] = open(os.path.join(a["dest"], a["file"])).read()
    except OSError as exc:
        out["token"] = "unreadable: %s" % exc
    try:
        with open(os.path.join(a["dest"], a["file"] + ".inside"), "w") as handle:
            handle.write(a["token"])
        out["wrote"] = True
    except OSError as exc:
        out["wrote"] = "refused: %s" % exc
print(json.dumps(out))
"""


class Stop(Exception):
    """The run cannot be carried out (exit 2)."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# --------------------------------------------------------------------------- the manifest

def parse_manifest(text):
    """The manifest as a dict. Raises Stop if a section the comparison needs is missing."""
    sections, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].split("(")[0].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)

    def hashes(name):
        out = {}
        for line in sections.get(name, []):
            parts = line.split()
            if len(parts) == 2 and SHA.match(parts[0]):
                out[parts[1][2:] if parts[1].startswith("./") else parts[1]] = parts[0]
        return out

    manifest = {
        "modules": hashes("Game modules"),
        "binaries": hashes("Binaries"),
        "configuration": hashes("Configuration"),
        "edition": " ".join(" ".join(sections.get("Edition", [])).split()),
        "sdk_dir": None, "sdk_note": "", "commit": None, "branch": None, "tree_changes": None,
        "generated": {},
    }
    for line in sections.get("SDK", []):
        if line.startswith("/"):
            manifest["sdk_dir"] = line.strip()
        elif line.strip():
            manifest["sdk_note"] = line.strip()
    for line in sections.get("Repository", []):
        words = line.split()
        if words[:1] == ["commit"] and len(words) == 2:
            manifest["commit"] = words[1]
        elif words[:1] == ["branch"] and len(words) == 2:
            manifest["branch"] = words[1]
        elif words[:1] == ["tree"] and len(words) >= 2 and words[1].isdigit():
            manifest["tree_changes"] = int(words[1])
    for line in sections.get("Generated code", []):
        words = line.split()
        # "<sha256>  default  49 files  20781050 bytes"
        if len(words) == 6 and SHA.match(words[0]) and words[3] == "files" and words[5] == "bytes":
            manifest["generated"][words[1]] = (words[0], int(words[2]), int(words[4]))

    problems = []
    if set(manifest["modules"]) != set(MODULES):
        problems.append(f"'Game modules' must hash {', '.join(MODULES)}")
    if set(manifest["binaries"]) != set(BINARIES):
        problems.append(f"'Binaries' must hash {', '.join(BINARIES)}")
    if not manifest["configuration"]:
        problems.append("'Configuration' hashes no file")
    if not manifest["sdk_dir"]:
        problems.append("'SDK' gives no path")
    if not manifest["commit"] or not re.fullmatch(r"[0-9a-f]{40}", manifest["commit"]):
        problems.append("'Repository' gives no full commit id")
    if set(manifest["generated"]) != set(GENERATED_MODULES):
        problems.append("'Generated code' must give a fingerprint for "
                        + " and ".join(GENERATED_MODULES))
    if problems:
        raise Stop("the manifest cannot be used: " + "; ".join(problems))
    return manifest


# --------------------------------------------------------------------------- the milestone, sealed

def seal(milestone):
    """{relative path: (kind, size, mode, sha256 or link target)} for everything in the milestone."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(milestone):
        for name in sorted(dirnames + filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, milestone)
            st = os.lstat(full)
            if os.path.islink(full):
                out[rel] = ("link", 0, st.st_mode, os.readlink(full))
            elif os.path.isdir(full):
                out[rel] = ("dir", 0, st.st_mode, "")
            else:
                out[rel] = ("file", st.st_size, st.st_mode, sha256_file(full))
    return out


def seal_digest(sealed):
    h = hashlib.sha256()
    for rel in sorted(sealed):
        h.update(repr((rel, sealed[rel])).encode())
    return h.hexdigest()


def seal_differences(before, after):
    out = []
    for rel in sorted(set(before) | set(after)):
        if rel not in after:
            out.append(f"gone: {rel}")
        elif rel not in before:
            out.append(f"new: {rel}")
        elif before[rel] != after[rel]:
            out.append(f"changed: {rel}")
    return out


def writable_entries(milestone):
    """Entries of the milestone the current user could write to. Reported, never changed."""
    out = []
    for dirpath, dirnames, filenames in os.walk(milestone):
        for name in [""] + sorted(dirnames + filenames):
            full = os.path.join(dirpath, name) if name else dirpath
            if not os.path.islink(full) and os.access(full, os.W_OK):
                out.append(os.path.relpath(full, milestone))
    return sorted(set(out))


def owners(milestone):
    """The user ids that own something in the milestone."""
    out = {os.lstat(milestone).st_uid}
    for dirpath, dirnames, filenames in os.walk(milestone):
        for name in dirnames + filenames:
            out.add(os.lstat(os.path.join(dirpath, name)).st_uid)
    return out


def on_read_only_mount(milestone):
    """True when every folder of the milestone is on a file system mounted read-only."""
    folders = [milestone] + [os.path.join(d, s) for d, subs, _ in os.walk(milestone) for s in subs]
    return all(os.statvfs(folder).f_flag & os.ST_RDONLY for folder in folders)


def protection_kind(read_only_mount, euid, owner_ids, writable):
    """What protects a milestone from a command running as euid, or (None, why nothing does).

    Permission bits count only when this user can neither write through them nor lift them:
    root writes whatever they say, and the owner of a file can change them.
    """
    if read_only_mount:
        return "a read-only mount", None
    if euid == 0:
        return None, "this run is root, for whom permission bits are not a barrier"
    if writable:
        return None, f"{len(writable)} of its entries are writable by this user"
    if euid in owner_ids:
        return None, ("its entries are read-only by permission bits that this user, who owns "
                      "them, can lift")
    return "permissions this user can neither write through nor change", None


def covers(parent, child):
    parent, child = Path(parent), Path(child)
    return child == parent or parent in child.parents


def tree_digest(root):
    """A digest of every path under root: its kind, its executable bit, its bytes or its target."""
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(dirnames + filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                entry = ("link", os.readlink(full))
            elif os.path.isdir(full):
                entry = ("dir", "")
            else:
                entry = ("file", bool(os.lstat(full).st_mode & 0o100), sha256_file(full))
            h.update(repr((rel, entry)).encode())
    return h.hexdigest()


# --------------------------------------------------------------------------- generated code

def fingerprint(generated_root, module, sort_directories):
    """(sha256, files, bytes) of generated/<module>, by the algorithm the manifest was written with.

    That algorithm walks the folder with os.walk, sorts the *files* of each folder, skips
    codegen.stamp, and feeds "<path relative to generated/>" then the file's sha256 digest. It
    does not sort the *folders*, so on a tree with sub-folders its result depends on the order
    the file system lists them in. sort_directories=True fixes that order; on a flat tree the
    two are the same thing.
    """
    h, files, size = hashlib.sha256(), 0, 0
    for dirpath, dirnames, filenames in os.walk(os.path.join(generated_root, module)):
        if sort_directories:
            dirnames.sort()
        for name in sorted(filenames):
            if name == "codegen.stamp":
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, generated_root)
            file_hash = hashlib.sha256()
            with open(full, "rb") as handle:
                for block in iter(lambda: handle.read(1 << 20), b""):
                    file_hash.update(block)
            h.update(rel.encode())
            h.update(file_hash.digest())
            files += 1
            size += os.path.getsize(full)
    return h.hexdigest(), files, size


def generated_inventory(generated_root):
    """What the manifest's fingerprint does and does not cover."""
    top_files = sorted(n for n in os.listdir(generated_root)
                       if os.path.isfile(os.path.join(generated_root, n)))
    other_dirs = sorted(n for n in os.listdir(generated_root)
                        if os.path.isdir(os.path.join(generated_root, n))
                        and n not in GENERATED_MODULES)
    nested = {}
    for module in GENERATED_MODULES:
        base = os.path.join(generated_root, module)
        nested[module] = sorted(os.path.relpath(os.path.join(d, s), base)
                                for d, subs, _ in os.walk(base) for s in subs)
    stamps = sorted(os.path.relpath(os.path.join(d, n), generated_root)
                    for d, _, names in os.walk(generated_root) for n in names
                    if n == "codegen.stamp")
    return {"top_files": top_files, "other_dirs": other_dirs, "nested": nested, "stamps": stamps}


# --------------------------------------------------------------------------- ELF, read only

def elf_info(path):
    """{'needed': [...], 'runpath': [...], 'sections': [(name, offset, size)]} of a 64-bit LE ELF."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise Stop(f"not a 64-bit little-endian ELF file: {path}")
    shoff, = struct.unpack_from("<Q", data, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    sections = []
    for i in range(shnum):
        name, stype, _flags, _addr, offset, size, link = struct.unpack_from(
            "<IIQQQQI", data, shoff + i * shentsize)
        sections.append({"name_offset": name, "type": stype, "offset": offset, "size": size,
                         "link": link})

    def cstring(table, offset):
        start = table["offset"] + offset
        return data[start:data.index(b"\0", start)].decode("utf-8", "replace")

    names = sections[shstrndx] if shstrndx < len(sections) else None
    for section in sections:
        section["name"] = cstring(names, section["name_offset"]) if names else ""
    needed, runpath = [], []
    for section in sections:
        if section["type"] != 6:                      # SHT_DYNAMIC
            continue
        strings = sections[section["link"]]
        for i in range(section["size"] // 16):
            tag, value = struct.unpack_from("<qQ", data, section["offset"] + i * 16)
            if tag == 0:
                break
            if tag == 1:                              # DT_NEEDED
                needed.append(cstring(strings, value))
            elif tag in (15, 29):                     # DT_RPATH, DT_RUNPATH
                runpath += [p for p in cstring(strings, value).split(":") if p]
    return {"needed": needed, "runpath": runpath,
            "sections": [(s["name"], s["offset"], s["size"]) for s in sections
                         if s["type"] not in (0, 8)]}  # not NULL, not NOBITS


def resolve_needed(binary, info):
    """[(library, where it resolves through the binary's own runpath, or None)]."""
    origin = os.path.dirname(os.path.abspath(binary))
    folders = [p.replace("$ORIGIN", origin).replace("${ORIGIN}", origin) for p in info["runpath"]]
    out = []
    for name in info["needed"]:
        found = next((os.path.join(f, name) for f in folders
                      if os.path.exists(os.path.join(f, name))), None)
        out.append((name, found))
    return out


def byte_differences(a_path, b_path, sections, limit=4096):
    """How two files differ: (bytes differing, runs, {section: bytes}, truncated)."""
    size_a, size_b = os.path.getsize(a_path), os.path.getsize(b_path)
    differing = runs = 0
    per_section = {}
    truncated = False
    with open(a_path, "rb") as fa, open(b_path, "rb") as fb:
        offset, in_run = 0, False
        while True:
            block_a, block_b = fa.read(1 << 16), fb.read(1 << 16)
            if not block_a and not block_b:
                break
            if block_a == block_b:
                offset += len(block_a)
                in_run = False
                continue
            for i in range(max(len(block_a), len(block_b))):
                same = i < len(block_a) and i < len(block_b) and block_a[i] == block_b[i]
                if same:
                    in_run = False
                    continue
                differing += 1
                if not in_run:
                    runs += 1
                    in_run = True
                position = offset + i
                name = next((n for n, o, s in sections if o <= position < o + s), "(no section)")
                per_section[name] = per_section.get(name, 0) + 1
            offset += max(len(block_a), len(block_b))
            if differing > limit * 1024:
                truncated = True
                break
    return {"sizes": (size_a, size_b), "bytes": differing, "runs": runs,
            "sections": per_section, "truncated": truncated}


def count_occurrences(path, needle):
    count, tail = 0, b""
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            data = tail + block
            count += data.count(needle)
            # Keep what could be the start of an occurrence cut by the block boundary; it is
            # shorter than the needle, so nothing is ever counted twice.
            tail = data[-(len(needle) - 1):] if len(needle) > 1 else b""
    return count


# --------------------------------------------------------------------------- CMake cache

def cmake_cache(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            m = re.match(r"^([A-Za-z0-9_\-.]+)(?::[A-Z]+)?=(.*)$", line.rstrip("\n"))
            if m:
                out[m.group(1)] = m.group(2)
    return out


CACHE_KEYS = ("CMAKE_BUILD_TYPE", "CMAKE_GENERATOR", "CMAKE_CXX_COMPILER", "CMAKE_C_COMPILER",
              "CMAKE_CXX_FLAGS", "CMAKE_C_FLAGS", "CMAKE_COMMAND", "rexglue_DIR")


# --------------------------------------------------------------------------- the run

class Run:
    def __init__(self, args):
        self.args = args
        self.milestone = Path(os.path.realpath(args.milestone))
        self.work = Path(os.path.abspath(args.work))
        self.repo = Path(os.path.realpath(args.repo))
        self.tree = self.work / TREE
        self.candidate = bool(args.candidate)
        self.lines = []          # the report
        self.mismatches = []     # differences established (DIVERGENCE)
        self.unsettled = []      # findings that do not settle the question (CANNOT CONCLUDE)
        self.not_done = []       # things this run did not do, said out loud (PARTIAL SUCCESS)
        self.milestone_changed = []   # outranks every other outcome
        self.completed = []      # the steps this invocation carried through
        self.only_check = False
        self.confined = False    # every command this run starts goes through bubblewrap
        self.bwrap = None
        self.prior = None        # the state of a work folder prepared by an earlier invocation
        self.sealed = None       # digest of the milestone's seal, taken before the first step

    # ---- reporting
    def say(self, text=""):
        print(text, flush=True)
        self.lines.append(text)

    def ok(self, text):
        self.say(f"ok        {text}")

    def bad(self, text):
        self.mismatches.append(text)
        self.say(f"MISMATCH  {text}")

    def skip(self, text):
        self.not_done.append(text)
        self.say(f"NOT DONE  {text}")

    def open_question(self, text):
        self.unsettled.append(text)
        self.say(f"UNSETTLED {text}")

    def note(self, text):
        self.say(f"note      {text}")

    # ---- guards
    def guard_paths(self):
        if not (self.milestone / "MANIFEST.txt").is_file():
            raise Stop(f"no MANIFEST.txt in {self.milestone}")
        work_real = Path(os.path.realpath(self.work))

        def inside(child, parent):
            return child == parent or parent in child.parents

        if inside(work_real, self.milestone) or inside(self.milestone, work_real):
            raise Stop("the work folder and the milestone must be apart: neither inside the other")
        if inside(work_real, self.repo):
            raise Stop("the work folder must not be inside the repository: nothing derived from "
                       "the game goes there")

    def load(self):
        self.guard_paths()
        text = (self.milestone / "MANIFEST.txt").read_text(encoding="utf-8")
        self.manifest = parse_manifest(text)
        cache = self.milestone / "bin" / "CMakeCache.txt"
        self.old_cache = cmake_cache(cache) if cache.is_file() else {}
        self.original_pc = self.old_cache.get("CMAKE_HOME_DIRECTORY")

        def sdk_root(path):
            path = Path(os.path.realpath(path))
            return path.parents[2] if path.parts[-3:] == ("lib", "cmake", "rexglue") else path

        self.prior = self.state()
        if self.prior is None:
            self.sdk = sdk_root(self.args.sdk or self.manifest["sdk_dir"])
            self.same_path = bool(self.args.same_path)
            self.original_root = self.args.original_root or (
                str(Path(self.original_pc).parents[1]) if self.original_pc else None)
            return
        # A tree keeps what it was prepared with; a later invocation may repeat it, not change it.
        prior = self.prior
        if prior["milestone"] != str(self.milestone):
            raise Stop("this work folder was prepared from another milestone")
        if self.args.candidate and not prior.get("candidate"):
            raise Stop("this work folder was prepared as a rebuild of the milestone, not as a "
                       "candidate; a tree keeps the purpose it was made for")
        self.candidate = bool(prior.get("candidate"))
        self.sdk = Path(prior["sdk"])
        if self.args.sdk and sdk_root(self.args.sdk) != self.sdk:
            raise Stop(f"this work folder was prepared against {self.sdk}, and --sdk now names "
                       f"{sdk_root(self.args.sdk)}; a tree keeps the SDK it was prepared for")
        self.same_path = bool(prior.get("same_path"))
        if self.args.same_path and not self.same_path:
            raise Stop("this work folder was prepared without --same-path; a tree keeps the path "
                       "it was prepared for. Prepare a new one with --same-path")
        self.original_root = prior.get("original_root")
        if self.args.original_root and self.args.original_root != self.original_root:
            raise Stop(f"this work folder was prepared for the original root {self.original_root}, "
                       f"and --original-root now names {self.args.original_root}")

    def state(self):
        path = self.work / STATE
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    def save_state(self, state):
        (self.work / STATE).write_text(json.dumps(state, indent=1, sort_keys=True) + "\n",
                                       encoding="utf-8")

    def need_state(self, step, after):
        state = self.state()
        if state is None:
            raise Stop(f"'{step}' needs a work folder made by 'prepare': {self.work}")
        if after not in state["done"]:
            raise Stop(f"'{step}' comes after '{after}', which has not been done in {self.work}")
        self.verify_tree(step, state)
        return state

    def config_target(self, rel):
        """Where a file of the milestone's config/ goes in the tree (docs/BUILDING_LINUX.md s. 3)."""
        if rel == "fifawc10_manifest.toml" or rel.startswith("fixes/"):
            return self.tree / "pc" / rel             # the manifest is a real file, never a link
        return self.tree / "config" / rel

    def generated_record(self):
        """What identifies the generated code as an input of the build; codegen.stamp excluded."""
        root = self.tree / "generated"
        if not root.is_dir():
            return None
        record = {module: list(fingerprint(root, module, sort_directories=True))
                  for module in GENERATED_MODULES}
        top = hashlib.sha256()
        for name in sorted(n for n in os.listdir(root) if os.path.isfile(root / n)):
            top.update(repr((name, sha256_file(root / name))).encode())
        record["(top level)"] = top.hexdigest()
        return record

    def built_record(self):
        build = self.tree / "build"
        return {name: sha256_file(build / name) for name in BINARIES if (build / name).is_file()}

    def verify_tree(self, step, state):
        """The inputs of a step, verified again -- whenever, and by whatever, the tree was left.

        Against the manifest where the manifest is the authority (modules, configuration);
        against what an earlier step recorded where only the tree can say (the exported
        repository, the links, the generated code, the binaries). The SDK and the milestone's
        own files were verified by 'check', which runs first in every invocation.
        """
        m = self.manifest
        recorded = state.get("inputs")
        if not recorded:
            raise Stop("this work folder records too little to be verified again (it was prepared "
                       "by an earlier version of this tool): prepare a new one")
        if recorded["seal"] != self.sealed:
            self.milestone_changed.append("since this work folder was prepared")
            raise Stop(f"'{step}' was not started: THE MILESTONE IS NOT WHAT IT WAS when this work "
                       "folder was prepared (its seal differs)")
        problems = []
        if state["commit"] != m["commit"]:
            problems.append("the commit it was exported at is not the manifest's")
        for name in MODULES:
            path = self.work / "game" / name
            if not path.is_file() or sha256_file(path) != m["modules"][name]:
                problems.append(f"game/{name} is not the module the manifest hashes")
        for rel, expected in sorted(m["configuration"].items()):
            if rel in RUNTIME_ONLY:
                continue
            path = self.config_target(rel)
            if not path.is_file() or path.is_symlink() or sha256_file(path) != expected:
                problems.append(f"{path.relative_to(self.work)} is not the file the manifest hashes")
        for link, target in LINKS:
            path = self.tree / link
            if not path.is_symlink() or os.readlink(path) != target:
                problems.append(f"{TREE}/{link} is not the link 'prepare' made")
        if tree_digest(self.work / "repo") != recorded["export"]:
            problems.append("the exported repository is not what 'prepare' exported")
        checked = ["the modules", "the configuration", "the exported repository", "the links"]
        if step in ("build", "compare"):
            if state.get("generated") != self.generated_record():
                problems.append("the generated code is not what the last step that wrote it left")
            checked.append("the generated code")
        if step == "compare":
            if state.get("built") != self.built_record():
                problems.append("the binaries are not what 'build' left")
            checked.append("the binaries")
        if problems:
            raise Stop(f"'{step}' was not started: this work folder is not what its earlier steps "
                       "left -- " + "; ".join(problems))
        self.ok(f"before '{step}': {', '.join(checked[:-1])} and {checked[-1]} are what the "
                "earlier steps verified or left")

    # ---- protection of the milestone, and confinement of what the run starts
    def protect(self):
        """Stops unless the milestone is effectively protected from what this run starts.

        Nothing here changes the milestone, its permissions included: when its own state does
        not protect it, the protection is put around the commands instead.
        """
        kind, why_not = protection_kind(on_read_only_mount(self.milestone), os.geteuid(),
                                        owners(self.milestone), writable_entries(self.milestone))
        if kind:
            self.ok(f"the milestone is protected from this user by {kind}")
        else:
            self.note(f"the milestone is not protected from this user by its own state: {why_not}. "
                      "It is left exactly as it is; the commands are confined instead")
        self.confined = self.same_path or kind is None
        if not self.confined:
            return
        self.bwrap = shutil.which(self.args.bwrap) or (
            self.args.bwrap if os.path.isfile(self.args.bwrap) else None)
        if not self.bwrap:
            what = "--same-path" if kind else "a milestone that nothing else protects"
            raise Stop(f"{what} needs bubblewrap, and '{self.args.bwrap}' was not found. Give it "
                       "with --bwrap, or mount the milestone read-only; this tool does not "
                       "change the milestone to protect it, and does not go on without protection")
        if self.same_path:
            self.check_destination()
        # A folder is shown, and written to, only if this tool prepared it and more than
        # 'check' was asked for; otherwise the probe looks and writes nothing at all.
        self.probe(tree=self.prior is not None and not self.only_check)

    def check_destination(self):
        """The place the work folder is shown at with --same-path, before anything is mounted."""
        root = self.original_root
        if not root:
            raise Stop("--same-path needs the original private root: give --original-root")
        if not os.path.isabs(root) or os.path.normpath(root) != root or root == "/":
            raise Stop(f"--same-path cannot show the work folder at '{root}': the place must be "
                       "an absolute path, written without '..' or a trailing '/', and not the "
                       "root of the file system")
        if self.original_pc and Path(self.original_pc) != Path(root) / TREE / "pc":
            raise Stop(f"the milestone was configured from {self.original_pc}, which is not "
                       f"{TREE}/pc under {root}")
        if not self.original_pc:
            self.note("the milestone has no CMake cache, so the root given with --original-root "
                      "cannot be checked against what the milestone recorded")
        if not os.path.isdir(root):
            raise Stop(f"--same-path: {root} does not exist as a directory here. The work folder "
                       "can only be shown at a place that exists, and this tool creates nothing "
                       "outside the work folder: create that empty directory yourself, or run on "
                       "the machine the milestone was built on")
        real = os.path.realpath(root)
        if covers(os.path.realpath(self.work), real):
            raise Stop(f"--same-path: {root} is inside the work folder")
        if covers(self.milestone, real):
            raise Stop(f"--same-path: {root} is inside the milestone")
        for what, path in (("the SDK", self.sdk),
                           ("the Python that runs this tool", os.path.realpath(sys.executable)),
                           ("bubblewrap", os.path.realpath(self.bwrap))):
            if covers(real, path):
                raise Stop(f"--same-path: showing the work folder at {root} would hide {what}, "
                           f"which is under it ({path})")

    def sandbox(self, dest):
        """bubblewrap's arguments: everything read-only; the work folder, shown at dest, writable.

        No other place is writable. /dev is a minimal private one, so /dev/null works; /tmp is
        the read-only one of the host, and TMPDIR points into the work folder.
        """
        argv = [self.bwrap, "--die-with-parent", "--cap-drop", "ALL", "--ro-bind", "/", "/",
                "--dev", "/dev"]
        if dest is not None:
            argv += ["--bind", str(self.work), str(dest),
                     "--setenv", "TMPDIR", str(Path(dest) / "tmp")]
        return argv

    def probe(self, tree):
        """Looks from inside the confinement, and stops unless it is what it has to be."""
        if tree:
            dests = [self.work] + ([Path(self.original_root)] if self.same_path else [])
        else:
            dests = [None]
        for dest in dests:
            token = secrets.token_hex(16)
            outside = [str(self.repo), os.path.expanduser("~"), "/", str(self.work.parent),
                       str(self.sdk)]
            marks = []
            if dest is not None:
                marks = [self.work / PROBE_FILE, self.work / (PROBE_FILE + ".inside")]
                marks[0].write_text(token, encoding="utf-8")
                if dest != self.work:
                    outside.append(str(self.work))
                outside = [path for path in outside if not covers(dest, path)]
            request = {"milestone": str(self.milestone), "outside": sorted(set(outside)),
                       "dest": str(dest) if dest is not None else "", "file": PROBE_FILE,
                       "token": token}
            try:
                done = subprocess.run(self.sandbox(dest) + ["--", sys.executable, "-c", PROBE,
                                                            json.dumps(request)],
                                      capture_output=True, text=True, timeout=300)
                landed = marks[1].read_text(encoding="utf-8") if marks and marks[1].is_file() else None
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise Stop(f"bubblewrap could not be run: {exc}") from exc
            finally:
                for mark in marks:
                    if mark.is_file():
                        mark.unlink()
            try:
                seen = json.loads(done.stdout) if done.returncode == 0 else None
            except ValueError:
                seen = None
            if seen is None:
                reason = (done.stderr.strip().splitlines() or ["no output"])[-1]
                raise Stop(f"bubblewrap could not confine a command here ({reason}). Without it "
                           "nothing protects the milestone from what this run would start: make "
                           "bubblewrap work for this user, or mount the milestone read-only")
            problems = []
            if seen["milestone"] != "hidden" and seen["milestone"]:
                problems.append("the milestone can be written there: " + ", ".join(seen["milestone"]))
            if seen["outside"]:
                problems.append("these places outside the work folder can be written there: "
                                + ", ".join(seen["outside"]))
            if dest is not None:
                if seen.get("token") != token:
                    problems.append(f"what appears at {dest} there is not the work folder")
                if seen.get("wrote") is not True or landed != token:
                    problems.append(f"a file written at {dest} there did not arrive in the work folder")
            if problems:
                raise Stop("the confinement is not what it has to be, so nothing was started: "
                           + "; ".join(problems))
        shown = ("what appears at " + " and at ".join(str(d) for d in dests) + " is the work folder"
                 if tree else "no work folder was shown: there is none yet, or only 'check' was asked for")
        self.ok("confined by bubblewrap, as seen from inside: the milestone cannot be written "
                f"or is hidden, nothing outside the work folder can be written, and {shown}")

    # ---- commands
    def command(self, argv, cwd, log_name, at_original=False):
        """Runs argv in cwd (a path under the work folder); returns its exit code.

        Confined whenever the run is; at_original shows the work folder at the original root.
        """
        cwd = Path(cwd)
        if self.confined:
            dest = Path(self.original_root) if at_original else self.work

            def inner(path):
                return dest / Path(path).relative_to(self.work)

            argv = self.sandbox(dest) + ["--chdir", str(inner(cwd)), "--"] + [
                str(inner(a)) if isinstance(a, Path) and covers(self.work, a) else str(a)
                for a in argv]
            run_cwd = None
        else:
            argv, run_cwd = [str(a) for a in argv], str(cwd)
        log = self.work / "logs" / log_name
        log.parent.mkdir(parents=True, exist_ok=True)
        self.say(f"run       {' '.join(argv)}")
        started = time.time()
        with open(log, "w", encoding="utf-8") as handle:
            code = subprocess.run(argv, cwd=run_cwd, stdout=handle, stderr=subprocess.STDOUT).returncode
        self.say(f"          exit {code} after {time.time() - started:.0f} s; log: {log}")
        return code

    # ---- step: check
    def step_check(self):
        m = self.manifest
        self.say("## Inputs")
        self.say(f"milestone {self.milestone}")
        self.say(f"edition   {m['edition']}")

        # The milestone against its own manifest.
        for rel, expected in sorted(m["configuration"].items()):
            path = self.milestone / "config" / rel
            if not path.is_file():
                self.bad(f"the milestone has no config/{rel}, which its manifest hashes")
            elif sha256_file(path) != expected:
                self.bad(f"config/{rel} in the milestone is not the file its manifest hashes")
        listed = set(m["configuration"])
        on_disk = {os.path.relpath(os.path.join(d, n), self.milestone / "config")
                   for d, _, names in os.walk(self.milestone / "config") for n in names}
        for rel in sorted(on_disk - listed):
            self.bad(f"config/{rel} is in the milestone and not in its manifest")
        if not [x for x in self.mismatches if "config/" in x]:
            self.ok(f"the {len(listed)} configuration files of the milestone are the ones its "
                    "manifest hashes")
        for name, expected in sorted(m["binaries"].items()):
            path = self.milestone / "bin" / name
            if not path.is_file() or sha256_file(path) != expected:
                self.bad(f"bin/{name} in the milestone is not the file its manifest hashes")
            else:
                self.ok(f"bin/{name} is the file the manifest hashes")

        # The SDK: identified by evidence, and it must be the one the manifest names.
        refs, _ = check_sdk_variant.load_references(self.args.references)
        try:
            root = check_sdk_variant.sdk_root(self.sdk)
            variant, why = check_sdk_variant.identify(root, refs, self.args.patches)
        except check_sdk_variant.CannotTell as exc:
            raise Stop(f"the SDK cannot be identified: {exc}") from exc
        manifest_root = Path(m["sdk_dir"])
        if manifest_root.parts[-3:] == ("lib", "cmake", "rexglue"):
            manifest_root = manifest_root.parents[2]
        if self.candidate:
            if variant != "eleven":
                self.bad(f"a candidate is built against the eleven-patch SDK, and {root} is "
                         f"{variant or 'unknown'}: {why}")
            else:
                self.ok(f"candidate: the SDK is the eleven-patch build ({why}): {root}")
                self.note(f"the milestone was built against {manifest_root}; this run does not "
                          "rebuild the milestone and will say nothing about its reproducibility")
        elif str(root) != str(manifest_root):
            self.bad(f"the SDK is {root}; the manifest names {manifest_root}")
        elif variant != "ten":
            self.bad(f"the SDK the manifest names is not the ten-patch reference ({variant}: {why})")
        else:
            self.ok(f"the SDK is the one the manifest names, and it is the ten-patch reference: {root}")

        # The repository commit, and whether anything the build reads has changed since.
        def git(*argv):
            return subprocess.run(["git", "-C", str(self.repo), *argv], capture_output=True, text=True)

        if git("cat-file", "-e", m["commit"] + "^{commit}").returncode != 0:
            raise Stop(f"the repository at {self.repo} does not have commit {m['commit']}")
        self.ok(f"the repository has the milestone's commit {m['commit'][:12]}")
        if m["tree_changes"]:
            self.note(f"the manifest says the checkout had {m['tree_changes']} uncommitted change(s) "
                      "and does not name them; the rebuild uses the commit alone. If a build input "
                      "was among them, the comparison below will show it and cannot explain it")

        # The toolchain the milestone was configured with.
        for key in CACHE_KEYS:
            if key in self.old_cache:
                self.note(f"milestone CMakeCache: {key}={self.old_cache[key]}")
        compiler = self.old_cache.get("CMAKE_CXX_COMPILER")
        if compiler and os.path.isabs(compiler):
            (self.ok if os.path.exists(compiler) else self.bad)(
                f"the compiler the milestone was built with is {'present' if os.path.exists(compiler) else 'ABSENT'}: {compiler}")
        elif not self.old_cache:
            self.skip("the milestone has no bin/CMakeCache.txt, so its toolchain cannot be compared")

        # What keeps the SDK in the store (docs/ROADMAP.md, arbitrage 8).
        nix_store = shutil.which(self.args.nix_store)
        if not nix_store:
            self.skip("no nix-store here: whether a garbage-collector root holds the SDK was "
                      "not checked")
        else:
            roots = subprocess.run([nix_store, "--query", "--roots", str(self.sdk)],
                                   capture_output=True, text=True)
            listed = [line for line in roots.stdout.splitlines() if line.strip()]
            # A running process that has the SDK open is listed too (/proc/..., {temp:...});
            # it holds the path only for as long as it runs, so it is not a protection.
            kept = [line for line in listed if not line.startswith(("/proc/", "{"))]
            if roots.returncode != 0:
                self.skip("nix-store could not list the garbage-collector roots of the SDK")
            elif kept:
                self.ok(f"the SDK is held by {len(kept)} lasting garbage-collector root(s)")
            else:
                self.skip("no lasting root keeps the SDK from the garbage collector"
                          + (f" ({len(listed)} running process(es) hold it for now)" if listed else "")
                          + ": the protection decided for it is not in place on this machine. "
                          "The binaries load it from the store; after a collection they would "
                          "not start until it is built again. `nix-store --realise "
                          f"{self.sdk} --add-root <a path you keep>` puts a root in place")
        self.say()

    # ---- step: prepare
    def step_prepare(self):
        m = self.manifest
        self.say("## The pristine tree")
        if self.work.exists():
            raise Stop(f"{self.work} already exists; a pristine tree is made, never reused")

        self.work.mkdir(parents=True)
        (self.work / "tmp").mkdir()                   # TMPDIR of the confined commands
        tree = self.tree
        for folder in ("pc/fixes", "config", "logs"):
            (tree / folder).mkdir(parents=True)
        if self.confined:
            self.probe(tree=True)                     # again, now that there is a folder to show

        # The repository, exported at the milestone's commit: nothing uncommitted can come along.
        export = self.work / "repo"
        export.mkdir()
        archive = subprocess.Popen(["git", "-C", str(self.repo), "archive", m["commit"]],
                                   stdout=subprocess.PIPE)
        untar = subprocess.run(["tar", "-x", "-C", str(export)], stdin=archive.stdout)
        if archive.wait() != 0 or untar.returncode != 0:
            raise Stop("the export of the milestone's commit failed")
        self.ok(f"exported commit {m['commit'][:12]} to {export}")

        for link, target in LINKS:
            os.symlink(target, tree / link)
        for link in ("VERSION", "pc/CMakeLists.txt", "pc/CMakePresets.json", "pc/src", "pc/res"):
            if not (tree / link).exists():
                raise Stop(f"{link} does not exist in commit {m['commit'][:12]}")

        # The configuration, copied OUT of the milestone and verified after the copy.
        copied = 0
        for rel, expected in sorted(m["configuration"].items()):
            if rel in RUNTIME_ONLY:
                continue
            target = self.config_target(rel)
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(self.milestone / "config" / rel, "rb") as source, open(target, "wb") as out:
                shutil.copyfileobj(source, out)
            if sha256_file(target) != expected:
                raise Stop(f"the copy of config/{rel} is not the file the manifest hashes")
            copied += 1
        self.ok(f"copied {copied} configuration files out of the milestone, each verified against "
                "the manifest")
        for rel in RUNTIME_ONLY:
            if rel in m["configuration"]:
                self.note(f"{rel} is the runtime configuration, not an input of the build: not copied")

        # The game modules: staged afresh from the image, or copied from a folder; hashed either way.
        game = self.work / "game"
        game.mkdir()
        if self.args.image:
            # stage_edition.py exits 0 when the modules are upstream's edition and 1 when they
            # are another one, which is the normal case here; only 2 is a failure. Which
            # modules they are is decided below, against the manifest, not by that verdict.
            # -B: the interpreter leaves no bytecode in the export, which is verified again later.
            code = self.command([sys.executable, "-B", export / "tools" / "stage_edition.py",
                                 "--image", self.args.image, "--into", game],
                                self.work, "stage_edition.log")
            if code not in (0, 1):
                raise Stop("staging the modules from the image failed; see the log")
        else:
            for name in MODULES:
                source = Path(self.args.modules) / name
                if not source.is_file():
                    raise Stop(f"no {name} in {self.args.modules}")
                shutil.copyfile(source, game / name)
            self.note("the modules were copied from a folder, not staged from the image: the "
                      "extraction itself is not part of this rebuild")
        for name in MODULES:
            path = game / name
            if not path.is_file():
                raise Stop(f"{name} was not staged")
            if sha256_file(path) != m["modules"][name]:
                self.bad(f"{name} is not the module the milestone was built from")
            else:
                self.ok(f"{name} is the module the manifest hashes")
        if self.mismatches:
            raise Stop("an input is not the milestone's (see the mismatches above); nothing was "
                       "generated or built")

        self.save_state({"milestone": str(self.milestone), "commit": m["commit"],
                         "sdk": str(self.sdk), "done": ["prepare"],
                         "candidate": self.candidate,
                         "same_path": self.same_path,
                         "original_root": self.original_root,
                         "modules_from": "image" if self.args.image else "folder",
                         "inputs": {"seal": self.sealed, "export": tree_digest(export)}})
        self.say()

    # ---- step: generate
    def step_generate(self):
        self.say("## Generation, in a tree that holds no generated code")
        state = self.need_state("generate", "prepare")
        generated = self.tree / "generated"
        if os.path.lexists(generated):
            raise Stop(f"{generated} already exists: a second run in the same tree would measure "
                       "incremental stability, which is another question")
        # The manifest names generated/<module> beside itself, so the generator writes THROUGH
        # the link pc/generated. It makes the module's folder and not the link's target: on a
        # link that leads nowhere it stops with "cannot create directories: File exists". The
        # target is therefore made here, empty, a moment before the generator starts.
        generated.mkdir()
        code = self.command([Path(state["sdk"]) / "bin" / "rexglue", "codegen", "--log-level=debug",
                             "--log-file=../logs/codegen.log", "fifawc10_manifest.toml"],
                            self.tree / "pc", "codegen.stdout.log", at_original=state["same_path"])
        if code != 0:
            raise Stop("the generator failed; see the logs. Nothing was built")
        missing = [module for module in GENERATED_MODULES if not (generated / module).is_dir()]
        if missing:
            raise Stop("the generator ended without an error and left no "
                       + " and no ".join(f"generated/{module}" for module in missing)
                       + "; see the logs. Nothing was built")
        state["generated"] = self.generated_record()
        state["done"].append("generate")
        self.save_state(state)
        self.say()

    # ---- step: build
    def step_build(self):
        self.say("## Build, in a tree that holds no build")
        state = self.need_state("build", "generate")
        build = self.tree / "build"
        if build.exists():
            raise Stop(f"{build} already exists: a pristine build is configured once, from nothing")
        build_type = self.old_cache.get("CMAKE_BUILD_TYPE", "Release")
        generator = self.old_cache.get("CMAKE_GENERATOR", "Ninja")
        compiler = self.old_cache.get("CMAKE_CXX_COMPILER", "clang++")
        if "CMAKE_CXX_COMPILER" not in self.old_cache:
            self.note("the milestone's CMake cache was not available: using the documented "
                      "defaults (Release, Ninja, clang++)")
        configure = [self.args.cmake, "-S", self.tree / "pc", "-B", build, "-G", generator,
                     f"-DCMAKE_BUILD_TYPE={build_type}", f"-DCMAKE_CXX_COMPILER={compiler}",
                     f"-Drexglue_DIR={state['sdk']}/lib/cmake/rexglue"]
        if self.old_cache.get("CMAKE_C_COMPILER"):
            configure.append(f"-DCMAKE_C_COMPILER={self.old_cache['CMAKE_C_COMPILER']}")
        if self.command(configure, self.tree, "cmake-configure.log",
                        at_original=state["same_path"]) != 0:
            raise Stop("the configuration failed; see the log")
        if self.command([self.args.cmake, "--build", build, "--parallel", str(self.args.jobs)],
                        self.tree, "cmake-build.log", at_original=state["same_path"]) != 0:
            raise Stop("the build failed; see the log")
        after_build = self.generated_record()
        if after_build != state["generated"]:
            self.note("the build rewrote generated code: what 'compare' reads is the tree as the "
                      "build left it, not as the generator did")
            state["generated"] = after_build
        state["built"] = self.built_record()
        state["done"].append("build")
        self.save_state(state)
        self.say()

    # ---- step: compare
    def step_compare(self):
        self.say("## Outputs, against the manifest")
        state = self.need_state("compare", "build")
        m = self.manifest
        where = ("at the ORIGINAL path, inside a mount namespace" if state["same_path"]
                 else "at a path that is not the original one")
        self.say(f"the tree was generated and built {where}")

        # Generated code.
        generated = self.tree / "generated"
        inventory = generated_inventory(generated)
        for module in GENERATED_MODULES:
            want = m["generated"][module]
            got = fingerprint(generated, module, sort_directories=True)
            alt = fingerprint(generated, module, sort_directories=False)
            if got == want or alt == want:
                self.ok(f"generated/{module}: {got[1]} files, {got[2]} bytes, fingerprint as recorded")
                if got != alt:
                    self.note(f"generated/{module} has sub-folders and the recorded fingerprint "
                              "depends on the order the file system lists them in; it matched in "
                              + ("sorted" if got == want else "file-system") + " order")
            else:
                self.bad(f"generated/{module}: fingerprint {got[0][:16]}… over {got[1]} files and "
                         f"{got[2]} bytes; recorded {want[0][:16]}… over {want[1]} files and "
                         f"{want[2]} bytes")
        if inventory["top_files"] or inventory["other_dirs"]:
            self.note("NOT covered by the recorded fingerprint, which walks only "
                      + " and ".join(f"generated/{x}" for x in GENERATED_MODULES) + ": "
                      + ", ".join(inventory["top_files"] + [d + "/" for d in inventory["other_dirs"]]))
        self.note(f"codegen.stamp is excluded by design ({len(inventory['stamps'])} found): it is "
                  "rewritten on every run")

        # Binaries.
        old_bin, new_bin = self.milestone / "bin", self.tree / "build"
        identical = 0
        original_root = state.get("original_root")
        for name in BINARIES:
            new = new_bin / name
            if not new.is_file():
                self.bad(f"{name} was not built")
                continue
            got = sha256_file(new)
            if self.candidate:
                same = got == m["binaries"][name]
                identical += same
                self.note(f"{name}: {os.path.getsize(new)} bytes, sha256 {got[:16]}…, "
                          + ("identical to the milestone's" if same else
                             "not the milestone's, as expected of a build against another SDK"))
                continue
            if got == m["binaries"][name]:
                identical += 1
                self.ok(f"{name}: {os.path.getsize(new)} bytes, sha256 as recorded")
                continue
            info = elf_info(old_bin / name)
            diff = byte_differences(old_bin / name, new, info["sections"])
            sections = ", ".join(f"{k} {v}" for k, v in sorted(diff["sections"].items(),
                                                              key=lambda kv: -kv[1])[:8])
            embedded = count_occurrences(old_bin / name, original_root.encode()) if original_root else 0
            # A difference at another path, in a file that holds its original path, establishes
            # nothing yet: it is the one outcome that is neither a match nor a divergence.
            (self.open_question if embedded and not state["same_path"] else self.bad)(
                f"{name}: sha256 {got[:16]}…, recorded {m['binaries'][name][:16]}…; sizes "
                f"{diff['sizes'][0]} (milestone) and {diff['sizes'][1]} (rebuilt); "
                f"{diff['bytes']}{'+' if diff['truncated'] else ''} bytes differ in "
                f"{diff['runs']} run(s); by section of the milestone's file: {sections}")
            if diff["sizes"][0] != diff["sizes"][1]:
                self.note(f"{name}: the two files are not the same size, so everything after the "
                          "first inserted byte is shifted and the per-section count above is "
                          "only an indication of where the difference starts")
            if original_root:
                rebuilt = count_occurrences(new, str(self.work).encode())
                self.note(f"{name}: the milestone's file holds the original private path "
                          f"{embedded} time(s); the rebuilt one holds this work folder's path "
                          f"{rebuilt} time(s)")
                if embedded and not state["same_path"]:
                    self.note(f"{name} embeds the path it was built at, so a tree at another path "
                              "cannot give the same bytes. That is not yet a verdict on "
                              "reproducibility: run again in a new work folder with --same-path")
        self.say()

        # New cache against the milestone's.
        new_cache_path = new_bin / "CMakeCache.txt"
        if self.old_cache and new_cache_path.is_file():
            new_cache = cmake_cache(new_cache_path)
            for key in CACHE_KEYS:
                old, new = self.old_cache.get(key), new_cache.get(key)
                if old is None and new is None:
                    continue                          # set in neither: nothing to compare
                if old == new:
                    self.ok(f"CMake {key} is the milestone's")
                elif self.candidate and key == "rexglue_DIR":
                    self.note(f"CMake rexglue_DIR is the candidate's SDK, {new!r}; the "
                              f"milestone's is {old!r}")
                else:
                    self.bad(f"CMake {key} differs: milestone {old!r}, rebuild {new!r}")
        else:
            self.skip("the CMake caches could not be compared")
        self.say()

        if self.candidate:
            self.say("## The candidate, before anyone launches it")
            host, module = new_bin / BINARIES[0], new_bin / BINARIES[1]
            bare = new_bin / BINARIES[1][len("lib"):-len(".so")]
            if module.is_file() and host.is_file():
                self.ok(f"{BINARIES[1]} is beside {BINARIES[0]}, which is the one place the "
                        "eleven-patch runtime looks for it")
            else:
                self.bad(f"{BINARIES[1]} is not beside {BINARIES[0]}: the eleven-patch runtime "
                         "would not find it")
            if os.path.lexists(bare):
                self.bad(f"{bare.name} exists beside the executable: that is the link of route A, "
                         "and a candidate must load its module without it")
            else:
                self.ok("no bare-name link beside the executable: nothing of route A is in place")
            if host.is_file():
                info = elf_info(host)
                self.say(f"{BINARIES[0]}: RUNPATH {':'.join(info['runpath']) or '(none)'}")
                for library, found in resolve_needed(host, info):
                    self.say(f"            {library} -> {found or '(not resolved from its RUNPATH)'}")
            self.say()

        # What the milestone's binaries need at run time.
        self.say("## Dependencies of the milestone's binaries")
        store_paths = set()
        for name in BINARIES:
            info = elf_info(old_bin / name)
            self.say(f"{name}: RUNPATH {':'.join(info['runpath']) or '(none)'}")
            for path in info["runpath"]:
                match = re.match(r"^(/nix/store/[^/]+)", path)
                if match:
                    store_paths.add(match.group(1))
            for library, found in resolve_needed(old_bin / name, info):
                if found:
                    self.say(f"            {library} -> {found}")
                elif library in BINARIES or library.startswith(("libc.", "libm.", "libdl.",
                                                                "libpthread.", "librt.", "ld-linux")):
                    self.say(f"            {library} -> (beside the executable, or the C library)")
                else:
                    self.note(f"{name} needs {library}, which its own RUNPATH does not resolve "
                              "from the milestone folder")
        for path in sorted(store_paths):
            (self.ok if os.path.isdir(path) else self.bad)(
                f"store path {'present' if os.path.isdir(path) else 'ABSENT'}: {path}")
        self.say()

        self.say("## What this run established")
        self.say("1. SDK reproducibility: NOT measured by this run. The SDK was identified, by "
                 "store path and patch set, as the one the manifest names.")
        self.say("2. Incremental stability: NOT measured by this run, and not what it is about.")
        generated_ok = not [x for x in self.mismatches if x.startswith("generated/")]
        if self.candidate:
            self.say("3. Complete reproducibility of the milestone's executable: NOT measured by "
                     "this run. This was a CANDIDATE: the milestone's commit, modules and "
                     "configuration, built against the eleven-patch SDK.")
            self.say("   generated code, from a new tree and the eleven-patch generator: "
                     + ("identical to the fingerprints recorded for the milestone" if generated_ok
                        else "DIFFERENT from the fingerprints recorded for the milestone"))
            self.say(f"   binaries: {identical} of {len(BINARIES)} identical to the milestone's; "
                     "a difference is expected and is not a verdict on anything")
            self.say(f"   the candidate is in {new_bin}. It has NOT been run.")
        else:
            self.say("3. Complete reproducibility, from a pristine tree " + where + ":")
            self.say(f"   generated code: {'identical to the recorded fingerprints' if generated_ok else 'DIFFERENT'}")
            self.say(f"   binaries: {identical} of {len(BINARIES)} identical to the milestone's")
        state["done"].append("compare")
        self.save_state(state)


    # ---- the verdict
    def verdict(self, stopped):
        """One of four, said in one line; returns its exit status."""
        state = self.state() if self.work.is_dir() else None
        done = (state or {}).get("done", [])
        remaining = [s for s in ("prepare", "generate", "build") if s not in done]
        if "compare" not in self.completed:
            remaining.append("compare")
        before_stop = (f" Before it stopped, {len(self.mismatches)} difference(s) were found, "
                       "marked MISMATCH above." if self.mismatches else "")
        if self.milestone_changed:
            code = 1
            text = ("THE MILESTONE CHANGED " + " and ".join(self.milestone_changed) + ". This "
                    "outranks everything else this run did or found; see the lines above for what "
                    "changed, and restore the milestone before anything else is concluded")
        elif stopped:
            code, text = 2, f"the run stopped: {stopped}.{before_stop}"
        elif self.mismatches:
            code = 1
            text = f"{len(self.mismatches)} difference(s) established, marked MISMATCH above"
        elif self.unsettled:
            code = 2
            text = (f"{len(self.unsettled)} finding(s) do not settle the question, marked "
                    "UNSETTLED above; nothing may be called reproducible or irreproducible on "
                    "this run")
        elif remaining or self.not_done:
            code, reasons = 3, []
            if remaining:
                reasons.append("not yet done in this work folder: " + ", ".join(remaining))
            if self.not_done:
                reasons.append(f"{len(self.not_done)} thing(s) marked NOT DONE above")
            text = ("everything this run did succeeded and matched, and it is not the whole "
                    "answer -- " + "; ".join(reasons))
        elif self.candidate:
            code = 0
            text = ("the candidate was built from the milestone's inputs in a pristine tree, and "
                    "its generated code is the milestone's. This is NOT a verdict on the "
                    "reproducibility of the milestone, and the candidate has NOT been run")
        else:
            code = 0
            text = ("the milestone was rebuilt from a pristine tree and everything compared is "
                    "identical: the generated code and the three binaries")
        self.say(f"VERDICT: {VERDICTS[code]} -- {text}")
        return code


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--milestone", required=True)
    ap.add_argument("--work", required=True, help="the pristine tree to create; must not exist")
    ap.add_argument("--repo", default=str(check_sdk_variant.REPO),
                    help="a clone of this repository that has the milestone's commit")
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--image", help="the disc image the modules are staged from")
    source.add_argument("--modules", help="a folder holding default.xex and fifadllzf.xex")
    ap.add_argument("--sdk", help="the SDK to build against (default: the one the manifest names)")
    ap.add_argument("--steps", default=",".join(STEPS))
    ap.add_argument("--same-path", action="store_true")
    ap.add_argument("--candidate", action="store_true",
                    help="build the same inputs against the eleven-patch SDK given with --sdk; "
                         "not a rebuild of the milestone")
    ap.add_argument("--original-root", help="with --same-path: the original private root")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--cmake", default="cmake", help=argparse.SUPPRESS)
    ap.add_argument("--bwrap", default="bwrap",
                    help="bubblewrap, when it is not on the PATH: it confines every command the "
                         "run starts whenever the milestone is not otherwise protected, and "
                         "always with --same-path")
    ap.add_argument("--nix-store", default="nix-store", help=argparse.SUPPRESS)
    ap.add_argument("--references", default=str(check_sdk_variant.REFERENCES), help=argparse.SUPPRESS)
    ap.add_argument("--patches", default=str(check_sdk_variant.PATCHES), help=argparse.SUPPRESS)
    args = ap.parse_args(argv[1:])

    steps = [s for s in args.steps.split(",") if s]
    unknown = [s for s in steps if s not in STEPS]
    if unknown or not steps:
        ap.error(f"--steps takes a comma-separated subset of {', '.join(STEPS)}")
    # 'check' runs first in every invocation: no step runs on inputs this run did not check.
    steps = ["check"] + [s for s in STEPS[1:] if s in steps]
    if "prepare" in steps and not (args.image or args.modules):
        ap.error("'prepare' needs --image or --modules")
    if args.candidate and args.same_path:
        ap.error("--candidate is not compared byte for byte, so --same-path has nothing to show")
    prepared = (Path(args.work) / STATE).is_file()    # then the tree says which SDK it keeps
    if args.candidate and not args.sdk and not prepared:
        ap.error("--candidate needs --sdk: the eleven-patch SDK to build against")

    run = Run(args)
    run.only_check = steps == ["check"]
    stopped = None
    try:
        run.load()
        run.say(f"# {'Candidate build from the inputs' if run.candidate else 'Rebuild'} of "
                f"{run.milestone.name}")
        run.say(f"steps: {', '.join(steps)}")
        run.protect()
        before = seal(run.milestone)
        run.sealed = seal_digest(before)
        run.say(f"milestone sealed: {len(before)} entries, digest {run.sealed[:16]}…")
        run.say()
        try:
            for step in steps:
                getattr(run, f"step_{step}")()
                run.completed.append(step)
        finally:
            after = seal(run.milestone)
            changes = seal_differences(before, after)
            if changes:
                run.milestone_changed.append("during this run")
                run.say(f"MISMATCH  THE MILESTONE CHANGED during this run ({len(changes)} "
                        "entr(ies)): " + "; ".join(changes[:10]))
            else:
                run.ok(f"the milestone is untouched: {len(after)} entries, digest "
                       f"{seal_digest(after)[:16]}…, as before the first step")
    except Stop as exc:
        run.say(f"STOPPED   {exc}")
        stopped = str(exc)
    if run.not_done:
        run.say(f"{len(run.not_done)} thing(s) this run did NOT do are marked NOT DONE above")
    code = run.verdict(stopped)
    if run.work.is_dir() and (run.work / STATE).is_file():
        report = run.work / "REBUILD_REPORT.md"
        with open(report, "a", encoding="utf-8") as handle:
            handle.write("\n".join(run.lines) + "\n\n")
        print(f"report appended to {report} (private: it names private paths)")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
