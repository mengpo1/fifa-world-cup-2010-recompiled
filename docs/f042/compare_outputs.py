#!/usr/bin/env python3
"""Compares two installed SDK trees file by file, each tree's own store hash read as equal.

    compare_outputs.py STORE_PATH_A STORE_PATH_B
"""

import os
import sys


def tree(root):
    own = os.path.basename(root).split("-", 1)[0].encode()
    files = {}
    for folder, dirs, names in os.walk(root):
        for name in names + [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
            path = os.path.join(folder, name)
            key = os.path.relpath(path, root)
            if os.path.islink(path):
                files[key] = b"link:" + os.readlink(path).encode().replace(own, b"=" * 32)
            else:
                with open(path, "rb") as handle:
                    files[key] = handle.read().replace(own, b"=" * 32)
    return files


a, b = (tree(os.path.realpath(p)) for p in sys.argv[1:3])
only = sorted(set(a) ^ set(b))
differ = sorted(k for k in set(a) & set(b) if a[k] != b[k])
print(f"{len(a)} and {len(b)} files; in one tree only: {only or 'none'}; different: {differ or 'none'}")
sys.exit(1 if only or differ else 0)
