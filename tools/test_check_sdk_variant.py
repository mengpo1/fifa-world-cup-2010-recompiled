#!/usr/bin/env python3
"""Tests for tools/check_sdk_variant.py, on synthetic SDK folders and a stand-in for nix.

Nothing here builds or evaluates anything: an "SDK" is a folder with lib/cmake/rexglue in it,
and "nix" is a small script that answers `nix eval --raw <flake>#<attribute>.outPath` from a
table. What is tested is the decision, and above all the refusals.

    python3 tools/test_check_sdk_variant.py
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_sdk_variant.py"
failures = []

PATCHES = [f"{n:04d}-patch-{n}.patch" for n in range(1, 12)]   # eleven patches
CANDIDATE = [f"{n:04d}-candidate-{n}.patch" for n in range(101, 107)]   # the A-candidate's six
EXPERIMENTAL = ["0201-experimental-201.patch"]   # the experimental patch, outside the A-candidate
DEPTH = ["0107-depth-107.patch"]   # LOT-05C-D's back-port, outside the A-candidate's own list
CANDIDATE_B = "upstream v0.14.0 54dc932a01b044847f022810a6abbb9d4f8ca4d4, no patch"
CANDIDATE_C = "upstream v0.15.0 0a5135fadf3befbf7782a7417cef68c730c5b443, no patch"


def make_sdk(root, name, patch_set=None):
    sdk = root / name
    (sdk / "lib" / "cmake" / "rexglue").mkdir(parents=True)
    if patch_set is not None:
        (sdk / "share" / "rexglue-sdk").mkdir(parents=True)
        (sdk / "share" / "rexglue-sdk" / "patch-set.txt").write_text(
            "".join(f"{p}\n" for p in patch_set), encoding="utf-8")
    return sdk


def world(root):
    """A repository's worth of fixtures: patches, three SDKs, the reference file."""
    patches = root / "patches"
    patches.mkdir()
    for name in PATCHES:
        (patches / name).write_text("diff\n", encoding="utf-8")
    (patches / "README.md").write_text("not a patch\n", encoding="utf-8")
    candidate = root / "candidate"
    candidate.mkdir()
    for name in CANDIDATE:
        (candidate / name).write_text("diff\n", encoding="utf-8")
    experimental = root / "experimental"
    experimental.mkdir()
    for name in EXPERIMENTAL:
        (experimental / name).write_text("diff\n", encoding="utf-8")
    depth = root / "depth"
    depth.mkdir()
    for name in DEPTH:
        (depth / name).write_text("diff\n", encoding="utf-8")
    sdks = {
        "nine": make_sdk(root, "aaaa-rexglue-sdk-0.10.1-nine"),
        "ten": make_sdk(root, "bbbb-rexglue-sdk-0.10.1"),
        "eleven": make_sdk(root, "cccc-rexglue-sdk-0.10.1-eleven", PATCHES),
        "candidate-a-diag": make_sdk(root, "cccd-rexglue-sdk-0.10.1-candidate-a-diag",
                                     PATCHES + CANDIDATE[:3]),
        "candidate-a": make_sdk(root, "ccce-rexglue-sdk-0.10.1-candidate-a", PATCHES + CANDIDATE),
        "candidate-a-depth": make_sdk(root, "ccci-rexglue-sdk-0.10.1-candidate-a-depth",
                                      PATCHES + CANDIDATE + DEPTH),
        "experimental-edram": make_sdk(root, "cccg-rexglue-sdk-0.10.1-experimental-edram",
                                       PATCHES + CANDIDATE + EXPERIMENTAL),
        "candidate-b": make_sdk(root, "cccf-rexglue-sdk-0.14.0-candidate-b", [CANDIDATE_B]),
        "candidate-c": make_sdk(root, "ccch-rexglue-sdk-0.15.0-candidate-c", [CANDIDATE_C]),
    }
    refs = root / "reference-sdk.json"
    refs.write_text(json.dumps({
        "references": {
            "ten": {"attribute": "sdk-ten", "out_path": str(sdks["ten"].resolve())},
            "nine": {"attribute": "sdk-nine", "out_path": str(sdks["nine"].resolve())},
        },
        "current": {"attribute": "sdk", "name_suffix": "-eleven"},
    }), encoding="utf-8")
    return patches, sdks, refs


