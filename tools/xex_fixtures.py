"""Synthetic XEX2 headers for the tool tests. No game data is involved."""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_edition as ed

GOOD = dict(title_id=0x454108E4, media_id=0x6CCD3565, version=0x00000003,
            load_address=0x82000000, image_size=0x1F0000, regions=0x00FF0000)


def synthetic_xex(*, title_id, media_id, version, load_address, image_size, regions,
                  magic=b"XEX2", optional_count=1, tail=b""):
    """A XEX2 whose plaintext header carries exactly these values."""
    exec_at = 0x200
    sec_at = 0x400
    blob = bytearray(b"\0" * 0x600)
    blob[0:4] = magic
    struct.pack_into(">I", blob, 0x10, sec_at)
    struct.pack_into(">I", blob, 0x14, optional_count)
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
