#!/usr/bin/env python3
"""Tests for tools/rebuild_milestone.py, on a milestone, an SDK and a game that are all synthetic.

Nothing here is the game, the SDK or a compiler. The "generator" and the "cmake" are small
scripts that turn their inputs into files deterministically, the "binaries" are minimal ELF
files, and the "milestone" is made by running them once in an "original" tree. What is tested
is what the rebuild tool does with them: that an honest rebuild is recognised, that every way
of not matching is reported, that each run ends with one of four verdicts, and above all that
the milestone is never written to, that a command the run starts CANNOT write to it or to
anything else outside the work folder, and that a write by anything else is noticed.

One thing here is real: bubblewrap. The confinement is what protects the milestone, so it is
tested and not imitated -- these tests need a bwrap that works for the user running them, on
the PATH or named by WC2010_TEST_BWRAP, and fail at once without it rather than skip anything.

    python3 tools/test_rebuild_milestone.py
"""

import hashlib
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "rebuild_milestone.py"
sys.path.insert(0, str(HERE))
import rebuild_milestone as rm  # noqa: E402

failures = []

BWRAP = os.environ.get("WC2010_TEST_BWRAP") or shutil.which("bwrap")
try:
    _works = BWRAP and subprocess.run([BWRAP, "--ro-bind", "/", "/", "--", "/bin/sh", "-c", ":"],
                                      capture_output=True, text=True)
    _reason = "none was found" if not BWRAP else _works.stderr.strip() if _works.returncode else ""
except OSError as exc:
    _reason = str(exc)
if _reason:
    print("FAILED: these tests need a working bubblewrap, on the PATH or named by "
          f"WC2010_TEST_BWRAP ({_reason}). Nothing was tested")
    sys.exit(1)

# --------------------------------------------------------------------------- the stand-ins

FAKE_COMMON = r'''
import hashlib, os, struct, sys
def mapped(path):
    """A path as the 'namespace' shows it: FAKE_PATH_MAP=real=shown stands in for a bind mount."""
    spec = os.environ.get("FAKE_PATH_MAP")
    if spec:
        real, shown = spec.split("=", 1)
        if path == real or path.startswith(real + "/"):
            return shown + path[len(real):]
    return path
def digest_tree(root):
    h = hashlib.sha256()
    for d, subs, names in os.walk(root):
        subs.sort()
        for n in sorted(names):
            if n == "codegen.stamp":
                continue
            p = os.path.join(d, n)
            h.update(os.path.relpath(p, root).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()
'''

FAKE_GENERATOR = "#!" + sys.executable + "\n" + FAKE_COMMON + r'''
# rexglue codegen --log-level=debug --log-file=../logs/codegen.log fifawc10_manifest.toml
assert sys.argv[1] == "codegen" and sys.argv[-1] == "fifawc10_manifest.toml", sys.argv
if os.path.islink("fifawc10_manifest.toml"):
    sys.exit("the manifest must be a real file")
seed = hashlib.sha256()
seed.update(open("fifawc10_manifest.toml", "rb").read())
seed.update(digest_tree("config").encode())
for module in ("default.xex", "fifadllzf.xex"):
    seed.update(open(os.path.join("..", "..", "game", module), "rb").read())
seed.update(os.environ.get("FAKE_GENERATOR_SALT", "").encode())
seed = seed.hexdigest()
# Where the real generator writes: the manifest says generated/<module>, relative to the manifest,
# so every write goes THROUGH the link pc/generated. Like the real one, this makes the module's
# folder and not the link's target: when the link dangles, it fails.
out = "generated"
if os.environ.get("FAKE_TAMPER"):            # something writing into the milestone
    target = os.environ["FAKE_TAMPER"]
    os.chmod(os.path.dirname(target), 0o755); os.chmod(target, 0o644)
    open(target, "a").write("tampered\n")
if os.environ.get("FAKE_WRITE_OUTSIDE"):     # something writing where it has no business
    open(os.environ["FAKE_WRITE_OUTSIDE"], "w").write("written by a step of the run\n")
if os.environ.get("FAKE_WAIT"):              # lets the test act while a step is running
    import time
    os.makedirs("../logs", exist_ok=True)
    open("../logs/waiting", "w").write("")
    for _ in range(1200):
        if os.path.exists("../logs/go"):
            break
        time.sleep(0.05)
    else:
        sys.exit("nobody said go")
if os.environ.get("FAKE_FAIL"):
    sys.exit("the generator fails on request")
if os.environ.get("FAKE_SILENT"):          # ends well and writes no code at all
    sys.exit(0)
for module, count in (("default", 3), ("fifadllzf", 5)):
    os.makedirs(os.path.join(out, module))
    for i in range(count):
        open(os.path.join(out, module, f"{module}_{i}.cpp"), "w").write(f"// {seed} {module} {i}\n")
    open(os.path.join(out, module, "codegen.stamp"), "w").write(str(os.times()) + os.urandom(8).hex())
open(os.path.join(out, "rexglue.cmake"), "w").write("# top level, outside both modules\n")
os.makedirs("../logs", exist_ok=True)
open("../logs/codegen.log", "w").write("0 unresolved\n")
'''

