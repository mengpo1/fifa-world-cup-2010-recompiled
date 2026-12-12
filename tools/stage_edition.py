#!/usr/bin/env python3
"""Extracts the two game modules from a disc image and judges the edition, in one step.

The extraction half is upstream's own `tools/disc.py` walker, imported rather than
reimplemented, so the bytes are exactly what upstream's launcher hashes. The verdict half
is `tools/check_edition.py`. Neither decrypts anything: the XDVDFS directory and the XEX
plaintext header are all this reads.

    stage_edition.py --image <path to the .iso> --into <private folder>

Everything it writes goes under `--into`, which must be an existing directory; nothing is
written anywhere else and no path outside it is printed. Exit 0 when both modules match the
published hashes, 1 when they do not, 2 on any error -- including a module missing from the
image, which is never reported as a verdict.

docs/LOT-02_PROTOCOL.md section 1.2 is the protocol this implements, steps 1 to 4.
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_edition  # noqa: E402
import disc  # noqa: E402

WANTED = ("default.xex", "fifadllzf.xex")


def extract(image, into):
    """Writes the two modules into `into`. Returns the sizes the image declares for them."""
    sizes = {}
    with open(image, "rb") as handle:
        kind, info = disc.detect(handle)
        if kind != "x360":
            raise SystemExit(f"this is a {kind} image; the Xbox 360 version is the one ported")
        found = {}
        for path, offset, size in disc.x360_walk(handle, info["base"], info["root_sector"],
                                                 info["root_size"]):
            name = path.rsplit("/", 1)[-1].lower()
            if name in WANTED and "/" not in path:
                found[name] = (offset, size)
        missing = [w for w in WANTED if w not in found]
        if missing:
            raise SystemExit(f"the image does not hold {', '.join(missing)} at its root")
        for name, (offset, size) in found.items():
            handle.seek(offset)
            remaining = size
            with open(into / name, "wb") as out:
                while remaining:
                    chunk = handle.read(min(1 << 22, remaining))
                    if not chunk:
                        raise SystemExit(f"{name} is truncated in the image")
                    out.write(chunk)
                    remaining -= len(chunk)
            sizes[name] = size
    return sizes


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--image", required=True)
    ap.add_argument("--into", required=True,
                    help="an existing directory in the private environment")
    args = ap.parse_args(argv[1:])

    into = Path(args.into)
    if not into.is_dir():
        print(f"ERROR: --into must be an existing directory")
        return 2
    try:
        sizes = extract(Path(args.image), into)
    except (OSError, SystemExit, Exception) as exc:  # noqa: BLE001 - any failure is a refusal
        print(f"REFUSED: {exc}")
        return 2
    for name in WANTED:
        print(f"extracted {name}, {sizes[name]} bytes as the image declares it")
    print()
    return check_edition.main(["check_edition", "--module", f"default.xex={into / 'default.xex'}",
                               "--module", f"fifadllzf.xex={into / 'fifadllzf.xex'}"])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
