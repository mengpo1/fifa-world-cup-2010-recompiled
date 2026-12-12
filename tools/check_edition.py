#!/usr/bin/env python3
"""Decides whether a copy of the game is the edition this port was built from.

It reads only the **plaintext** XEX header: the magic, the optional header directory, the
execution info and the security info. It never decrypts, never decompresses and never looks
at the image, so it needs no key and copies nothing. The verdict rests on the two SHA-256
values the upstream project publishes; the header fields are reported so that a copy which
is not the one can still be described.

    check_edition.py <folder holding default.xex and fifadllzf.xex>
    check_edition.py --module default.xex=<path> --module fifadllzf.xex=<path>

Exit 0 when both modules match the published hashes, 1 when either does not, 2 when a file
cannot be read or is not a XEX. A file it cannot parse is **refused**, never reported clean.

The expected hashes come from the upstream launcher (launcher/GameSource.cs). The acceptance
test this implements is docs/LOT-02_PROTOCOL.md section 1.2, steps 2 to 4; step 5 needs a
code generation and is not done here.
"""

import argparse
import hashlib
import struct
import sys
from pathlib import Path

# From upstream's launcher/GameSource.cs at 498d18a.
EXPECTED = {
    "default.xex": "D0DF5465E077EAEBEADDA252C786D9322551AB13EF23AAD461836E510971337D",
    "fifadllzf.xex": "462676F9FBAB83530C2659E79AA43E3DBE81B43DC917DB9299933C19FA34905D",
}
# What our own copy reads, so a disc can be told apart from it at a glance.
OURS = {
    "default.xex": "DCE08CE39DD11A6F45C74064D8F6C181326DE1999B86BBD4DDCAF0FEAA6DE287",
    "fifadllzf.xex": "788474D3EE970D1777BBAF2F2EF950E937DD56AC7FC57A5A9E5C0D2874736485",
}
EXECUTION_INFO_ID = 0x00040006
ENTRY_POINT_ID = 0x00010100
# The reference edition, as RamiChaaben8/Fifa_World_Cup_2010_PC_Port publishes it in NOTES.md
# for the copy whose two SHA-256 are CalinGraphics' expected ones (MIT; attribution kept).
REFERENCE = {
    "title_id": 0x454108E4,
    "media_id": 0x24473D52,
    "version": 0x00000002,
    "entry": {"default.xex": 0x820FB900, "fifadllzf.xex": 0x82832840},
    "load": {"default.xex": (0x82000000, 0x1F0000), "fifadllzf.xex": (0x82300000, 0x1850000)},
    "text": {"default.xex": (0x82050000, 0x11067C), "fifadllzf.xex": (0x82650000, 0x1288DB4)},
}
# Offsets inside xex2_security_info, as the format defines them.
SEC_IMAGE_SIZE = 0x04
SEC_LOAD_ADDRESS = 0x110
SEC_MEDIA_ID = 0x140
SEC_REGIONS = 0x178


class NotAXex(Exception):
    pass


def u32(blob, at):
    if at + 4 > len(blob):
        raise NotAXex(f"a 32 bit field at {at:#x} is past the end of the file")
    return struct.unpack_from(">I", blob, at)[0]


def read_header(blob):
    """The plaintext header fields of a XEX2, as a dict. Raises NotAXex on anything odd."""
    if blob[:4] != b"XEX2":
        raise NotAXex("the file does not begin with the XEX2 magic")
    security_offset = u32(blob, 0x10)
    optional_count = u32(blob, 0x14)
    if optional_count > 256:
        raise NotAXex(f"{optional_count} optional headers is not plausible")

    fields = {}
    for i in range(optional_count):
        key = u32(blob, 0x18 + i * 8)
        value = u32(blob, 0x18 + i * 8 + 4)
        if key == ENTRY_POINT_ID:
            # A small optional header carries its value inline rather than at an offset.
            fields["entry_point"] = value
        if (key >> 8) == (EXECUTION_INFO_ID >> 8):
            # The execution info is stored out of line, at `value`.
            fields["media_id"] = u32(blob, value + 0x00)
            fields["version"] = u32(blob, value + 0x04)
            fields["base_version"] = u32(blob, value + 0x08)
            fields["title_id"] = u32(blob, value + 0x0C)
    if "title_id" not in fields:
        raise NotAXex("no execution info in the optional headers")

    fields["image_size"] = u32(blob, security_offset + SEC_IMAGE_SIZE)
    fields["load_address"] = u32(blob, security_offset + SEC_LOAD_ADDRESS)
    fields["regions"] = u32(blob, security_offset + SEC_REGIONS)
    fields["media_id_bytes"] = blob[security_offset + SEC_MEDIA_ID:
                                   security_offset + SEC_MEDIA_ID + 16].hex().upper()
    return fields