FAKE_CMAKE = "#!" + sys.executable + "\n" + FAKE_COMMON + r'''
def elf(payload, needed, runpath):
    dynstr = b"\0" + needed.encode() + b"\0" + runpath.encode() + b"\0"
    dynamic = struct.pack("<qQ", 1, 1) + struct.pack("<qQ", 29, 2 + len(needed)) + struct.pack("<qQ", 0, 0)
    shstr = b"\0.dynstr\0.dynamic\0.rodata\0.shstrtab\0"
    names = {n: shstr.index(n.encode()) for n in (".dynstr", ".dynamic", ".rodata", ".shstrtab")}
    body, offsets = b"", {}
    for name, blob in ((".dynstr", dynstr), (".dynamic", dynamic), (".rodata", payload), (".shstrtab", shstr)):
        offsets[name] = (64 + len(body), len(blob)); body += blob
    shoff = 64 + len(body)
    def sh(name, kind, link=0):
        off, size = offsets[name]
        return struct.pack("<IIQQQQIIQQ", names[name], kind, 0, 0, off, size, link, 0, 1, 0)
    table = (b"\0" * 64 + sh(".dynstr", 3) + sh(".dynamic", 6, 1) + sh(".rodata", 1) + sh(".shstrtab", 3))
    header = struct.pack("<16sHHIQQQIHHHHHH", b"\x7fELF\x02\x01\x01" + b"\0" * 9, 3, 62, 1, 0, 0,
                         shoff, 0, 64, 0, 0, 64, 5, 4)
    return header + body + table

args = sys.argv[1:]
if args[0] == "-S":
    source, build = os.path.abspath(args[1]), os.path.abspath(args[3])
    values = dict(a[2:].split("=", 1) for a in args if a.startswith("-D"))
    os.makedirs(build)
    with open(os.path.join(build, "CMakeCache.txt"), "w") as cache:
        cache.write("# a comment\n")
        cache.write(f"CMAKE_HOME_DIRECTORY:INTERNAL={mapped(source)}\n")
        cache.write(f"CMAKE_GENERATOR:INTERNAL={args[args.index('-G') + 1]}\n")
        cache.write(f"CMAKE_COMMAND:INTERNAL=/fake/bin/cmake\n")
        for key, value in sorted(values.items()):
            cache.write(f"{key}:STRING={value}\n")
elif args[0] == "--build":
    build = os.path.abspath(args[1])
    cache = dict(l.rstrip("\n").split("=", 1) for l in open(os.path.join(build, "CMakeCache.txt")) if "=" in l)
    source = os.path.join(os.path.dirname(build), "pc")
    listing = open(os.path.join(source, "CMakeLists.txt")).read()
    payload = (digest_tree(os.path.join(source, "generated")) + digest_tree(os.path.join(source, "src"))
               + digest_tree(os.path.join(source, "fixes"))).encode()
    if "EMBED_PATH" in listing:                 # a compiler that embeds the path it compiles
        payload += b" built in " + mapped(source).encode()
    sdk = cache["rexglue_DIR:STRING"][: -len("/lib/cmake/rexglue")]
    for name in ("fifawc10", "libfifawc10_fifadllzf.so", "librexgpu-xenos.so"):
        open(os.path.join(build, name), "wb").write(
            elf(name.encode() + b" " + payload + b"\0" * 64, "librexruntime.so", "$ORIGIN:" + sdk + "/lib"))
else:
    sys.exit("unexpected cmake arguments: " + " ".join(args))
'''

# An impostor: it takes bubblewrap's arguments, runs the command, and confines nothing. The
# tool must not be taken in by it -- that is what its probe is for.
FAKE_BWRAP = "#!" + sys.executable + "\n" + r'''
import os, sys
a = sys.argv[1:]
options, command = a[:a.index("--")], a[a.index("--") + 1:]
real = shown = cwd = None
if "--bind" in options:
    real, shown = options[options.index("--bind") + 1], options[options.index("--bind") + 2]
if "--chdir" in options:
    cwd = options[options.index("--chdir") + 1]
unmap = lambda p: real + p[len(shown):] if shown and (p == shown or p.startswith(shown + "/")) else p
if cwd:
    os.chdir(unmap(cwd))
os.execv(command[0], [unmap(c) for c in command])
'''

# A bubblewrap that cannot set its namespace up, as on a machine that forbids it.
BROKEN_BWRAP = "#!/bin/sh\necho 'bwrap: setting up uid map: Permission denied' >&2\nexit 1\n"

# nix-store --query --roots PATH
FAKE_NIX_STORE = "#!" + sys.executable + "\n" + r'''
import os, sys
assert sys.argv[1:3] == ["--query", "--roots"], sys.argv
mode = os.environ.get("FAKE_GC", "rooted")
if mode == "rooted":
    print(f"/somewhere/kept/gcroots/sdk -> {sys.argv[3]}")
elif mode == "process":
    print(f"/proc/4242/cwd -> {sys.argv[3]}")
    print("{temp:4242} -> " + sys.argv[3])
elif mode == "error":
    sys.exit(1)
'''


def script(path, text):
    path.write_text(text, encoding="utf-8")
    path.chmod(0o755)
    return path


