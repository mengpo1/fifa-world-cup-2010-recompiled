#!/usr/bin/env python3
"""Refuses to let anything from the player's own copy of the game into the repository.

The .gitignore already keeps disc images, XEX modules, build outputs and the generated C++
out of the way. This is the check that the ignore rules were not bypassed, so it looks at
what git actually tracks rather than at what is on disk. It reads nothing from outside the
tree and prints no path from outside it.

    python3 tools/check_no_game_data.py            # the tracked files
    python3 tools/check_no_game_data.py --staged   # what is about to be committed

A file whose size cannot be read is **refused**, not skipped: a check that cannot see a
file must not report that file as clean. Exit 0 when clean, 1 when something is refused,
2 on a usage or environment error.

tools/test_check_no_game_data.py exercises the rules, including that each one actually
bites and that a clean tree passes.
"""

import argparse
import re
import subprocess
import sys

# Extensions that only ever come from a copy of the game or from a build of it.
REFUSED_SUFFIXES = (
    ".iso", ".xex", ".xexp", ".dkey", ".big", ".bin", ".elf", ".self", ".sprx", ".prx",
    ".pdb", ".obj", ".exe", ".dll", ".so", ".dylib", ".a", ".lib",
)
# Paths that hold generated or built artefacts. `result` is the symlink `nix build` leaves.
REFUSED_PATHS = (
    re.compile(r"(^|/)generated/"),
    re.compile(r"^out/"),
    re.compile(r"^rexglue-sdk/"),
    re.compile(r"^result(-|$)"),
    re.compile(r"(^|/)__pycache__/"),
)
# A tracked file this large is a binary nobody meant to commit. The launcher icon is 100 KB.
MAX_BYTES = 2 * 1024 * 1024
ALLOWED = frozenset({"launcher/icon.ico"})


def classify(path, size, mode):
    """The reason `path` is refused, or None when it is acceptable.

    `size` is the file's size in bytes, or None when it could not be read. `mode` is the
    git mode string, so a symlink (120000) is refused whatever it points at.
    """
    if path in ALLOWED:
        return None
    if mode == "120000":
        return "a symlink; a tracked symlink can point outside the tree"
    low = path.lower()
    if low.endswith(REFUSED_SUFFIXES):
        return "a file of this kind comes from the game or from a build"
    for pattern in REFUSED_PATHS:
        if pattern.search(path):
            return "generated, built or a build result, never committed"
    if size is None:
        return "its size could not be read, so it cannot be reported as clean"
    if size > MAX_BYTES:
        return f"{size} bytes, over the {MAX_BYTES} byte ceiling"
    return None


def git(args):
    r = subprocess.run(["git"] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def entries(staged):
    """[(path, size, mode)] of the tracked or staged files, sizes read from the object store."""
    # Sizes always come from the index (`:0:`), never from HEAD: a file that is tracked but
    # not yet committed has no HEAD blob, and reading from HEAD made the check refuse every
    # newly added file for want of a size it was looking for in the wrong place.
    ref = ":0:"
    if staged:
        listing = git(["diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"])
    else:
        listing = git(["ls-files", "-z"])
    paths = [p for p in listing.split("\0") if p]
    out = []
    for path in paths:
        mode = None
        info = subprocess.run(["git", "ls-files", "--stage", "--", path],
                              capture_output=True, text=True)
        if info.returncode == 0 and info.stdout.strip():
            mode = info.stdout.split()[0]
        r = subprocess.run(["git", "cat-file", "-s", ref + path], capture_output=True, text=True)
        size = int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else None
        out.append((path, size, mode))
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--staged", action="store_true", help="check the index, not the whole tree")
    args = ap.parse_args(argv[1:])

    try:
        found = entries(args.staged)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 2

    findings = [(p, why) for p, size, mode in found
                if (why := classify(p, size, mode)) is not None]
    if findings:
        print(f"REFUSED: {len(findings)} finding(s) among {len(found)} file(s)")
        for path, why in findings:
            print(f"  {path}: {why}")
        return 1
    print(f"OK: {len(found)} tracked file(s), nothing from the game and nothing built")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
