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

  check     reads the manifest, verifies the milestone against it, the SDK, the commit, the
            toolchain. Writes nothing anywhere.
  prepare   creates W, which must not exist: an export of the milestone's commit, the staged
            game modules, the configuration copied out of the milestone, and the links.
  generate  runs the code generator in W. The output tree must not exist yet.
  build     configures and builds in W. The build tree must not exist yet.
  compare   compares modules, generated code and binaries with the manifest, lists what the
            milestone's binaries depend on, and writes W/REBUILD_REPORT.md.

The milestone is never written to. Every file in it is opened for reading only, W may not be
inside it, and its state -- every path, size, mode and hash -- is recorded before the first step
and compared after the last; any difference fails the run whatever else succeeded.

W mirrors the layout of the private environment (W/game, W/fifawc10-ours/...), so the relative
paths written in the manifest of the code generator resolve inside W and nowhere else.

--same-path runs the generator and the build inside a mount namespace (bubblewrap) in which W
appears at the path of the original private environment. A compiler can embed the absolute path
of what it compiles; when it does, a tree at another path cannot give the same bytes, and that
would say nothing about reproducibility. The first run should be WITHOUT this flag: if the
binaries match at a different path, they are path-independent and this flag is not needed.

--candidate is another use of the same pristine tree, and NOT a rebuild of the milestone: the
same commit, the same modules and the same configuration, built against the current SDK (the
eleven-patch build, given with --sdk and identified by its recorded patch set). It produces the
executable the validation trials of LOT-05B run, away from the milestone and from the tree the
milestone was built in. The generated code is still compared with the milestone's fingerprints,
because the generator is expected to be unchanged; the binaries are reported and NOT compared as
mismatches, because a build against another SDK is not expected to give the same bytes. A
candidate run says nothing about the reproducibility of the milestone.