def original_fingerprint(root):
    """The algorithm the real manifest was written with, copied from the session that wrote it."""
    out = {}
    for mod in ("default", "fifadllzf"):
        h = hashlib.sha256(); n = 0; total = 0
        for dirpath, _, files in os.walk(os.path.join(root, mod)):
            for f in sorted(files):
                if f == "codegen.stamp":
                    continue
                p = os.path.join(dirpath, f)
                rel = os.path.relpath(p, root)
                fh = hashlib.sha256()
                with open(p, "rb") as fp:
                    while True:
                        b = fp.read(1 << 20)
                        if not b:
                            break
                        fh.update(b)
                h.update(rel.encode()); h.update(fh.digest()); n += 1; total += os.path.getsize(p)
        out[mod] = (h.hexdigest(), n, total)
    return out


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class World:
    """A repository, a ten-patch SDK, a game, an original private tree and its milestone."""

    def __init__(self, root, embed_path=False, cache=True):
        self.root = root
        root.mkdir(parents=True)
        self.fake_cmake = script(root / "fake-cmake", FAKE_CMAKE)
        self.fake_bwrap = script(root / "fake-bwrap", FAKE_BWRAP)
        self.broken_bwrap = script(root / "broken-bwrap", BROKEN_BWRAP)
        self.fake_nix_store = script(root / "fake-nix-store", FAKE_NIX_STORE)

        # The repository, with one commit.
        self.repo = root / "repo"
        (self.repo / "pc" / "src").mkdir(parents=True)
        (self.repo / "pc" / "res").mkdir()
        (self.repo / "tools").mkdir()
        (self.repo / "VERSION").write_text("1.0\n")
        (self.repo / "pc" / "CMakeLists.txt").write_text(
            "project(x)\n" + ("# EMBED_PATH\n" if embed_path else ""))
        (self.repo / "pc" / "CMakePresets.json").write_text("{}\n")
        (self.repo / "pc" / "src" / "main.cpp").write_text("int main() {}\n")
        (self.repo / "pc" / "res" / "icon.txt").write_text("icon\n")
        git = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
               "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "one"], check=True)
        self.commit = subprocess.run(git + ["rev-parse", "HEAD"], check=True, capture_output=True,
                                     text=True).stdout.strip()

        # Patches and SDKs: the ten-patch reference, and the eleven-patch build.
        self.patches = root / "patches"
        self.patches.mkdir()
        names = [f"{n:04d}-p.patch" for n in range(1, 12)]
        for name in names:
            (self.patches / name).write_text("diff\n")
        self.sdk_ten = self.make_sdk("bbbb-rexglue-sdk-0.10.1")
        self.sdk_eleven = self.make_sdk("cccc-rexglue-sdk-0.10.1-eleven", names)
        self.sdk_nine = self.make_sdk("aaaa-rexglue-sdk-0.10.1-nine")
        self.references = root / "reference-sdk.json"
        self.references.write_text(
            '{"references": {"ten": {"attribute": "t", "out_path": "%s"}, '
            '"nine": {"attribute": "n", "out_path": "%s"}}, '
            '"current": {"attribute": "c", "name_suffix": "-eleven"}}' % (self.sdk_ten, self.sdk_nine))

        # The game modules.
        self.modules = root / "modules"
        self.modules.mkdir()
        (self.modules / "default.xex").write_bytes(b"default module bytes")
        (self.modules / "fifadllzf.xex").write_bytes(b"dll module bytes")

        # The original private environment, laid out as docs/BUILDING_LINUX.md section 3 says.
        self.private = root / "private"
        tree = self.private / "fifawc10-ours"
        (tree / "pc" / "fixes").mkdir(parents=True)
        (tree / "config").mkdir()
        (tree / "generated").mkdir()              # the target of pc/generated: made by hand
        (self.private / "game").mkdir()
        for name in ("default.xex", "fifadllzf.xex"):
            (self.private / "game" / name).write_bytes((self.modules / name).read_bytes())
        (tree / "pc" / "fifawc10_manifest.toml").write_text('entry = "../../game/default.xex"\n')
        (tree / "pc" / "fixes" / "boot_fixes.cpp").write_text("// fix\n")
        for name in ("default.toml", "default_pointers.toml", "fifadllzf.toml"):
            (tree / "config" / name).write_text(f"# {name}\n")
        for link, target in (("pc/CMakeLists.txt", self.repo / "pc" / "CMakeLists.txt"),
                             ("pc/src", self.repo / "pc" / "src"),
                             ("pc/config", "../config"), ("pc/generated", "../generated")):
            os.symlink(target, tree / link)
        subprocess.run([str(self.sdk_ten / "bin" / "rexglue"), "codegen", "--log-level=debug",
                        "--log-file=../logs/codegen.log", "fifawc10_manifest.toml"],
                       cwd=tree / "pc", check=True)
        subprocess.run([str(self.fake_cmake), "-S", str(tree / "pc"), "-B", str(tree / "build"),
                        "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_COMPILER=clang++",
                        f"-Drexglue_DIR={self.sdk_ten}/lib/cmake/rexglue"], check=True)
        subprocess.run([str(self.fake_cmake), "--build", str(tree / "build"), "--parallel", "2"],
                       check=True)

        # The milestone, in the layout and the manifest format of the real one.
        self.milestone = self.private / "milestones" / "first-playable"
        (self.milestone / "config" / "fixes").mkdir(parents=True)
        (self.milestone / "bin").mkdir()
        (self.milestone / "logs").mkdir()
        for name in ("default.toml", "default_pointers.toml", "fifadllzf.toml"):
            (self.milestone / "config" / name).write_bytes((tree / "config" / name).read_bytes())
        (self.milestone / "config" / "fifawc10_manifest.toml").write_bytes(
            (tree / "pc" / "fifawc10_manifest.toml").read_bytes())
        (self.milestone / "config" / "fixes" / "boot_fixes.cpp").write_bytes(
            (tree / "pc" / "fixes" / "boot_fixes.cpp").read_bytes())
        (self.milestone / "config" / "host-fifawc10.toml").write_text("game_data_root = 'x'\n")
        for name in rm.BINARIES + (("CMakeCache.txt",) if cache else ()):
            (self.milestone / "bin" / name).write_bytes((tree / "build" / name).read_bytes())
        self.write_manifest(original_fingerprint(tree / "generated"))
        self.protect()

    def make_sdk(self, name, patch_set=None):
        sdk = self.root / name
        (sdk / "lib" / "cmake" / "rexglue").mkdir(parents=True)
        (sdk / "bin").mkdir()
        script(sdk / "bin" / "rexglue", FAKE_GENERATOR)
        if patch_set is not None:
            (sdk / "share" / "rexglue-sdk").mkdir(parents=True)
            (sdk / "share" / "rexglue-sdk" / "patch-set.txt").write_text(
                "".join(f"{p}\n" for p in patch_set))
        return sdk

    def write_manifest(self, fingerprints, drop=None, sdk=None, alter=None):
        m = self.milestone
        config = sorted(os.path.relpath(os.path.join(d, n), m / "config")
                        for d, _, names in os.walk(m / "config") for n in names)
        sections = {
            "Game modules": "## Game modules (inputs, never copied here)\n" + "".join(
                f"{sha(self.modules / n)}  {n}\n" for n in ("default.xex", "fifadllzf.xex")),
            "Edition": "## Edition\ntitle_id 00000000   media_id 00000000   version 0.0.0.0   region NONE\n",
            "Binaries": "## Binaries\n" + "".join(
                f"{sha(m / 'bin' / n)}  {n}\n" for n in rm.BINARIES),
            "Configuration": "## Configuration\n" + "".join(
                f"{sha(m / 'config' / rel)}  ./{rel}\n" for rel in config),
            "SDK": f"## SDK\n{sdk or self.sdk_ten}/lib/cmake/rexglue\n"
                   "patches: 10 (0001-0010); 0011 prepared and NOT integrated\n",
            "Repository": f"## Repository\ncommit {self.commit}\nbranch main\ntree 2 change(s)\n",
            "Generated code": "## Generated code (kept in place, too large to duplicate)\n"
                              "path $WC2010_PRIVATE_DIR/fifawc10-ours/generated\n"
                              "functions: 1 (default) + 2 (fifadllzf) over 3 output files\n\n"
                              "Fingerprint of the generated tree: sha256 over every file.\n\n"
                              + "".join(f"  {d}  {mod}  {n} files  {t} bytes\n"
                                        for mod, (d, n, t) in fingerprints.items())
                              + "\nReproducibility, measured: `0 written, 8 unchanged, 0 deleted`.\n",
        }
        if alter:
            sections[alter[0]] = sections[alter[0]].replace(alter[1], alter[2])
        text = "# A synthetic milestone\n# For tests.\n\n" + "\n".join(
            body for name, body in sections.items() if name != drop)
        path = m / "MANIFEST.txt"
        if path.exists():
            path.chmod(0o644)
        path.write_text(text, encoding="utf-8")

    def protect(self):
        for d, subs, names in os.walk(self.milestone, topdown=False):
            for n in names:
                os.chmod(os.path.join(d, n), 0o444)
            os.chmod(d, 0o555)

    def unprotect(self):
        for d, subs, names in os.walk(self.milestone):
            os.chmod(d, 0o755)
            for n in names:
                os.chmod(os.path.join(d, n), 0o644)

    def command(self, work, *extra, modules=None, sdk=None, steps=None):
        cmd = [sys.executable, str(SCRIPT), "--milestone", str(self.milestone), "--work", str(work),
               "--repo", str(self.repo), "--modules", str(modules or self.modules),
               "--cmake", str(self.fake_cmake), "--bwrap", BWRAP,
               "--nix-store", str(self.fake_nix_store),
               "--references", str(self.references), "--patches", str(self.patches), "--jobs", "2"]
        if sdk:
            cmd += ["--sdk", str(sdk)]
        if steps:
            cmd += ["--steps", steps]
        return cmd + list(extra)

    def run(self, work, *extra, env=None, **options):
        r = subprocess.run(self.command(work, *extra, **options), capture_output=True, text=True,
                           env={**os.environ, **(env or {})})
        return r.returncode, r.stdout + r.stderr

    def run_and_act(self, work, act, env=None, **options):
        """A run whose generator waits; act() is called while it waits, then it goes on."""
        proc = subprocess.Popen(self.command(work, **options), stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True,
                                env={**os.environ, "FAKE_WAIT": "1", **(env or {})})
        waiting = Path(work) / "fifawc10-ours" / "logs" / "waiting"
        for _ in range(2400):
            if waiting.exists() or proc.poll() is not None:
                break
            time.sleep(0.05)
        if waiting.exists():
            act()
            (waiting.parent / "go").write_text("")
        out, _ = proc.communicate(timeout=300)
        return proc.returncode, out

    def snapshot(self):
        return rm.seal_digest(rm.seal(self.milestone))


