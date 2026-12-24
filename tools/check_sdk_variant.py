#!/usr/bin/env python3
"""Says which patch set a built ReXGlue SDK carries, and refuses the wrong one.

There are three builds of the SDK and they must not be taken for one another:

  nine     the pin and patches 0001-0009: the comparison build for patch 0010
  ten      the pin and patches 0001-0010: the SDK the first playable match was built with,
           and the only one that milestone can be rebuilt with
  eleven   the pin and patches 0001-0011: the SDK the project builds with now

and, from LOT-05C, two builds of the A-candidate on top of the eleven-patch one (F-094):

  candidate-a-diag   eleven, then patches/rexglue-sdk-candidate-a/0101-0103: the diagnostics
  candidate-a        eleven, then patches/rexglue-sdk-candidate-a/0101-0106: the diagnostics
                     and the three back-ports

one build of the A-candidate plus one back-port kept outside its own patch list (LOT-05C-D):

  candidate-a-depth  candidate-a, then patches/rexglue-sdk-candidate-a-depth/0107: the float24
                     oDepth halving on Vulkan, back-ported from upstream aee7113c

one experimental build on top of the A-candidate, outside it (owner decision of 2026-12-13, F-097):

  experimental-edram candidate-a, then patches/rexglue-sdk-experimental/0201: an init-only GPU
                     setting whose default is the SDK's behaviour. Never used to build the port
                     without the owner's authorisation

and one build of the B-candidate, independent of all of them (F-095):

  candidate-b        upstream v0.14.0 as released, with no patch: its record is the one line
                     CANDIDATE_B_RECORD below, and it never lists a patch of this repository

and, from LOT-05C-C, one build of the C-candidate, independent of all of them:

  candidate-c        upstream v0.15.0 as released, with no patch: its record is the one line
                     CANDIDATE_C_RECORD below, and it never lists a patch of this repository

A store path does not say which one it is once it has gone through a `result` link or a shell
variable, and the unsuffixed name "rexglue-sdk-0.10.1" belongs to the ten-patch build only.
This script decides from evidence, never from the name:

    check_sdk_variant.py --sdk "$SDK" --expect ten

  * an SDK that carries share/rexglue-sdk/patch-set.txt is what that file lists. It is the
    current build only if the list is exactly patches/rexglue-sdk/*.patch of this repository,
    and a candidate only if it is that list followed by exactly the candidate's own patches.
  * an SDK without that file is a reference build only if its real path is one of the two
    recorded in nix/reference-sdk.json.
  * anything else is unknown, and unknown is refused whatever was expected.

--sdk takes the SDK folder, a link to it, or the lib/cmake/rexglue folder inside it (the
value of rexglue_DIR, which is what a milestone manifest records).

    check_sdk_variant.py --evaluate

evaluates the two reference attributes of the flake and compares their store paths with the
recorded ones, and checks that the default attribute is neither. It needs nix. Without nix it
exits 2: it does not report a check it could not make.

Exit 0 when the SDK is the expected one, 1 when it is not, 2 when the question cannot be
answered (unreadable folder, unreadable reference file, no nix).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REFERENCES = REPO / "nix" / "reference-sdk.json"
PATCHES = REPO / "patches" / "rexglue-sdk"
CANDIDATE_A_PATCHES = REPO / "patches" / "rexglue-sdk-candidate-a"
EXPERIMENTAL_PATCHES = REPO / "patches" / "rexglue-sdk-experimental"
DEPTH_PATCHES = REPO / "patches" / "rexglue-sdk-candidate-a-depth"
# The first three candidate patches are the diagnostics; the diagnostic variant carries only them.
CANDIDATE_A_DIAGNOSTICS = 3
# What nix/rexglue-sdk-candidate-b.nix writes into its own patch-set.txt.
CANDIDATE_B_RECORD = "upstream v0.14.0 54dc932a01b044847f022810a6abbb9d4f8ca4d4, no patch"
# What nix/rexglue-sdk-candidate-c.nix writes into its own patch-set.txt.
CANDIDATE_C_RECORD = "upstream v0.15.0 0a5135fadf3befbf7782a7417cef68c730c5b443, no patch"
VARIANTS = ("nine", "ten", "eleven", "candidate-a-diag", "candidate-a", "candidate-a-depth",
            "experimental-edram", "candidate-b", "candidate-c")
PATCH_SET = Path("share") / "rexglue-sdk" / "patch-set.txt"
CMAKE_DIR = Path("lib") / "cmake" / "rexglue"


class CannotTell(Exception):
    """The question cannot be answered; distinct from 'answered, and the answer is no'."""


def load_references(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        refs = {name: (entry["attribute"], entry["out_path"])
                for name, entry in data["references"].items()}
        current = (data["current"]["attribute"], data["current"]["name_suffix"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise CannotTell(f"the reference file could not be read: {path}: {exc}") from exc
    if set(refs) != {"nine", "ten"}:
        raise CannotTell(f"the reference file must name 'nine' and 'ten', it names {sorted(refs)}")
    return refs, current


def sdk_root(path):
    """The real SDK folder for `path`, which may be a link or the rexglue_DIR inside it."""
    real = Path(os.path.realpath(path))
    if not real.is_dir():
        raise CannotTell(f"not a folder: {path}")
    if real.parts[-3:] == CMAKE_DIR.parts:
        real = real.parents[2]
    if not (real / CMAKE_DIR).is_dir():
        raise CannotTell(f"not a ReXGlue SDK (no {CMAKE_DIR}): {real}")
    return real


def repository_patches(patches_dir):
    names = sorted(p.name for p in Path(patches_dir).glob("*.patch"))
    if not names:
        raise CannotTell(f"no *.patch in {patches_dir}")
    return names


def candidate_patches(candidate_dir):
    """The A-candidate's patches in order, or [] when the folder has none."""
    return sorted(p.name for p in Path(candidate_dir).glob("*.patch"))


