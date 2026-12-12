#!/usr/bin/env python3
"""Tests for tools/check_no_game_data.py.

Every rule gets a case that it refuses and a case that it accepts, because a guard that
never refuses anything passes every repository, and a guard that refuses everything is
just as useless. The last two cases build a throwaway git repository and run the real
script on it, so the plumbing is exercised and not only the rule table.

    python3 tools/test_check_no_game_data.py
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_no_game_data as guard  # noqa: E402

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "check_no_game_data.py"

failures = []


def expect(name, got, want):
    if got != want:
        failures.append(f"{name}: expected {want!r}, got {got!r}")


def refused(name, path, size=10, mode="100644"):
    why = guard.classify(path, size, mode)
    if why is None:
        failures.append(f"{name}: {path!r} was accepted and should have been refused")


def accepted(name, path, size=10, mode="100644"):
    why = guard.classify(path, size, mode)
    if why is not None:
        failures.append(f"{name}: {path!r} was refused ({why}) and should have been accepted")


# --- the suffix rule -----------------------------------------------------------------
for p in ("game.iso", "default.xex", "fifadllzf.XEX", "disc.dkey", "data.big", "a.elf",
          "lib.so", "lib.dylib", "x.a", "x.lib", "x.dll", "x.exe", "x.pdb", "x.obj"):
    refused("suffix", p)
for p in ("pc/src/main.cpp", "docs/ROADMAP.md", "flake.nix", "tools/disc.py",
          "launcher/MainWindow.xaml", "patches/rexglue-sdk/0001-build-usbcam-exports.patch"):
    accepted("suffix", p)

# --- the path rule -------------------------------------------------------------------
for p in ("pc/generated/default/x.cpp", "generated/x.h", "out/build/x", "rexglue-sdk/CMakeLists.txt",
          "result", "result-2", "tools/__pycache__/x.pyc"):
    refused("path", p)
for p in ("pc/res/fifawc10.rc.in", "resulting_notes.md", "outer/thing.md"):
    accepted("path", p)

# --- symlinks ------------------------------------------------------------------------
refused("symlink", "docs/somewhere", mode="120000")
accepted("regular file of the same name", "docs/somewhere", mode="100644")

# --- the size ceiling ----------------------------------------------------------------
refused("size", "docs/big.md", size=guard.MAX_BYTES + 1)
accepted("size", "docs/big.md", size=guard.MAX_BYTES)

# --- an unreadable size is refused, not skipped --------------------------------------
refused("unreadable size", "docs/ROADMAP.md", size=None)

# --- the allow list ------------------------------------------------------------------
accepted("allow list exempts the icon from the ceiling",
         "launcher/icon.ico", size=guard.MAX_BYTES + 1)
refused("the exemption is exact, not per extension",
        "launcher/other.ico", size=guard.MAX_BYTES + 1)

# --- end to end: a clean repository passes, a dirty one is refused -------------------
def run_in_repo(make):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "init", "-q", str(root)], check=True, env=env)
        make(root)
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", str(root), "-c", "commit.gpgsign=false",
                        "commit", "-q", "-m", "t"], check=True, env=env)
        r = subprocess.run([sys.executable, str(SCRIPT)], cwd=root,
                           capture_output=True, text=True, env=env)
        return r.returncode, r.stdout


def clean(root):
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text("hello\n")


def with_a_xex(root):
    clean(root)
    (root / "default.xex").write_bytes(b"\x00" * 16)


def with_a_symlink(root):
    clean(root)
    os.symlink("/nix/store/whatever", root / "result2")
    # named result2 so the path rule does not catch it first: the symlink rule must
    os.rename(root / "result2", root / "pointer")


code, out = run_in_repo(clean)
expect("a clean repository passes", code, 0)


def added_but_not_committed(root):
    """A file tracked in the index with no HEAD blob: its size must still be readable."""
    clean(root)
    # run_in_repo commits, so a second file is staged afterwards by the caller below.


with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "init", "-q", str(root)], check=True, env=env)
    clean(root)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(root), "-c", "commit.gpgsign=false", "commit", "-q",
                    "-m", "t"], check=True, env=env)
    (root / "docs" / "new.md").write_text("added, never committed\n")
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=env)
    r = subprocess.run([sys.executable, str(SCRIPT)], cwd=root, capture_output=True,
                       text=True, env=env)
    expect("a file added to the index but not committed is readable", r.returncode, 0)
    if "could not be read" in r.stdout:
        failures.append("a newly added file was refused for want of a size")
code, out = run_in_repo(with_a_xex)
expect("a tracked XEX is refused", code, 1)
if "default.xex" not in out:
    failures.append("the refusal does not name the file it refused")
code, out = run_in_repo(with_a_symlink)
expect("a tracked symlink is refused", code, 1)

# --- outside a repository, the error is reported, not mistaken for clean -------------
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([sys.executable, str(SCRIPT)], cwd=d, capture_output=True, text=True,
                       env=dict(os.environ, GIT_CEILING_DIRECTORIES=d))
    if r.returncode == 0:
        failures.append("outside a git repository the script reported success")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: every rule refuses what it must and accepts what it must")