Exit 0 when every step requested succeeded and, for compare, everything matched; 1 when
something did not match or a step failed; 2 when the run could not be carried out.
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
        self.mismatches = []     # things that did not match (exit 1)
        self.not_done = []       # things this run did not do, said out loud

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
        self.sdk = Path(os.path.realpath(self.args.sdk or self.manifest["sdk_dir"]))
        if self.sdk.parts[-3:] == ("lib", "cmake", "rexglue"):
            self.sdk = self.sdk.parents[2]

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
        if state["milestone"] != str(self.milestone):
            raise Stop("this work folder was prepared from another milestone")
        prepared_as_candidate = bool(state.get("candidate"))
        if self.args.candidate and not prepared_as_candidate:
            raise Stop("this work folder was prepared as a rebuild of the milestone, not as a "
                       "candidate; a tree keeps the purpose it was made for")
        self.candidate = prepared_as_candidate
        return state

    # ---- commands
    def command(self, argv, cwd, log_name, same_path=False):
        """Runs argv in cwd (a path under the work folder); returns its exit code."""
        cwd = Path(cwd)
        if same_path:
            original = Path(self.state()["original_root"])
            inner_cwd = original / cwd.relative_to(self.work)
            argv = [self.args.bwrap, "--dev-bind", "/", "/", "--bind", str(self.work),
                    str(original), "--chdir", str(inner_cwd), "--"] + [
                        str(original / Path(a).relative_to(self.work))
                        if isinstance(a, Path) and self.work in a.parents else str(a)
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
        self.say()

    # ---- step: prepare
    def step_prepare(self):
        m = self.manifest
        self.say("## The pristine tree")
        if self.work.exists():
            raise Stop(f"{self.work} already exists; a pristine tree is made, never reused")
        original_pc = self.old_cache.get("CMAKE_HOME_DIRECTORY")
        original_root = self.args.original_root or (
            str(Path(original_pc).parents[1]) if original_pc else None)
        if self.args.same_path:
            if not original_root:
                raise Stop("--same-path needs the original private root: give --original-root")
            if original_pc and Path(original_pc) != Path(original_root) / TREE / "pc":
                raise Stop(f"the milestone was configured from {original_pc}, which is not "
                           f"{TREE}/pc under {original_root}")
            if not shutil.which(self.args.bwrap) and not os.path.isfile(self.args.bwrap):
                raise Stop(f"--same-path needs bubblewrap, and '{self.args.bwrap}' was not found")

        self.work.mkdir(parents=True)
        tree = self.tree
        for folder in ("pc/fixes", "config", "logs"):
            (tree / folder).mkdir(parents=True)

        # The repository, exported at the milestone's commit: nothing uncommitted can come along.
        export = self.work / "repo"
        export.mkdir()
        archive = subprocess.Popen(["git", "-C", str(self.repo), "archive", m["commit"]],
                                   stdout=subprocess.PIPE)
        untar = subprocess.run(["tar", "-x", "-C", str(export)], stdin=archive.stdout)
        if archive.wait() != 0 or untar.returncode != 0:
            raise Stop("the export of the milestone's commit failed")
        self.ok(f"exported commit {m['commit'][:12]} to {export}")

        # The links of docs/BUILDING_LINUX.md section 3, relative so they hold at any path.
        for link, target in (("VERSION", "../repo/VERSION"),
                             ("pc/CMakeLists.txt", "../../repo/pc/CMakeLists.txt"),
                             ("pc/CMakePresets.json", "../../repo/pc/CMakePresets.json"),
                             ("pc/src", "../../repo/pc/src"),
                             ("pc/res", "../../repo/pc/res"),
                             ("pc/config", "../config"),
                             ("pc/generated", "../generated")):
            os.symlink(target, tree / link)
        for link in ("VERSION", "pc/CMakeLists.txt", "pc/CMakePresets.json", "pc/src", "pc/res"):
            if not (tree / link).exists():
                raise Stop(f"{link} does not exist in commit {m['commit'][:12]}")

        # The configuration, copied OUT of the milestone and verified after the copy.
        copied = 0
        for rel, expected in sorted(m["configuration"].items()):
            if rel in RUNTIME_ONLY:
                continue
            if rel == "fifawc10_manifest.toml":
                target = tree / "pc" / rel                 # a real file, never a link
            elif rel.startswith("fixes/"):
                target = tree / "pc" / rel
            else:
                target = tree / "config" / rel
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
            code = self.command([sys.executable, export / "tools" / "stage_edition.py",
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
                         "same_path": bool(self.args.same_path),
                         "original_root": original_root,
                         "modules_from": "image" if self.args.image else "folder"})
        self.say()

    # ---- step: generate
    def step_generate(self):
        state = self.need_state("generate", "prepare")
        self.say("## Generation, in a tree that holds no generated code")
        generated = self.tree / "generated"
        if generated.exists():
            raise Stop(f"{generated} already exists: a second run in the same tree would measure "
                       "incremental stability, which is another question")
        code = self.command([Path(state["sdk"]) / "bin" / "rexglue", "codegen", "--log-level=debug",
                             "--log-file=../logs/codegen.log", "fifawc10_manifest.toml"],
                            self.tree / "pc", "codegen.stdout.log", same_path=state["same_path"])
        if code != 0 or not generated.is_dir():
            raise Stop("the generator failed; see the logs. Nothing was built")
        state["done"].append("generate")
        self.save_state(state)
        self.say()

    # ---- step: build
    def step_build(self):
        state = self.need_state("build", "generate")
        self.say("## Build, in a tree that holds no build")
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
                        same_path=state["same_path"]) != 0:
            raise Stop("the configuration failed; see the log")
        if self.command([self.args.cmake, "--build", build, "--parallel", str(self.args.jobs)],
                        self.tree, "cmake-build.log", same_path=state["same_path"]) != 0:
            raise Stop("the build failed; see the log")
        state["done"].append("build")
        self.save_state(state)
        self.say()

    # ---- step: compare
    def step_compare(self):
        state = self.need_state("compare", "build")
        m = self.manifest
        self.say("## Outputs, against the manifest")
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
            self.bad(f"{name}: sha256 {got[:16]}…, recorded {m['binaries'][name][:16]}…; sizes "
                     f"{diff['sizes'][0]} (milestone) and {diff['sizes'][1]} (rebuilt); "
                     f"{diff['bytes']}{'+' if diff['truncated'] else ''} bytes differ in "
                     f"{diff['runs']} run(s); by section of the milestone's file: {sections}")
            if diff["sizes"][0] != diff["sizes"][1]:
                self.note(f"{name}: the two files are not the same size, so everything after the "
                          "first inserted byte is shifted and the per-section count above is "
                          "only an indication of where the difference starts")
            if original_root:
                embedded = count_occurrences(old_bin / name, original_root.encode())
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
        nix_store = shutil.which("nix-store")
        if nix_store and os.path.isdir(state["sdk"]):
            roots = subprocess.run([nix_store, "--query", "--roots", state["sdk"]],
                                   capture_output=True, text=True)
            kept = [line for line in roots.stdout.splitlines() if line.strip()]
            if roots.returncode != 0:
                self.skip("nix-store could not list the garbage-collector roots of the SDK")
            elif kept:
                self.ok(f"the SDK is held by {len(kept)} garbage-collector root(s)")
            else:
                self.note("NOTHING keeps the SDK from the garbage collector. The milestone's "
                          "binaries load it from the store; after a collection they would not "
                          "start until it is built again (same derivation, same path)")
        else:
            self.skip("no nix-store here: the garbage-collector roots of the SDK were not checked")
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
    ap.add_argument("--bwrap", default="bwrap", help=argparse.SUPPRESS)
    ap.add_argument("--references", default=str(check_sdk_variant.REFERENCES), help=argparse.SUPPRESS)
    ap.add_argument("--patches", default=str(check_sdk_variant.PATCHES), help=argparse.SUPPRESS)
    args = ap.parse_args(argv[1:])

    steps = [s for s in args.steps.split(",") if s]
    unknown = [s for s in steps if s not in STEPS]
    if unknown or not steps:
        ap.error(f"--steps takes a comma-separated subset of {', '.join(STEPS)}")
    if "prepare" in steps and "check" not in steps:
        steps.append("check")                         # a tree is never prepared from unchecked inputs
    steps = [s for s in STEPS if s in steps]          # always in order
    if "prepare" in steps and not (args.image or args.modules):
        ap.error("'prepare' needs --image or --modules")
    if args.candidate and args.same_path:
        ap.error("--candidate is not compared byte for byte, so --same-path has nothing to show")
    if args.candidate and "check" in steps and not args.sdk:
        ap.error("--candidate needs --sdk: the eleven-patch SDK to build against")

    run = Run(args)
    code = 0
    try:
        run.load()
        run.say(f"# {'Candidate build from the inputs' if args.candidate else 'Rebuild'} of "
                f"{run.milestone.name}")
        run.say(f"steps: {', '.join(steps)}")
        loose = writable_entries(run.milestone)
        if loose:
            run.note(f"{len(loose)} entr(ies) of the milestone are writable by this user; this "
                     "script does not write to it and does not change that either")
        before = seal(run.milestone)
        run.say(f"milestone sealed: {len(before)} entries, digest {seal_digest(before)[:16]}…")
        run.say()
        try:
            for step in steps:
                getattr(run, f"step_{step}")()
        finally:
            after = seal(run.milestone)
            changes = seal_differences(before, after)
            if changes:
                run.bad(f"THE MILESTONE CHANGED during this run ({len(changes)} entr(ies)): "
                        + "; ".join(changes[:10]))
            else:
                run.ok(f"the milestone is untouched: {len(after)} entries, digest "
                       f"{seal_digest(after)[:16]}…, as before the first step")
    except Stop as exc:
        run.say(f"STOPPED   {exc}")
        code = 2
    if run.not_done:
        run.say(f"{len(run.not_done)} thing(s) this run did NOT do are marked NOT DONE above")
    if run.mismatches and code == 0:
        code = 1
    run.say({0: "RESULT: everything requested was done and everything compared matched",
             1: f"RESULT: {len(run.mismatches)} mismatch(es)",
             2: "RESULT: the run could not be carried out"}[code])
    if run.work.is_dir() and (run.work / STATE).is_file():
        report = run.work / "REBUILD_REPORT.md"
        with open(report, "a", encoding="utf-8") as handle:
            handle.write("\n".join(run.lines) + "\n\n")
        print(f"report appended to {report} (private: it names private paths)")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
