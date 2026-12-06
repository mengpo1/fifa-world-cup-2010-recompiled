#!/usr/bin/env python3
"""Tests for tools/check_edition.py, on XEX headers built here.

No game file is involved: each case assembles a minimal, synthetic XEX2 header with chosen
values and checks that the parser reads them back, that a match is called a match, and that
anything unparseable is refused rather than reported clean.

    python3 tools/test_check_edition.py
"""

import hashlib
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_edition as ed  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "check_edition.py"
failures = []


def synthetic_xex(*, title_id, media_id, version, load_address, image_size, regions,
                  magic=b"XEX2", optional_count=1, tail=b""):
    """A XEX2 whose plaintext header carries exactly these values."""
    exec_at = 0x200
    sec_at = 0x400
    size = 0x600
    blob = bytearray(b"\0" * size)
    blob[0:4] = magic
    struct.pack_into(">I", blob, 0x10, sec_at)          # security info offset
    struct.pack_into(">I", blob, 0x14, optional_count)  # optional header count
    struct.pack_into(">I", blob, 0x18, ed.EXECUTION_INFO_ID)
    struct.pack_into(">I", blob, 0x1C, exec_at)
    struct.pack_into(">I", blob, exec_at + 0x00, media_id)
    struct.pack_into(">I", blob, exec_at + 0x04, version)
    struct.pack_into(">I", blob, exec_at + 0x08, version)
    struct.pack_into(">I", blob, exec_at + 0x0C, title_id)
    struct.pack_into(">I", blob, sec_at + ed.SEC_IMAGE_SIZE, image_size)
    struct.pack_into(">I", blob, sec_at + ed.SEC_LOAD_ADDRESS, load_address)
    struct.pack_into(">I", blob, sec_at + ed.SEC_REGIONS, regions)
    return bytes(blob) + tail


GOOD = dict(title_id=0x454108E4, media_id=0x6CCD3565, version=0x00000003,
            load_address=0x82000000, image_size=0x1F0000, regions=0x00FF0000)

# --- the parser reads back what was written ------------------------------------------
fields = ed.read_header(synthetic_xex(**GOOD))
for key, want in (("title_id", 0x454108E4), ("media_id", 0x6CCD3565),
                  ("load_address", 0x82000000), ("image_size", 0x1F0000),
                  ("regions", 0x00FF0000)):
    if fields[key] != want:
        failures.append(f"{key}: read {fields[key]:#x}, wrote {want:#x}")
if ed.version_text(0x00000003) != "0.0.0.3":
    failures.append(f"version_text: {ed.version_text(0x00000003)!r}, expected '0.0.0.3'")
if ed.version_text(0x10020BCD) != "1.0.523.205":
    failures.append(f"version_text of a packed word: {ed.version_text(0x10020BCD)!r}")

# --- anything unparseable is refused -------------------------------------------------
for name, blob in (
    ("not a XEX at all", b"MZ" + b"\0" * 1000),
    ("a wrong magic", synthetic_xex(**GOOD, magic=b"XEX1")),
    ("an implausible optional header count", synthetic_xex(**GOOD, optional_count=99999)),
    ("no execution info", synthetic_xex(**GOOD, optional_count=0)),
    ("truncated before its security info", synthetic_xex(**GOOD)[:0x300]),
):
    try:
        ed.read_header(blob)
        failures.append(f"{name}: parsed, and should have been refused")
    except (ed.NotAXex, struct.error):
        pass

# --- end to end: a pair that matches is accepted, a pair that does not is refused ----
def run(default_blob, dll_blob):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "default.xex").write_bytes(default_blob)
        (root / "fifadllzf.xex").write_bytes(dll_blob)
        r = subprocess.run([sys.executable, str(SCRIPT), str(root)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


# A blob whose sha256 is the published one cannot be constructed, so the expectation is
# redirected at the synthetic blobs instead: that is what makes the match path testable.
mine_a = synthetic_xex(**GOOD)
mine_b = synthetic_xex(**{**GOOD, "load_address": 0x82300000, "image_size": 0x1850000})
saved = dict(ed.EXPECTED)
try:
    ed.EXPECTED["default.xex"] = hashlib.sha256(mine_a).hexdigest().upper()
    ed.EXPECTED["fifadllzf.xex"] = hashlib.sha256(mine_b).hexdigest().upper()
    patched = SCRIPT.read_text().replace(saved["default.xex"], ed.EXPECTED["default.xex"]) \
                                .replace(saved["fifadllzf.xex"], ed.EXPECTED["fifadllzf.xex"])
    with tempfile.TemporaryDirectory() as d:
        tool = Path(d) / "check_edition.py"
        tool.write_text(patched)
        root = Path(d) / "game"
        root.mkdir()
        (root / "default.xex").write_bytes(mine_a)
        (root / "fifadllzf.xex").write_bytes(mine_b)
        r = subprocess.run([sys.executable, str(tool), str(root)], capture_output=True, text=True)
        if r.returncode != 0:
            failures.append(f"a matching pair was refused: {r.stdout}{r.stderr}")
        if "VERDICT: both modules match" not in r.stdout:
            failures.append("a matching pair did not get the matching verdict")
        # One byte changed must flip the verdict.
        (root / "default.xex").write_bytes(mine_a[:-1] + b"\x01")
        r = subprocess.run([sys.executable, str(tool), str(root)], capture_output=True, text=True)
        if r.returncode != 1:
            failures.append(f"a one byte difference did not refuse: exit {r.returncode}")
finally:
    ed.EXPECTED.update(saved)

code, out = run(mine_a, mine_b)
if code != 1:
    failures.append(f"a pair that is not the published edition returned {code}, expected 1")
if "not the published edition" not in out:
    failures.append("a non-matching pair did not say so")

# --- a missing file is an error, not a verdict ---------------------------------------
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([sys.executable, str(SCRIPT), d], capture_output=True, text=True)
    if r.returncode != 2:
        failures.append(f"a missing module returned {r.returncode}, expected 2")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print("OK: the header is read back exactly, a match is a match, and nothing unparseable passes")