def version_text(raw):
    """A XEX version word as major.minor.build.qfe."""
    return f"{raw >> 28}.{(raw >> 24) & 0xF}.{(raw >> 8) & 0xFFFF}.{raw & 0xFF}"


def describe(name, path):
    """(sha256, fields) of one module. Raises on anything it cannot read or parse."""
    blob = path.read_bytes()
    digest = hashlib.sha256(blob).hexdigest().upper()
    return digest, read_header(blob)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", nargs="?", help="a folder holding both modules")
    ap.add_argument("--module", action="append", default=[], metavar="NAME=PATH")
    args = ap.parse_args(argv[1:])

    paths = {}
    if args.folder:
        for name in EXPECTED:
            paths[name] = Path(args.folder) / name
    for item in args.module:
        if "=" not in item:
            print(f"ERROR: --module wants NAME=PATH, got {item!r}")
            return 2
        name, _, p = item.partition("=")
        paths[name] = Path(p)
    if sorted(paths) != sorted(EXPECTED):
        print(f"ERROR: both of {', '.join(sorted(EXPECTED))} are needed; got "
              f"{', '.join(sorted(paths)) or 'nothing'}")
        return 2

    verdicts = {}
    for name in sorted(paths):
        try:
            digest, fields = describe(name, paths[name])
        except (OSError, NotAXex, struct.error) as exc:
            print(f"REFUSED {name}: {exc}")
            return 2
        matches = digest == EXPECTED[name]
        verdicts[name] = matches
        print(f"{name}")
        print(f"   sha256        {digest}")
        print(f"   expected      {EXPECTED[name]}  {'MATCH' if matches else 'differs'}")
        if digest == OURS[name]:
            print(f"   this is the copy already studied (see docs/LOT-01_EXECUTABLE_COMPARISON.md)")
        print(f"   title id      {fields['title_id']:08X}")
        print(f"   media id      {fields['media_id']:08X}   (security info: {fields['media_id_bytes']})")
        print(f"   version       {version_text(fields['version'])}   "
              f"minimum {version_text(fields['base_version'])}")
        print(f"   load address  {fields['load_address']:#010x}   image size {fields['image_size']:#x}")
        print(f"   end of image  {fields['load_address'] + fields['image_size']:#010x}")
        print(f"   region flags  {fields['regions']:#010x}")
        if "entry_point" in fields:
            print(f"   entry point   {fields['entry_point']:#010x}", end="")
            want = REFERENCE["entry"].get(name)
            print(f"   reference {want:#010x}  {'same' if want == fields['entry_point'] else 'DIFFERS'}"
                  if want else "")
        ref_media = fields["media_id"] == REFERENCE["media_id"]
        ref_version = fields["version"] == REFERENCE["version"]
        print(f"   against the reference edition: media id {'same' if ref_media else 'differs'}, "
              f"version {'same' if ref_version else 'differs'}")

    if all(verdicts.values()):
        print("\nVERDICT: both modules match the published hashes. This is the edition the "
              "upstream port was built from, so its pc/config/ applies as it stands.")
        return 0
    print("\nVERDICT: not the published edition. Its analysis configuration cannot be assumed "
          "valid for this copy (docs/LOT-01_EXECUTABLE_COMPARISON.md section 5).")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