def run(args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()
    patches, sdks, refs = world(root)
    common = ["--references", str(refs), "--patches", str(patches),
              "--candidate-patches", str(root / "candidate"),
              "--experimental-patches", str(root / "experimental"),
              "--depth-patches", str(root / "depth")]

    def sdk_case(name, path, variant, want_code, needle=None):
        code, out = run(["--sdk", str(path), "--expect", variant, *common])
        expect(name, code, out, want_code, needle)

    # Each build is recognised as itself...
    variants = ("nine", "ten", "eleven", "candidate-a-diag", "candidate-a", "candidate-a-depth",
                "experimental-edram", "candidate-b", "candidate-c")
    for variant in variants:
        sdk_case(f"the {variant}-patch SDK is recognised", sdks[variant], variant, 0,
                 needle=f"is the {variant}-patch SDK")
    # ...and refused as any of the others.
    for actual in variants:
        for wanted in variants:
            if actual != wanted:
                sdk_case(f"the {actual}-patch SDK offered as {wanted}", sdks[actual], wanted, 1,
                         needle=f"expected the {wanted}-patch SDK")

    # The two ways a path loses its name: a link, and the rexglue_DIR a manifest records.
    link = root / "result"
    os.symlink(sdks["ten"], link)
    sdk_case("a `result` link to the ten-patch SDK", link, "ten", 0)
    sdk_case("a `result` link to the ten-patch SDK, expected eleven", link, "eleven", 1)
    sdk_case("the rexglue_DIR of the ten-patch SDK", sdks["ten"] / "lib" / "cmake" / "rexglue",
             "ten", 0)
    sdk_case("the rexglue_DIR of the eleven-patch SDK",
             sdks["eleven"] / "lib" / "cmake" / "rexglue", "eleven", 0)

    # A name is not evidence.
    impostor = make_sdk(root, "dddd-rexglue-sdk-0.10.1")
    sdk_case("an unknown SDK that merely has the ten-patch name", impostor, "ten", 1,
             needle="a name ending in 0.10.1 is not evidence")
    named_eleven = make_sdk(root, "eeee-rexglue-sdk-0.10.1-eleven")
    sdk_case("an SDK named -eleven that records no patch set", named_eleven, "eleven", 1,
             needle="is unknown")

    # A recorded patch set that is not this repository's.
    sdk_case("an SDK built without the last patch",
             make_sdk(root, "ffff-sdk", PATCHES[:-1]), "eleven", 1, needle="without 0011-patch-11.patch")
    sdk_case("an SDK built with a patch this repository does not have",
             make_sdk(root, "gggg-sdk", PATCHES + ["0012-patch-12.patch"]), "eleven", 1,
             needle="which this repository does not have")
    sdk_case("an SDK whose patch set is in another order",
             make_sdk(root, "hhhh-sdk", list(reversed(PATCHES))), "eleven", 1,
             needle="different order")
    # The B-candidate is the one line it writes, and nothing beside it.
    sdk_case("a B-candidate record followed by a patch of this repository",
             make_sdk(root, "nnnn-sdk", [CANDIDATE_B, PATCHES[0]]), "candidate-b", 1,
             needle="is unknown")
    sdk_case("a B-candidate record naming another release",
             make_sdk(root, "oooo-sdk", [CANDIDATE_B.replace("0.14.0", "0.13.1")]), "candidate-b", 1,
             needle="is unknown")
    sdk_case("an SDK named 0.14.0-candidate-b that records no patch set",
             make_sdk(root, "pppp-rexglue-sdk-0.14.0-candidate-b"), "candidate-b", 1,
             needle="is unknown")
    # The C-candidate likewise: its one line, naming v0.15.0 and its commit, and nothing beside it.
    sdk_case("a C-candidate record followed by a patch of this repository",
             make_sdk(root, "c1c1-sdk", [CANDIDATE_C, PATCHES[0]]), "candidate-c", 1,
             needle="is unknown")
    sdk_case("a C-candidate record naming another commit",
             make_sdk(root, "c2c2-sdk", [CANDIDATE_C.replace("0a5135fa", "77a1becb")]),
             "candidate-c", 1, needle="is unknown")
    sdk_case("an SDK named 0.15.0-candidate-c that records no patch set",
             make_sdk(root, "c3c3-rexglue-sdk-0.15.0-candidate-c"), "candidate-c", 1,
             needle="is unknown")
    # A candidate is the eleven patches and then exactly its own, in order.
    sdk_case("a candidate missing one of its back-ports",
             make_sdk(root, "jjjj-sdk", PATCHES + CANDIDATE[:5]), "candidate-a", 1,
             needle="is unknown")
    sdk_case("a candidate whose diagnostics come before the eleven patches",
             make_sdk(root, "kkkk-sdk", CANDIDATE[:3] + PATCHES), "candidate-a-diag", 1,
             needle="is unknown")
    sdk_case("a diagnostic candidate carrying one back-port",
             make_sdk(root, "llll-sdk", PATCHES + CANDIDATE[:4]), "candidate-a-diag", 1,
             needle="is unknown")
    sdk_case("a candidate built on ten patches only",
             make_sdk(root, "mmmm-sdk", PATCHES[:-1] + CANDIDATE), "candidate-a", 1,
             needle="is unknown")
    # The experimental build is the whole A-candidate and then its own patch, never less.
    sdk_case("the experimental patch on the diagnostic variant only",
             make_sdk(root, "qqqq-sdk", PATCHES + CANDIDATE[:3] + EXPERIMENTAL), "experimental-edram",
             1, needle="is unknown")
    sdk_case("the experimental patch on the eleven patches alone",
             make_sdk(root, "rrrr-sdk", PATCHES + EXPERIMENTAL), "experimental-edram", 1,
             needle="is unknown")
    sdk_case("the experimental patch before the A-candidate's",
             make_sdk(root, "ssss-sdk", PATCHES + EXPERIMENTAL + CANDIDATE), "experimental-edram", 1,
             needle="is unknown")
    # The A+0107 build is the whole A-candidate and then 0107, never less, never with 0201.
    sdk_case("0107 on the diagnostic variant only",
             make_sdk(root, "d1d1-sdk", PATCHES + CANDIDATE[:3] + DEPTH), "candidate-a-depth", 1,
             needle="is unknown")
    sdk_case("0107 on the eleven patches alone",
             make_sdk(root, "d2d2-sdk", PATCHES + DEPTH), "candidate-a-depth", 1,
             needle="is unknown")
    sdk_case("0107 before the A-candidate's own patches",
             make_sdk(root, "d3d3-sdk", PATCHES + DEPTH + CANDIDATE), "candidate-a-depth", 1,
             needle="is unknown")
    sdk_case("0107 together with the experimental patch",
             make_sdk(root, "d4d4-sdk", PATCHES + CANDIDATE + DEPTH + EXPERIMENTAL),
             "candidate-a-depth", 1, needle="is unknown")
    sdk_case("0107 in place of the last back-port",
             make_sdk(root, "d5d5-sdk", PATCHES + CANDIDATE[:5] + DEPTH), "candidate-a-depth", 1,
             needle="is unknown")
    # A reference path that grew a patch-set file is no longer the reference.
    sdk_case("a ten-patch name carrying an eleven-patch record",
             make_sdk(root, "iiii-rexglue-sdk-0.10.1", PATCHES), "ten", 1,
             needle="expected the ten-patch SDK")

    # Things that cannot be answered are errors, not refusals and not passes.
    sdk_case("a path that does not exist", root / "nowhere", "ten", 2, needle="not a folder")
    not_sdk = root / "not-an-sdk"
    not_sdk.mkdir()
    sdk_case("a folder that is not an SDK", not_sdk, "ten", 2, needle="not a ReXGlue SDK")
    code, out = run(["--sdk", str(sdks["ten"]), "--expect", "ten",
                     "--references", str(root / "missing.json"), "--patches", str(patches)])
    expect("an unreadable reference file", code, out, 2, needle="could not be read")
    code, out = run(["--sdk", str(sdks["ten"])])
    expect("--sdk without --expect", code, out, 2)

    # --evaluate, against a stand-in for nix.
    def fake_nix(table, fail=False):
        script = root / f"fake-nix-{len(list(root.glob('fake-nix-*')))}"
        script.write_text(
            "#!" + sys.executable + "\n"
            "import sys\n"
            f"table = {table!r}\n"
            f"fail = {fail!r}\n"
            "assert sys.argv[1:3] == ['eval', '--raw'], sys.argv\n"
            "attribute = sys.argv[3].split('#', 1)[1].removesuffix('.outPath')\n"
            "if fail or attribute not in table:\n"
            "    sys.stderr.write('error: evaluation failed\\n'); sys.exit(1)\n"
            "sys.stdout.write(table[attribute])\n", encoding="utf-8")
        script.chmod(0o755)
        return script

    honest = {"sdk-ten": str(sdks["ten"]), "sdk-nine": str(sdks["nine"]),
              "sdk": str(sdks["eleven"])}

    def eval_case(name, table, want_code, needle=None, fail=False):
        code, out = run(["--evaluate", "--flake", str(root), "--nix", str(fake_nix(table, fail)),
                         "--references", str(refs)])
        expect(name, code, out, want_code, needle)

    eval_case("both references evaluate to their recorded paths", honest, 0,
              needle="both reference builds evaluate")
    eval_case("the ten-patch reference has moved",
              {**honest, "sdk-ten": str(root / "zzzz-rexglue-sdk-0.10.1")}, 1,
              needle="recorded ten-patch reference")
    eval_case("the nine-patch reference has moved",
              {**honest, "sdk-nine": str(root / "zzzz-rexglue-sdk-0.10.1-nine")}, 1,
              needle="recorded nine-patch reference")
    eval_case("the default attribute is the ten-patch reference again",
              {**honest, "sdk": str(sdks["ten"])}, 1, needle="evaluates to a reference path")
    eval_case("the default attribute lost its suffix",
              {**honest, "sdk": str(root / "yyyy-rexglue-sdk-0.10.1")}, 1,
              needle="does not end in '-eleven'")
    eval_case("an attribute that does not evaluate",
              {k: v for k, v in honest.items() if k != "sdk-nine"}, 2, needle="failed")
    eval_case("nix failing outright", honest, 2, needle="failed", fail=True)
    code, out = run(["--evaluate", "--flake", str(root), "--nix", str(root / "no-such-nix"),
                     "--references", str(refs)])
    expect("no nix to run", code, out, 2, needle="could not run")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: each SDK is recognised as itself, refused as another, and a name alone proves nothing")