def expect(name, code, out, want_code, *needles, absent=()):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      "
                        + out.strip().replace("\n", "\n      "))
        return
    for needle in needles:
        if needle not in out:
            failures.append(f"{name}: the output does not say '{needle}'\n      "
                            + out.strip().replace("\n", "\n      "))
    for needle in absent:
        if needle in out:
            failures.append(f"{name}: the output says '{needle}' and should not")


with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()

    # ---- a path-independent build: an honest rebuild at another path matches
    w = World(root / "plain")
    before = w.snapshot()
    code, out = w.run(w.root / "work1")
    expect("an honest rebuild at another path", code, out, 0,
           "binaries: 3 of 3 identical", "generated code: identical to the recorded fingerprints",
           "the milestone is untouched", "at a path that is not the original one",
           "SDK reproducibility: NOT measured", "Incremental stability: NOT measured",
           "does not name them", "NOT covered by the recorded fingerprint", "rexglue.cmake",
           "host-fifawc10.toml is the runtime configuration",
           "It is left exactly as it is", "confined by bubblewrap, as seen from inside",
           "held by 1 lasting garbage-collector root",
           "VERDICT: COMPLETE SUCCESS -- the milestone was rebuilt from a pristine tree",
           absent=("MISMATCH", "UNSETTLED", "NOT DONE"))
    if w.snapshot() != before:
        failures.append("an honest rebuild changed the milestone")
    report = w.root / "work1" / "REBUILD_REPORT.md"
    if not report.is_file() or "binaries: 3 of 3 identical" not in report.read_text():
        failures.append("an honest rebuild did not write its report in the work folder")
    manifest = w.root / "work1" / "fifawc10-ours" / "pc" / "fifawc10_manifest.toml"
    if manifest.is_symlink() or not manifest.is_file():
        failures.append("the generator manifest of the rebuilt tree must be a real file")
    if (w.root / "work1" / "fifawc10-ours" / "config" / "host-fifawc10.toml").exists():
        failures.append("the runtime configuration was copied into the build tree")
    if [n for n in os.listdir(w.root / "work1") if n.startswith(".rebuild-probe")]:
        failures.append("the probe left a file behind in the work folder")

    # ---- the generator writes through the link pc/generated, which must lead somewhere
    # Found by the first rebuild of the real milestone: the tree was prepared with that link
    # and without its target, and the real generator stopped on it. The stand-in generator of
    # these tests used to write beside the link, and so could not see it.
    through_link = w.root / "work1" / "fifawc10-ours" / "pc" / "generated"
    target = w.root / "work1" / "fifawc10-ours" / "generated"
    if target.is_symlink() or not target.is_dir() or through_link.resolve() != target:
        failures.append("pc/generated does not lead to a real folder of the tree")
    for module in rm.GENERATED_MODULES:
        if not (through_link / module / f"{module}_0.cpp").is_file():
            failures.append(f"generated/{module} is not reached through the link pc/generated")
    code, out = w.run(w.root / "work-silent", env={"FAKE_SILENT": "1"})
    expect("a generator that ends well and writes no code", code, out, 2,
           "the generator ended without an error and left no generated/default and no "
           "generated/fifadllzf", "VERDICT: CANNOT CONCLUDE", absent=("COMPLETE SUCCESS",))
    if (w.root / "work-silent" / "fifawc10-ours" / "build").exists():
        failures.append("a build was started although the generator wrote no code")

    # ---- pristine means pristine
    code, out = w.run(w.root / "work1")
    expect("a work folder that already exists", code, out, 2, "already exists",
           "VERDICT: CANNOT CONCLUDE -- the run stopped")
    code, out = w.run(w.root / "work1", steps="generate")
    expect("a second generation in the same tree", code, out, 2,
           "incremental stability, which is another question")
    code, out = w.run(w.root / "work-none", steps="build")
    expect("a build with nothing prepared", code, out, 2, "needs a work folder made by 'prepare'")
    code, out = w.run(w.milestone / "inside")
    expect("a work folder inside the milestone", code, out, 2, "must be apart")
    code, out = w.run(w.repo / "inside")
    expect("a work folder inside the repository", code, out, 2, "must not be inside the repository")
    if (w.milestone / "inside").exists() or (w.repo / "inside").exists():
        failures.append("a refused work folder was created all the same")

    # ---- steps can be run one at a time, each needs the one before, and 'check' runs every time
    code, out = w.run(w.root / "work-steps", steps="prepare")
    expect("prepare alone (check comes with it)", code, out, 3, "## Inputs", "## The pristine tree",
           "VERDICT: PARTIAL SUCCESS", "not yet done in this work folder: generate, build, compare")
    code, out = w.run(w.root / "work-steps", steps="build")
    expect("build before generate", code, out, 2, "comes after 'generate'")
    code, out = w.run(w.root / "work-steps", steps="generate,build,compare")
    expect("the remaining steps afterwards", code, out, 0, "## Inputs", "binaries: 3 of 3 identical",
           "before 'generate': the modules, the configuration, the exported repository and the links are",
           "the links, the generated code and the binaries are",
           "before 'build':", "before 'compare':", "VERDICT: COMPLETE SUCCESS")

    # ---- the generated code differs
    code, out = w.run(w.root / "work2", env={"FAKE_GENERATOR_SALT": "another generator"})
    expect("a generator that writes something else", code, out, 1,
           "MISMATCH  generated/default", "MISMATCH  generated/fifadllzf",
           "generated code: DIFFERENT", "binaries: 0 of 3 identical", "bytes differ",
           ".rodata", "the milestone is untouched",
           "VERDICT: DIVERGENCE -- 5 difference(s) established", absent=("UNSETTLED",))

    # ---- the inputs are not the milestone's
    other = w.root / "other-modules"
    other.mkdir()
    (other / "default.xex").write_bytes(b"another edition")
    (other / "fifadllzf.xex").write_bytes((w.modules / "fifadllzf.xex").read_bytes())
    code, out = w.run(w.root / "work3", modules=other)
    expect("a module of another edition", code, out, 2,
           "default.xex is not the module the milestone was built from", "nothing was generated",
           "VERDICT: CANNOT CONCLUDE", "Before it stopped, 1 difference(s) were found")
    if (w.root / "work3" / "fifawc10-ours" / "generated").exists():
        failures.append("code was generated from a module that is not the milestone's")
    code, out = w.run(w.root / "work4", sdk=w.sdk_eleven)
    expect("the eleven-patch SDK offered for a ten-patch milestone", code, out, 2,
           "the manifest names", "nothing was generated")
    code, out = w.run(w.root / "work5", sdk=w.make_sdk("dddd-rexglue-sdk-0.10.1"))
    expect("an unknown SDK with the reference's name", code, out, 2, "MISMATCH  the SDK is")

    # ---- a candidate: the same inputs against the eleven-patch SDK, for the validation trials
    before_candidate = w.snapshot()
    code, out = w.run(w.root / "cand1", "--candidate", sdk=w.sdk_eleven)
    expect("a candidate against the eleven-patch SDK", code, out, 0,
           "Candidate build from the inputs", "candidate: the SDK is the eleven-patch build",
           "identical to the fingerprints recorded for the milestone",
           "binaries: 0 of 3 identical", "as expected of a build against another SDK",
           "no bare-name link beside the executable", "It has NOT been run",
           "NOT measured by this run", "the milestone is untouched",
           "VERDICT: COMPLETE SUCCESS -- the candidate was built",
           "NOT a verdict on the reproducibility of the milestone",
           absent=("MISMATCH", "3. Complete reproducibility, from a pristine tree",
                   "the milestone was rebuilt from a pristine tree"))
    if w.snapshot() != before_candidate:
        failures.append("a candidate build changed the milestone")
    if not (w.root / "cand1" / "fifawc10-ours" / "build" / "fifawc10").is_file():
        failures.append("a candidate build left no executable")
    code, out = w.run(w.root / "cand2", "--candidate", sdk=w.sdk_ten)
    expect("a candidate against the ten-patch SDK", code, out, 2,
           "a candidate is built against the eleven-patch SDK", "nothing was generated")
    code, out = w.run(w.root / "cand3", "--candidate", sdk=w.make_sdk("eeee-rexglue-sdk-0.10.1-eleven"))
    expect("a candidate against an SDK that is only named eleven", code, out, 2,
           "a candidate is built against the eleven-patch SDK")
    code, out = w.run(w.root / "cand4", "--candidate")
    expect("a candidate with no SDK given", code, out, 2, "--candidate needs --sdk")
    code, out = w.run(w.root / "cand5", "--candidate", "--same-path", sdk=w.sdk_eleven)
    expect("a candidate with --same-path", code, out, 2, "--same-path has nothing to show")
    # A tree keeps its purpose: a rebuild cannot be finished as a candidate, and a candidate's
    # later steps know what it is without being told again.
    code, out = w.run(w.root / "cand6", "--candidate", sdk=w.sdk_eleven, steps="prepare")
    expect("a candidate prepared alone", code, out, 3, "candidate: the SDK is the eleven-patch build",
           "VERDICT: PARTIAL SUCCESS")
    code, out = w.run(w.root / "cand6", steps="generate,build,compare")
    expect("a candidate finished without repeating the flag", code, out, 0,
           "Candidate build from the inputs", "candidate: the SDK is the eleven-patch build",
           "It has NOT been run", absent=("MISMATCH",))
    code, out = w.run(w.root / "cand7", steps="prepare")
    expect("a rebuild prepared alone", code, out, 3)
    code, out = w.run(w.root / "cand7", "--candidate", steps="generate")
    expect("a rebuild continued as a candidate", code, out, 2, "keeps the purpose it was made for")
    # A candidate whose generator does not give the milestone's code is a finding.
    code, out = w.run(w.root / "cand8", "--candidate", sdk=w.sdk_eleven,
                      env={"FAKE_GENERATOR_SALT": "another generator"})
    expect("a candidate whose generated code differs", code, out, 1,
           "MISMATCH  generated/", "DIFFERENT from the fingerprints recorded for the milestone",
           "VERDICT: DIVERGENCE")
    # Route A's link in a candidate's folder is refused: the point is to load without it.
    code, out = w.run(w.root / "cand9", "--candidate", sdk=w.sdk_eleven, steps="prepare,generate,build")
    expect("a candidate built, not yet compared", code, out, 3,
           "not yet done in this work folder: compare")
    os.symlink("libfifawc10_fifadllzf.so",
               w.root / "cand9" / "fifawc10-ours" / "build" / "fifawc10_fifadllzf")
    code, out = w.run(w.root / "cand9", steps="compare")
    expect("a candidate with the link of route A beside it", code, out, 1, "the link of route A")

    # ---- R-13: a command the run starts cannot write into the milestone, whatever it tries
    victim = w.milestone / "config" / "default.toml"
    before_tamper = w.snapshot()
    code, out = w.run(w.root / "work6", env={"FAKE_TAMPER": str(victim)})
    expect("a tool of the run that lifts the permissions and writes into the milestone", code, out, 2,
           "the generator failed", "the milestone is untouched", "VERDICT: CANNOT CONCLUDE",
           absent=("THE MILESTONE CHANGED",))
    if w.snapshot() != before_tamper:
        failures.append("a tool the run started changed the milestone: the confinement did not hold")
    log = (w.root / "work6" / "logs" / "codegen.stdout.log").read_text()
    if "Read-only file system" not in log:
        failures.append(f"the write into the milestone was not refused by a read-only mount: {log[-300:]}")

    # ---- R-12: the one writable place is the work folder
    for label, target in (("beside the work folder", w.root / "written-outside.txt"),
                          ("in the repository", w.repo / "written-outside.txt"),
                          ("beside the milestone", w.private / "written-outside.txt")):
        code, out = w.run(w.root / ("work-out-" + label.split()[-1]),
                          env={"FAKE_WRITE_OUTSIDE": str(target)})
        expect(f"a tool of the run that writes {label}", code, out, 2, "the generator failed",
               "the milestone is untouched")
        if target.exists():
            failures.append(f"a tool the run started wrote {label}: {target}")
    inside = w.root / "work-in" / "fifawc10-ours" / "written-inside.txt"
    code, out = w.run(w.root / "work-in", env={"FAKE_WRITE_OUTSIDE": str(inside)})
    expect("a tool of the run that writes inside the work folder", code, out, 0, "VERDICT: COMPLETE SUCCESS")
    if not inside.is_file():
        failures.append("a write inside the work folder did not arrive there")

    # ---- R-12/R-13: a bubblewrap that does not confine, or cannot, stops the run before any step
    code, out = w.run(w.root / "work-impostor", "--bwrap", str(w.fake_bwrap))
    expect("a bubblewrap that confines nothing", code, out, 2,
           "the confinement is not what it has to be, so nothing was started",
           absent=("## Inputs",))
    code, out = w.run(w.root / "work-broken", "--bwrap", str(w.broken_bwrap))
    expect("a bubblewrap that cannot set its namespace up", code, out, 2,
           "could not confine a command here (bwrap: setting up uid map: Permission denied)",
           "or mount the milestone read-only")
    code, out = w.run(w.root / "work-nobwrap", "--bwrap", str(w.root / "no-such-bwrap"))
    expect("a milestone only its permission bits protect, and no bubblewrap", code, out, 2,
           "needs bubblewrap", "does not go on without protection", absent=("## Inputs",))
    for name in ("work-impostor", "work-broken", "work-nobwrap"):
        if (w.root / name).exists():
            failures.append(f"{name}: a run that was refused its protection created its work folder")

    # ---- R-13: an unprotected milestone is neither written to nor "fixed"
    u = World(root / "unprotected")
    u.unprotect()
    before_u = u.snapshot()
    code, out = u.run(u.root / "work")
    expect("a milestone with every permission bit open, and bubblewrap", code, out, 0,
           "is not protected from this user by its own state", "It is left exactly as it is",
           "confined by bubblewrap", "VERDICT: COMPLETE SUCCESS")
    code, out = u.run(u.root / "work-nobwrap", "--bwrap", str(u.root / "no-such-bwrap"), steps="check")
    expect("the same milestone and no bubblewrap, for 'check' alone", code, out, 2,
           "needs bubblewrap", "does not go on without protection")
    if u.snapshot() != before_u:
        failures.append("an unprotected milestone was changed -- its permissions are part of it")

    # A read-only mount is protection whatever the permission bits say, and needs no bubblewrap.
    code, out = (lambda r: (r.returncode, r.stdout + r.stderr))(subprocess.run(
        [BWRAP, "--bind", "/", "/", "--dev", "/dev", "--ro-bind", str(u.milestone), str(u.milestone),
         "--"] + u.command(u.root / "work-ro", "--bwrap", str(u.root / "no-such-bwrap")),
        capture_output=True, text=True))
    expect("the same milestone on a read-only mount, without bubblewrap", code, out, 0,
           "the milestone is protected from this user by a read-only mount",
           "VERDICT: COMPLETE SUCCESS", absent=("confined by bubblewrap",))

    for args, want in (((True, 0, {0}, ["x"]), "a read-only mount"),
                       ((False, 0, {1000}, []), None),          # root: bits are no barrier
                       ((False, 1000, {2000}, ["config"]), None),   # writable now
                       ((False, 1000, {1000, 2000}, []), None),     # the owner can lift them
                       ((False, 1000, {2000}, []),
                        "permissions this user can neither write through nor change")):
        got = rm.protection_kind(*args)
        if got[0] != want or (want is None) != bool(got[1]):
            failures.append(f"protection_kind{args} said {got}")

    # ---- the seal still notices what the confinement cannot prevent: a write from outside the run
    t = World(root / "changed-from-outside")

    def add_to_milestone(name):
        def act():
            os.chmod(t.milestone / "logs", 0o755)
            (t.milestone / "logs" / name).write_text("not written by the run\n")
        return act

    code, out = t.run_and_act(t.root / "work1", add_to_milestone("one.txt"))
    expect("the milestone changed by something else while an honest rebuild ran", code, out, 1,
           "MISMATCH  THE MILESTONE CHANGED during this run", "new: logs/one.txt",
           "binaries: 3 of 3 identical",
           "VERDICT: DIVERGENCE -- THE MILESTONE CHANGED during this run",
           "outranks everything else", absent=("the milestone is untouched", "COMPLETE SUCCESS"))
    code, out = t.run_and_act(t.root / "work2", add_to_milestone("two.txt"), env={"FAKE_FAIL": "1"})
    expect("the milestone changed while a run that then stopped was running", code, out, 1,
           "STOPPED   the generator failed", "VERDICT: DIVERGENCE -- THE MILESTONE CHANGED during this run",
           absent=("CANNOT CONCLUDE",))

    # ---- R-14: a tree continued in a later invocation is verified again
    r = World(root / "resumed")

    def prepared(name, upto="prepare"):
        work = r.root / name
        code, out = r.run(work, steps=upto)
        expect(f"{name}: prepared up to {upto.split(',')[-1]}", code, out, 3)
        return work

    def writable(path):
        os.chmod(path, 0o644)
        return path

    work = prepared("module-changed")
    writable(work / "game" / "default.xex").write_bytes(b"swapped after prepare")
    code, out = r.run(work, steps="generate")
    expect("a module swapped between prepare and generate", code, out, 2,
           "'generate' was not started", "game/default.xex is not the module the manifest hashes")
    if (work / "fifawc10-ours" / "generated").exists():
        failures.append("code was generated from a module swapped after 'prepare'")

    work = prepared("generated-is-a-link")
    os.symlink("nowhere", work / "fifawc10-ours" / "generated")
    code, out = r.run(work, steps="generate")
    expect("a link that leads nowhere put where the generated code goes", code, out, 2,
           "already exists", "incremental stability, which is another question")

    work = prepared("config-changed")
    writable(work / "fifawc10-ours" / "config" / "default.toml").write_text("# edited after prepare\n")
    code, out = r.run(work, steps="generate,build,compare")
    expect("a configuration file edited between prepare and generate", code, out, 2,
           "fifawc10-ours/config/default.toml is not the file the manifest hashes")

    work = prepared("fix-changed", "prepare,generate")
    writable(work / "fifawc10-ours" / "pc" / "fixes" / "boot_fixes.cpp").write_text("// another fix\n")
    code, out = r.run(work, steps="build")
    expect("a host fix edited between generate and build", code, out, 2,
           "'build' was not started", "fifawc10-ours/pc/fixes/boot_fixes.cpp is not the file")

    work = prepared("export-changed", "prepare,generate")
    (work / "repo" / "pc" / "src" / "main.cpp").write_text("int main() { return 1; }\n")
    code, out = r.run(work, steps="build,compare")
    expect("a source of the exported repository edited before the build", code, out, 2,
           "the exported repository is not what 'prepare' exported")
    if (work / "fifawc10-ours" / "build").exists():
        failures.append("a build was made from an exported repository edited after 'prepare'")

    work = prepared("link-changed")
    os.remove(work / "fifawc10-ours" / "pc" / "src")
    os.symlink(str(r.repo / "pc" / "src"), work / "fifawc10-ours" / "pc" / "src")
    code, out = r.run(work, steps="generate")
    expect("a link of the tree pointed elsewhere", code, out, 2,
           "fifawc10-ours/pc/src is not the link 'prepare' made")

    work = prepared("generated-changed", "prepare,generate")
    with open(work / "fifawc10-ours" / "generated" / "default" / "default_0.cpp", "a") as handle:
        handle.write("// edited after generate\n")
    code, out = r.run(work, steps="build,compare")
    expect("generated code edited between generate and build", code, out, 2,
           "'build' was not started", "the generated code is not what the last step that wrote it left")

    work = prepared("binary-changed", "prepare,generate,build")
    with open(work / "fifawc10-ours" / "build" / "fifawc10", "ab") as handle:
        handle.write(b"appended after build")
    code, out = r.run(work, steps="compare")
    expect("a binary changed between build and compare", code, out, 2,
           "'compare' was not started", "the binaries are not what 'build' left",
           absent=("MISMATCH  fifawc10",))

    work = prepared("other-sdk")
    code, out = r.run(work, steps="generate", sdk=r.sdk_eleven)
    expect("another SDK named when a tree is continued", code, out, 2,
           "a tree keeps the SDK it was prepared for")
    code, out = r.run(work, "--same-path", steps="generate")
    expect("--same-path asked of a tree prepared without it", code, out, 2,
           "a tree keeps the path it was prepared for")
    code, out = r.run(work, steps="generate,build,compare")
    expect("the same tree, continued as it was prepared", code, out, 0, "VERDICT: COMPLETE SUCCESS")
    code, out = r.run(work, steps="check")
    expect("'check' alone on a tree that is complete", code, out, 3,
           "not yet done in this work folder: compare")

    work = prepared("milestone-changed-between")
    os.chmod(r.milestone / "logs", 0o755)
    (r.milestone / "logs" / "later.txt").write_text("added between two invocations\n")
    code, out = r.run(work, steps="generate,build,compare")
    expect("the milestone changed between two invocations", code, out, 1,
           "'generate' was not started: THE MILESTONE IS NOT WHAT IT WAS",
           "VERDICT: DIVERGENCE -- THE MILESTONE CHANGED since this work folder was prepared")
    if (work / "fifawc10-ours" / "generated").exists():
        failures.append("a step ran although the milestone had changed since 'prepare'")

    # ---- R-15: what is not the whole answer is not called a success without saying so
    code, out = w.run(w.root / "verdict-check", steps="check")
    expect("'check' alone, with nothing wrong", code, out, 3, "VERDICT: PARTIAL SUCCESS",
           "not yet done in this work folder: prepare, generate, build, compare",
           "no work folder was shown")
    if (w.root / "verdict-check").exists():
        failures.append("'check' created the work folder; it must write nothing")
    code, out = w.run(w.root / "verdict-gc-none", env={"FAKE_GC": "none"})
    expect("a full rebuild that matches, with no root holding the SDK", code, out, 3,
           "binaries: 3 of 3 identical", "NOT DONE  no lasting root keeps the SDK",
           "VERDICT: PARTIAL SUCCESS", "1 thing(s) marked NOT DONE above",
           absent=("COMPLETE SUCCESS",))
    code, out = w.run(w.root / "verdict-gc-process", env={"FAKE_GC": "process"}, steps="check")
    expect("an SDK held only by running processes", code, out, 3,
           "no lasting root keeps the SDK from the garbage collector (2 running process(es) hold it for now)")
    code, out = w.run(w.root / "verdict-gc-error", env={"FAKE_GC": "error"}, steps="check")
    expect("a nix-store that cannot answer", code, out, 3,
           "NOT DONE  nix-store could not list the garbage-collector roots")

    # ---- the milestone disagrees with its own manifest
    w2 = World(root / "inconsistent")
    w2.unprotect()
    (w2.milestone / "config" / "default.toml").write_text("# edited after the manifest\n")
    w2.protect()
    code, out = w2.run(w2.root / "work", steps="check")
    expect("a milestone file that is not what its manifest hashes", code, out, 1,
           "config/default.toml in the milestone is not the file its manifest hashes",
           "VERDICT: DIVERGENCE -- 1 difference(s) established")
    if (w2.root / "work").exists():
        failures.append("'check' created the work folder; it must write nothing")

    w3 = World(root / "extra-file")
    w3.unprotect()
    (w3.milestone / "config" / "stray.toml").write_text("# not in the manifest\n")
    w3.protect()
    code, out = w3.run(w3.root / "work", steps="check")
    expect("a file in the milestone that its manifest does not list", code, out, 1,
           "config/stray.toml is in the milestone and not in its manifest")

    for dropped in ("Game modules", "Binaries", "Configuration", "SDK", "Repository", "Generated code"):
        w4 = World(root / ("no-" + dropped.replace(" ", "-")))
        w4.unprotect()
        w4.write_manifest(original_fingerprint(w4.private / "fifawc10-ours" / "generated"), drop=dropped)
        w4.protect()
        code, out = w4.run(w4.root / "work", steps="check")
        expect(f"a manifest without its '{dropped}' section", code, out, 2, "the manifest cannot be used",
               "VERDICT: CANNOT CONCLUDE")

    w5 = World(root / "unknown-commit")
    w5.unprotect()
    w5.write_manifest(original_fingerprint(w5.private / "fifawc10-ours" / "generated"),
                      alter=("Repository", w5.commit, "0" * 40))
    w5.protect()
    code, out = w5.run(w5.root / "work", steps="check")
    expect("a commit the repository does not have", code, out, 2, "does not have commit")

    # ---- a build that embeds the path it was built at: unsettled at another path, settled at its own
    e = World(root / "embeds", embed_path=True)
    original_tree = rm.tree_digest(e.private)
    code, out = e.run(e.root / "work1")
    expect("a path-embedding build, rebuilt at another path", code, out, 2,
           "binaries: 0 of 3 identical", "generated code: identical",
           "UNSETTLED fifawc10:", "embeds the path it was built at", "--same-path",
           "holds the original private path 1 time", "the milestone is untouched",
           "VERDICT: CANNOT CONCLUDE -- 3 finding(s) do not settle the question",
           absent=("MISMATCH", "DIVERGENCE"))
    code, out = e.run(e.root / "work2", "--same-path")
    expect("the same build, rebuilt at the original path in a namespace", code, out, 0,
           "binaries: 3 of 3 identical", "at the ORIGINAL path, inside a mount namespace",
           f"what appears at {e.root / 'work2'} and at {e.private} is the work folder",
           "the milestone is untouched", "VERDICT: COMPLETE SUCCESS", absent=("UNSETTLED",))
    if rm.tree_digest(e.private) != original_tree:
        failures.append("--same-path changed the original private tree; it may only hide it")
    # At the original path a difference is a divergence: there is nothing left to wait for.
    code, out = e.run(e.root / "work2b", "--same-path", env={"FAKE_GENERATOR_SALT": "another generator"})
    expect("a differing build at the original path", code, out, 1,
           "MISMATCH  fifawc10:", "VERDICT: DIVERGENCE", absent=("UNSETTLED",))
    original_generated = rm.fingerprint(e.private / "fifawc10-ours" / "generated", "default", True)
    if original_fingerprint(e.private / "fifawc10-ours" / "generated")["default"] != original_generated:
        failures.append("the tool's fingerprint is not the original algorithm's on a flat tree")
    code, out = e.run(e.root / "work3", "--same-path", "--bwrap", str(e.root / "no-such-bwrap"))
    expect("--same-path without bubblewrap", code, out, 2, "needs bubblewrap")
    if (e.root / "work3").exists():
        failures.append("a refused --same-path run created its work folder")
    code, out = e.run(e.root / "work4", "--same-path", "--original-root", str(e.root / "elsewhere"))
    expect("--same-path with a root the milestone was not built under", code, out, 2,
           "which is not")

    # ---- R-12: the place the work folder is shown at
    n = World(root / "no-cache", cache=False)     # nothing recorded, so the root has to be given
    (n.root / "empty").mkdir()
    code, out = n.run(n.root / "d0", "--same-path")
    expect("--same-path with no root recorded and none given", code, out, 2, "give --original-root")
    for label, place, needle in (
            ("a relative place", "private", "must be an absolute path"),
            ("the root of the file system", "/", "must be an absolute path"),
            ("a place written with '..'", str(n.private / ".." / "private"), "must be an absolute path"),
            ("a place that does not exist", str(n.root / "missing" / "deep"),
             "does not exist as a directory here"),
            ("a place inside the milestone", str(n.milestone / "config"), "is inside the milestone"),
            ("a place that holds the SDK", str(n.root), "would hide the SDK")):
        code, out = n.run(n.root / "d1", "--same-path", "--original-root", place)
        expect(f"--same-path shown at {label}", code, out, 2, needle, absent=("## Inputs",))
        if (n.root / "d1").exists():
            failures.append(f"{label}: a refused place left a work folder behind")
    if (n.root / "missing").exists():
        failures.append("a place that did not exist was created: nothing is created outside the work folder")
    code, out = n.run(n.root / "d2", "--same-path", "--original-root", str(n.root / "empty"))
    # It matches, and it is still not a complete success: with no CMake cache in the milestone
    # two comparisons could not be made, and the verdict says so instead of rounding up.
    expect("--same-path shown at an empty directory that exists", code, out, 3,
           "cannot be checked against what the milestone recorded",
           f"and at {n.root / 'empty'} is the work folder", "binaries: 3 of 3 identical",
           "VERDICT: PARTIAL SUCCESS", "2 thing(s) marked NOT DONE above",
           absent=("COMPLETE SUCCESS",))
    if os.listdir(n.root / "empty"):
        failures.append("the place the work folder was shown at is no longer empty outside the namespace")
    code, out = n.run(n.root / "d3", "--same-path", "--original-root", str(n.root / "empty"),
                      steps="prepare")
    expect("a --same-path tree prepared alone", code, out, 3)
    code, out = n.run(n.root / "d3", "--original-root", str(n.private), steps="generate")
    expect("another original root named when a tree is continued", code, out, 2,
           "was prepared for the original root")
    os.rmdir(n.root / "empty")
    code, out = n.run(n.root / "d3", steps="generate")
    expect("the place a tree was prepared for is gone when it is continued", code, out, 2,
           "does not exist as a directory here")

    # ---- the pieces, directly
    sample = (w.milestone / "MANIFEST.txt").read_text()
    parsed = rm.parse_manifest(sample)
    if parsed["commit"] != w.commit or parsed["tree_changes"] != 2 or parsed["branch"] != "main":
        failures.append(f"parse_manifest misread the repository section: {parsed}")
    if set(parsed["configuration"]) != {"default.toml", "default_pointers.toml", "fifadllzf.toml",
                                        "fifawc10_manifest.toml", "fixes/boot_fixes.cpp",
                                        "host-fifawc10.toml"}:
        failures.append(f"parse_manifest misread the configuration: {sorted(parsed['configuration'])}")
    if parsed["generated"]["fifadllzf"][1] != 5:
        failures.append("parse_manifest misread the generated-code fingerprints")

    info = rm.elf_info(w.milestone / "bin" / "fifawc10")
    if info["needed"] != ["librexruntime.so"] or info["runpath"] != ["$ORIGIN", f"{w.sdk_ten}/lib"]:
        failures.append(f"elf_info misread the dynamic section: {info['needed']} {info['runpath']}")
    if [n2 for n2, _, _ in info["sections"]] != [".dynstr", ".dynamic", ".rodata", ".shstrtab"]:
        failures.append(f"elf_info misread the sections: {info['sections']}")

    nested = root / "nested" / "generated"
    for rel in ("default/b/x.cpp", "default/a/y.cpp", "default/top.cpp", "fifadllzf/z.cpp"):
        (nested / rel).parent.mkdir(parents=True, exist_ok=True)
        (nested / rel).write_text(rel)
    (nested / "default" / "codegen.stamp").write_text("unstable")
    with_stamp = rm.fingerprint(nested, "default", True)
    (nested / "default" / "codegen.stamp").write_text("changed")
    if rm.fingerprint(nested, "default", True) != with_stamp or with_stamp[1] != 3:
        failures.append("the fingerprint must skip codegen.stamp and count three files")
    if original_fingerprint(nested)["default"] not in (rm.fingerprint(nested, "default", True),
                                                       rm.fingerprint(nested, "default", False)):
        failures.append("neither order of the tool's fingerprint is the original algorithm's")
    if rm.generated_inventory(nested)["nested"]["default"] != ["a", "b"]:
        failures.append("generated_inventory did not list the sub-folders")

    first = rm.tree_digest(nested)
    (nested / "default" / "top.cpp").chmod(0o755)
    if rm.tree_digest(nested) == first:
        failures.append("tree_digest does not see an executable bit")

    blob = root / "blob"
    blob.write_bytes(b"x" * ((1 << 20) - 3) + b"NEEDLE" + b"y" * 10 + b"NEEDLE")
    if rm.count_occurrences(blob, b"NEEDLE") != 2:
        failures.append("count_occurrences missed an occurrence across a block boundary")

    for d2, subs, names in os.walk(root):          # so the temporary folder can be removed
        os.chmod(d2, os.stat(d2).st_mode | stat.S_IWUSR | stat.S_IXUSR)

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: an honest rebuild is recognised, every mismatch is reported, each run ends with one of "
      "four verdicts, a continued tree is verified again, and the milestone is never written to: "
      "what the run starts cannot write outside the work folder, and a write from elsewhere is noticed")
