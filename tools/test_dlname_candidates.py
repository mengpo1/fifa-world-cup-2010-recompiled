#!/usr/bin/env python3
"""Tests the candidate order patch 0011 uses to resolve a bare module name on POSIX.

Patch 0011 is NOT integrated (docs/DECISIONS.md F-028). This harness builds the same logic in
C from the patch's own source, links it against a throwaway library, and checks that each name
shape resolves the way the patch intends -- including that a name which already has a
directory or an extension is passed through untouched, so no existing behaviour changes.

    python3 tools/test_dlname_candidates.py
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PATCH = Path(__file__).resolve().parent.parent / "patches" / "rexglue-sdk" / \
    "0011-dlopen-decorates-a-bare-module-name.patch.prepared"

HARNESS = r'''
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>
#include <string>
#include <system_error>
#include <vector>
#include <filesystem>
#define REX_PLATFORM_MAC 0
%CANDIDATES%
int main(int argc, char** argv) {
  for (const std::string& c : LoadCandidates(argv[1])) {
    void* h = dlopen(c.c_str(), RTLD_NOW);
    printf("%s -> %s\n", c.c_str(), h ? "loaded" : "no");
    if (h) { printf("RESOLVED %s\n", c.c_str()); return 0; }
  }
  printf("UNRESOLVED\n");
  return 1;
}
'''

failures = []


def candidates_source():
    """The LoadCandidates function, lifted from the patch's added lines."""
    text = PATCH.read_text()
    added = "\n".join(l[1:] for l in text.splitlines() if l.startswith("+") and
                      not l.startswith("+++"))
    start = added.index("std::vector<std::string> LoadCandidates")
    end = added.index("}  // namespace", start)
    return added[start:end]


def build(tmp):
    src = tmp / "h.cpp"
    src.write_text(HARNESS.replace("%CANDIDATES%", candidates_source()))
    out = tmp / "h"
    r = subprocess.run(["clang++", "-std=c++20", "-O0", str(src), "-o", str(out), "-ldl"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("the harness did not compile:\n" + r.stderr[:2000])
        sys.exit(2)
    return out


def main():
    if shutil.which("clang++") is None:
        print("SKIPPED: no clang++ on the path")
        return 0
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        harness = build(tmp)
        # A library named the POSIX way, which a bare name must still find.
        lib = tmp / "libwidget.so"
        (tmp / "w.c").write_text("int widget(void){return 1;}\n")
        subprocess.run(["clang", "-shared", "-fPIC", str(tmp / "w.c"), "-o", str(lib)],
                       check=True, capture_output=True)

        def run(name, cwd, env_path=None):
            env = dict(os.environ)
            if env_path:
                env["LD_LIBRARY_PATH"] = env_path
            else:
                env.pop("LD_LIBRARY_PATH", None)
            r = subprocess.run([str(harness), name], cwd=cwd, capture_output=True, text=True,
                               env=env)
            return r.returncode, r.stdout

        # 1. A bare name resolves to lib<name>.so when that folder is on the path.
        code, out = run("widget", tmp, str(tmp))
        if code != 0 or "libwidget.so" not in out:
            failures.append(f"a bare name did not reach libwidget.so:\n{out}")

        # 2. The first candidate tried is always the name exactly as given, so a name that is
        #    already a filename keeps working and nothing changes for existing callers.
        code, out = run(str(lib), tmp)
        if code != 0 or not out.startswith(str(lib)):
            failures.append(f"a full path was not tried first:\n{out}")

        # 3. A name with an extension is passed through untouched: no decoration is attempted.
        code, out = run("widget.so", tmp, str(tmp))
        lines = [l for l in out.splitlines() if " -> " in l]
        if len(lines) != 1:
            failures.append(f"a name with an extension was decorated anyway:\n{out}")

        # 4. A name with a directory is passed through untouched.
        code, out = run("./libwidget.so", tmp)
        lines = [l for l in out.splitlines() if " -> " in l]
        if len(lines) != 1:
            failures.append(f"a name with a directory was decorated anyway:\n{out}")

        # 5. A bare name that matches nothing fails, and says so rather than hanging on.
        code, out = run("nothing_of_that_name", tmp, str(tmp))
        if code == 0 or "UNRESOLVED" not in out:
            failures.append(f"an unknown name did not fail:\n{out}")

    if failures:
        print(f"FAILED: {len(failures)} case(s)")
        for f in failures:
            print("  " + f)
        return 1
    print("OK: a bare name is decorated, and a name that is already a filename is not touched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