def identify(root, refs, patches_dir, candidate_dir=CANDIDATE_A_PATCHES,
             experimental_dir=EXPERIMENTAL_PATCHES, depth_dir=DEPTH_PATCHES):
    """(variant, explanation). variant is one of VARIANTS, or None for unknown."""
    record = root / PATCH_SET
    if record.exists():
        try:
            listed = [line for line in record.read_text(encoding="utf-8").splitlines() if line]
        except (OSError, UnicodeDecodeError) as exc:
            raise CannotTell(f"{record} could not be read: {exc}") from exc
        if listed == [CANDIDATE_B_RECORD]:
            return "candidate-b", "it records upstream v0.14.0 with no patch, the B-candidate"
        if listed == [CANDIDATE_C_RECORD]:
            return "candidate-c", "it records upstream v0.15.0 with no patch, the C-candidate"
        wanted = repository_patches(patches_dir)
        if listed == wanted:
            return "eleven", f"its patch set is the {len(wanted)} patches of this repository"
        candidate = candidate_patches(candidate_dir)
        if candidate and len(candidate) > CANDIDATE_A_DIAGNOSTICS:
            if listed == wanted + candidate[:CANDIDATE_A_DIAGNOSTICS]:
                return "candidate-a-diag", (f"its patch set is the {len(wanted)} patches, then the "
                                            f"A-candidate's {CANDIDATE_A_DIAGNOSTICS} diagnostics")
            if listed == wanted + candidate:
                return "candidate-a", (f"its patch set is the {len(wanted)} patches, then the "
                                       f"A-candidate's {len(candidate)} patches")
            depth = candidate_patches(depth_dir)
            if depth and listed == wanted + candidate + depth:
                return "candidate-a-depth", (
                    f"its patch set is the {len(wanted)} patches, the A-candidate's "
                    f"{len(candidate)} patches, then the {len(depth)} oDepth back-port(s)")
            experimental = candidate_patches(experimental_dir)
            if experimental and listed == wanted + candidate + experimental:
                return "experimental-edram", (
                    f"its patch set is the {len(wanted)} patches, the A-candidate's "
                    f"{len(candidate)} patches, then the {len(experimental)} experimental one(s)")
        missing = [n for n in wanted if n not in listed]
        extra = [n for n in listed if n not in wanted]
        detail = []
        if missing:
            detail.append("without " + ", ".join(missing))
        if extra:
            detail.append("with " + ", ".join(extra) + " which this repository does not have")
        if not detail:
            detail.append("in a different order, or with a patch listed twice")
        return None, "it records a patch set that is not this repository's: " + "; ".join(detail)
    for name, (_, out_path) in sorted(refs.items()):
        if str(root) == out_path:
            return name, f"its path is the recorded {name}-patch reference"
    return None, ("it records no patch set and its path is neither reference build; "
                  "a name ending in 0.10.1 is not evidence")


