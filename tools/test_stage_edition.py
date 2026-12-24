#!/usr/bin/env python3
"""Tests for tools/stage_edition.py on a synthetic Xbox 360 disc image.

The image is built here: an XDVDFS volume descriptor, a root directory with two entries, and
two synthetic XEX modules whose plaintext headers carry chosen values. No game data is
involved, and the chain is exercised end to end -- detection, the directory walk, the
extraction and the verdict.

    python3 tools/test_stage_edition.py
"""

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import disc  # noqa: E402
from xex_fixtures import GOOD, synthetic_xex  # noqa: E402

SCRIPT = HERE / "stage_edition.py"
SECTOR = disc.SECTOR
failures = []


def directory_entry(name, start_sector, length, left=0, right=0, attr=0x80):
    raw = struct.pack("<HHIIBB", left, right, start_sector, length, attr, len(name))
    raw += name.encode("latin-1")
    while len(raw) % 4:
        raw += b"\0"
    return raw


def build_image(path, modules, base=0xFD90000, magic=disc.X360_MAGIC, root_at=40):
    """An XDVDFS image whose root directory holds `modules` = {name: bytes}."""
    names = list(modules)
    # One entry per module, the second reachable as the first's right child.
    first = directory_entry(names[0], root_at + 1, len(modules[names[0]]))
    offset_of_second = len(first)
    first = directory_entry(names[0], root_at + 1, len(modules[names[0]]),
                            right=offset_of_second // 4)
    second = directory_entry(names[1], root_at + 1 + 16, len(modules[names[1]]))
    root = first + second
    size = base + (root_at + 1 + 16 + 64) * SECTOR
    blob = bytearray(b"\0" * size)
    # The volume descriptor sits at sector 32 of the game partition.
    struct.pack_into("<II", blob, base + 32 * SECTOR + 20, root_at, len(root))
    blob[base + 32 * SECTOR: base + 32 * SECTOR + 20] = magic
    blob[base + root_at * SECTOR: base + root_at * SECTOR + len(root)] = root
    at = base + (root_at + 1) * SECTOR
    blob[at:at + len(modules[names[0]])] = modules[names[0]]
    at = base + (root_at + 1 + 16) * SECTOR
    blob[at:at + len(modules[names[1]])] = modules[names[1]]
    path.write_bytes(bytes(blob))


def run(image, into, expect):
    r = subprocess.run([sys.executable, str(SCRIPT), "--image", str(image), "--into", str(into)],
                       capture_output=True, text=True)
    if r.returncode != expect:
        failures.append(f"exit {r.returncode}, expected {expect}\n      {r.stdout}{r.stderr}")
    return r.stdout + r.stderr


mod_a = synthetic_xex(**GOOD)
mod_b = synthetic_xex(**{**GOOD, "load_address": 0x82300000, "image_size": 0x1850000})

# --- the whole chain on a well formed image ------------------------------------------
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    image = root / "disc.iso"
    into = root / "out"
    into.mkdir()
    build_image(image, {"default.xex": mod_a, "fifadllzf.xex": mod_b})
    out = run(image, into, 1)        # 1: a synthetic pair is not the published edition
    for name, blob in (("default.xex", mod_a), ("fifadllzf.xex", mod_b)):
        got = (into / name).read_bytes()
        if got != blob:
            failures.append(f"{name} came out of the image changed ({len(got)} bytes, "
                            f"expected {len(blob)})")
    for needle in ("extracted default.xex", "extracted fifadllzf.xex", "title id      454108E4",
                   "load address  0x82000000", "not the published edition"):
        if needle not in out:
            failures.append(f"the report does not mention {needle!r}")

# --- an image missing a module is an error, not a verdict ----------------------------
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    image = root / "disc.iso"
    into = root / "out"
    into.mkdir()
    build_image(image, {"default.xex": mod_a, "other.bin": mod_b})
    out = run(image, into, 2)
    if "does not hold fifadllzf.xex" not in out:
        failures.append("a missing module was not named")

# --- something that is not a disc image at all ---------------------------------------
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    image = root / "disc.iso"
    into = root / "out"
    into.mkdir()
    build_image(image, {"default.xex": mod_a, "fifadllzf.xex": mod_b}, magic=b"NOT*A*DISC*AT*ALL***")
    run(image, into, 2)

# --- a directory that does not exist -------------------------------------------------
with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    image = root / "disc.iso"
    build_image(image, {"default.xex": mod_a, "fifadllzf.xex": mod_b})
    run(image, root / "nowhere", 2)

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the chain walks a synthetic image, extracts both modules byte for byte, reports "
      "their header fields, and refuses anything malformed")
