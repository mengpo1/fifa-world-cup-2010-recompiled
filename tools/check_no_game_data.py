#!/usr/bin/env python3
"""Refuses to let anything from the player's own copy of the game into the repository.

The .gitignore already keeps disc images, XEX modules and the generated C++ out of the
way. This is the check that the ignore rules were not bypassed, so it looks at what git
actually tracks rather than at what is on disk. It reads nothing from outside the tree and
prints no path from outside it.

    python3 tools/check_no_game_data.py            # the tracked files
    python3 tools/check_no_game_data.py --staged   # what is about to be committed

Exit code 0 when clean, 1 when something is refused, 2 on a usage error.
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
# Paths that hold generated or built artefacts.
REFUSED_PATHS = (re.compile(r"(^|/)generated/"), re.compile(r"^out/"), re.compile(r"^rexglue-sdk/"))
# A tracked file this large is a binary nobody meant to commit. The icon is 100 KB.
MAX_BYTES = 2 * 1024 * 1024
ALLOWED = {"launcher/icon.ico"}


def tracked(staged):
    what = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"] if staged \
        else ["git", "ls-files"]
    out = subprocess.run(what, capture_output=True, text=True, check=True).stdout
    return [p for p in out.splitlines() if p]


def size_of(path, staged):
    ref = f":0:{path}" if staged else f"HEAD:{path}"
    r = subprocess.run(["git", "cat-file", "-s", ref], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return int(r.stdout.strip())


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--staged", action="store_true", help="check the index, not the whole tree")
    args = ap.parse_args(argv[1:])

    findings = []
    files = tracked(args.staged)
    for path in files:
        if path in ALLOWED:
            continue
        low = path.lower()
        if low.endswith(REFUSED_SUFFIXES):
            findings.append(f"{path}: a file of this kind comes from the game or from a build")
            continue
        if any(p.search(path) for p in REFUSED_PATHS):
            findings.append(f"{path}: generated or built, never committed")
            continue
        n = size_of(path, args.staged)
        if n is not None and n > MAX_BYTES:
            findings.append(f"{path}: {n} bytes, over the {MAX_BYTES} byte ceiling")

    if findings:
        print(f"REFUSED: {len(findings)} finding(s) among {len(files)} file(s)")
        for f in findings:
            print(f"  {f}")
        return 1
    print(f"OK: {len(files)} tracked file(s), nothing from the game and nothing built")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