def check_sdk(args):
    refs, _ = load_references(args.references)
    root = sdk_root(args.sdk)
    variant, why = identify(root, refs, args.patches, args.candidate_patches,
                            args.experimental_patches, args.depth_patches)
    shown = variant or "unknown"
    if variant == args.expect:
        print(f"OK: {root} is the {shown}-patch SDK: {why}")
        return 0
    print(f"REFUSED: expected the {args.expect}-patch SDK, and {root} is {shown}: {why}")
    return 1


def evaluate(args):
    refs, (current_attr, current_suffix) = load_references(args.references)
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
    for name, (attribute, recorded) in sorted(refs.items()):
        got = out_path(attribute)
        if got == recorded:
            print(f"ok    {attribute} evaluates to the recorded {name}-patch path {recorded}")
        else:
            problems.append(f"{attribute} evaluates to {got}, and the recorded {name}-patch "
                            f"reference is {recorded}")
    got = out_path(current_attr)
    recorded_paths = {path for _, path in refs.values()}
    if got in recorded_paths:
        problems.append(f"{current_attr} evaluates to a reference path, {got}")
    elif not got.endswith(current_suffix):
        problems.append(f"{current_attr} evaluates to {got}, whose name does not end in "
                        f"'{current_suffix}'")
    else:
        print(f"ok    {current_attr} evaluates to {got}, which is neither reference")

    if problems:
        print(f"REFUSED: {len(problems)} problem(s); a reference build has moved, which means "
              "the milestone could no longer be rebuilt against the SDK it names")
        for problem in problems:
            print(f"   {problem}")
        return 1
    print("OK: both reference builds evaluate to their recorded store paths")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sdk", metavar="PATH", help="a built SDK, a link to it, or its rexglue_DIR")
    mode.add_argument("--evaluate", action="store_true",
                      help="compare the flake's reference attributes with the recorded paths")
    ap.add_argument("--expect", choices=VARIANTS,
                    help="with --sdk: the patch set the SDK must carry")
    ap.add_argument("--flake", default=str(REPO), help="with --evaluate: the flake (default: this repository)")
    ap.add_argument("--nix", help="with --evaluate: the nix executable (default: the one on the path)")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--references", default=str(REFERENCES), help=argparse.SUPPRESS)
    ap.add_argument("--patches", default=str(PATCHES), help=argparse.SUPPRESS)
    ap.add_argument("--candidate-patches", default=str(CANDIDATE_A_PATCHES), help=argparse.SUPPRESS)
    ap.add_argument("--experimental-patches", default=str(EXPERIMENTAL_PATCHES),
                    help=argparse.SUPPRESS)
    ap.add_argument("--depth-patches", default=str(DEPTH_PATCHES), help=argparse.SUPPRESS)
    args = ap.parse_args(argv[1:])
    if args.sdk and not args.expect:
        ap.error("--sdk needs --expect: this script refuses, it does not merely describe")
    if args.evaluate and args.expect:
        ap.error("--expect goes with --sdk")

    try:
        return check_sdk(args) if args.sdk else evaluate(args)
    except CannotTell as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
