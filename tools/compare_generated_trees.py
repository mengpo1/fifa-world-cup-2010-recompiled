#!/usr/bin/env python3
"""Compares two trees of generated code, and says what kind of difference there is.

    python3 tools/compare_generated_trees.py FIRST/generated SECOND/generated

A fingerprint says that two trees differ; it cannot say how. This reads both, file by file and
then function by function, and ends with one of four verdicts. It opens every file for reading
only and writes nothing anywhere.

Why it exists (docs/DECISIONS.md F-046): the code generator keeps, beside the code, the list of
which function goes in which file, and reads it back on the next run. Two trees made from the
same inputs can therefore hold the same functions, each with the same code, in different files --
and no fingerprint over the files can match. Whether that is what happened is a question about
functions, not about files.

What is compared
  every file  by name and by content, under both roots.
  functions   in every .cpp file, a line that begins with DEFINE_REX_FUNC(name) starts a function,
              which runs to the next such line or to the end of the file. A function is
              identified by its name; its body is everything in that span, byte for byte.

What is set aside, by name, and reported apart
  codegen.stamp        the generator rewrites it on every run
  codegen.build.stamp  a digest of the run the build made
  codegen.d            the dependency list of that run: it holds the tree's absolute path
These are the bookkeeping of a run, not code. Nothing else is set aside: codegen.partition.json,
which decides the distribution, is compared like any other file.

The four verdicts, and the exit status of each
  0  IDENTICAL          every file is the same on both sides, the bookkeeping excepted.
  3  SAME FUNCTIONS, ANOTHER DISTRIBUTION
                        the same functions with the same bodies; some are in another file. The
                        other files that differ in a folder where functions moved are listed and
                        NOT analysed: they are expected to follow from the distribution, and this
                        tool does not verify that.
  1  DIFFERENT          a function is on one side only, or its body differs, or a file differs
                        where no function moved.
  2  CANNOT COMPARE     a root is not a folder, the two are the same or inside one another, a
                        link stands where a file should, or a function is defined twice.

It says nothing about binaries, and nothing about whether either tree is the right one.
"""

import argparse
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SET_ASIDE = {
    "codegen.stamp": "the generator rewrites it on every run",
    "codegen.build.stamp": "a digest of the run the build made",
    "codegen.d": "the dependency list of that run: it holds the tree's absolute path",
}
MARKER = re.compile(rb"^[ \t]*DEFINE_REX_FUNC\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)", re.M)
TOP = "(top level)"
VERDICTS = {0: "IDENTICAL", 3: "SAME FUNCTIONS, ANOTHER DISTRIBUTION", 1: "DIFFERENT",
            2: "CANNOT COMPARE"}


class Stop(Exception):
    pass


def files_under(root):
    """{relative path with '/': absolute path} for every file under root; a link is refused."""
    found = {}
    for folder, subs, names in os.walk(root):
        subs.sort()
        for name in subs:
            if os.path.islink(os.path.join(folder, name)):
                raise Stop(f"{os.path.join(folder, name)} is a link, not a folder")
        for name in sorted(names):
            path = os.path.join(folder, name)
            if os.path.islink(path) or not os.path.isfile(path):
                raise Stop(f"{path} is not a regular file")
            found[os.path.relpath(path, root).replace(os.sep, "/")] = path
    return found


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


def folder_of(rel):
    return rel.split("/", 1)[0] if "/" in rel else TOP


def kind_of(rel):
    """fifadllzf/fifawc10_recomp.12.cpp -> fifadllzf/fifawc10_recomp.N.cpp"""
    return re.sub(r"\.\d+(?=\.)", ".N", rel)


def survey(root):
    """Every file's digest, every function's file and body digest, and each file's functions."""
    digests, functions, holds, twice = {}, {}, {}, []
    for rel, path in files_under(root).items():
        data = read(path)
        digests[rel] = hashlib.sha256(data).hexdigest()
        if not rel.endswith(".cpp") or os.path.basename(rel) in SET_ASIDE:
            continue
        starts = list(MARKER.finditer(data))
        holds[rel] = [match.group(1).decode() for match in starts]
        for index, match in enumerate(starts):
            end = starts[index + 1].start() if index + 1 < len(starts) else len(data)
            name = (folder_of(rel), match.group(1).decode())
            if name in functions:
                twice.append(f"{name[1]} (in {functions[name][0]} and in {rel})")
                continue
            functions[name] = (rel, hashlib.sha256(data[match.start():end]).hexdigest())
    if twice:
        raise Stop(f"{len(twice)} function(s) are defined twice under {root}: "
                   + "; ".join(twice[:5]) + (" ..." if len(twice) > 5 else ""))
    return digests, functions, holds


def some(items, limit):
    items = sorted(items)
    return ", ".join(items[:limit]) + (f", ... ({len(items)} in all)" if len(items) > limit else "")


def by_kind(rels, limit):
    counts = Counter(kind_of(rel) for rel in rels)
    parts = [f"{kind} x{n}" if n > 1 else kind for kind, n in sorted(counts.items())]
    return ", ".join(parts[:limit]) + (f", ... ({len(parts)} kinds in all)" if len(parts) > limit else "")


def compare(first, second, limit, say):
    """Prints what it finds and returns (exit status, the reason in words)."""
    a_files, a_funcs, a_holds = survey(first)
    b_files, b_funcs, b_holds = survey(second)
    if not a_files or not b_files:
        raise Stop("a tree holds no file at all")

    aside = lambda rel: os.path.basename(rel) in SET_ASIDE
    names = sorted(set(a_files) | set(b_files))
    code_names = [rel for rel in names if not aside(rel)]
    only_a = [rel for rel in code_names if rel not in b_files]
    only_b = [rel for rel in code_names if rel not in a_files]
    differ = [rel for rel in code_names if rel in a_files and rel in b_files and a_files[rel] != b_files[rel]]
    same = [rel for rel in code_names if rel in a_files and rel in b_files and a_files[rel] == b_files[rel]]

    say("## Files")
    say(f"first:  {len(a_files)} file(s) under {first}")
    say(f"second: {len(b_files)} file(s) under {second}")
    for folder in sorted({folder_of(rel) for rel in names}):
        mine = [rel for rel in code_names if folder_of(rel) == folder]
        d = [rel for rel in differ if folder_of(rel) == folder]
        oa = [rel for rel in only_a if folder_of(rel) == folder]
        ob = [rel for rel in only_b if folder_of(rel) == folder]
        if not (d or oa or ob):
            say(f"ok        {folder}: {len(mine)} file(s), all identical")
            continue
        say(f"differs   {folder}: {len(mine)} file(s); {len(d)} differ, {len(oa)} only in the "
            f"first, {len(ob)} only in the second")
        if d:
            say(f"          differ: {by_kind(d, limit)}")
        if oa:
            say(f"          only in the first: {some(oa, limit)}")
        if ob:
            say(f"          only in the second: {some(ob, limit)}")

    kept = sorted(rel for rel in names if aside(rel))
    kept_differ = [rel for rel in kept
                   if rel not in a_files or rel not in b_files or a_files[rel] != b_files[rel]]
    if kept:
        say(f"set aside {len(kept)} bookkeeping file(s), by name; {len(kept_differ)} differ or are "
            "on one side only" + (f": {some(kept_differ, limit)}" if kept_differ else ""))
        for name in sorted({os.path.basename(rel) for rel in kept}):
            say(f"          {name}: {SET_ASIDE[name]}")
    else:
        say("note      no bookkeeping file was found on either side")
    say()

    say("## Functions")
    recognised = bool(a_funcs or b_funcs)
    missing_b = sorted(set(a_funcs) - set(b_funcs))
    missing_a = sorted(set(b_funcs) - set(a_funcs))
    common = set(a_funcs) & set(b_funcs)
    changed = sorted(name for name in common if a_funcs[name][1] != b_funcs[name][1])
    moved = sorted(name for name in common if a_funcs[name][0] != b_funcs[name][0])
    moved_in = defaultdict(int)
    for folder, _ in moved:
        moved_in[folder] += 1
    if not recognised:
        say("note      no function definition was recognised on either side: nothing can be said "
            "function by function")
    for folder in sorted({name[0] for name in set(a_funcs) | set(b_funcs)}):
        na = sum(1 for name in a_funcs if name[0] == folder)
        nb = sum(1 for name in b_funcs if name[0] == folder)
        nc = sum(1 for name in changed if name[0] == folder)
        ma = sum(1 for name in missing_a if name[0] == folder)
        mb = sum(1 for name in missing_b if name[0] == folder)
        label = "ok       " if not (nc or ma or mb) else "differs  "
        say(f"{label} {folder}: {na} function(s) in the first, {nb} in the second; "
            f"{mb} only in the first, {ma} only in the second; "
            f"{nc} with another body; {moved_in[folder]} in another file")
    if missing_b:
        say(f"          only in the first: {some([f'{f}:{n}' for f, n in missing_b], limit)}")
    if missing_a:
        say(f"          only in the second: {some([f'{f}:{n}' for f, n in missing_a], limit)}")
    if changed:
        say(f"          another body: {some([f'{f}:{n}' for f, n in changed], limit)}")
    say()

    if not (differ or only_a or only_b):
        return 0, (f"{len(same)} file(s), the same on both sides"
                   + (f"; {len(kept)} bookkeeping file(s) set aside, of which {len(kept_differ)} "
                      "differ" if kept else ""))
    if missing_a or missing_b or changed:
        return 1, (f"{len(missing_b)} function(s) only in the first, {len(missing_a)} only in the "
                   f"second, {len(changed)} with another body")
    unexplained = [rel for rel in differ + only_a + only_b if not moved_in[folder_of(rel)]]
    if unexplained:
        return 1, (f"{len(unexplained)} file(s) differ where no function moved: "
                   + some(unexplained, limit))
    # A .cpp file that differs although it holds the same functions on both sides differs
    # before its first function, or in their order: said, and not analysed further.
    others = [rel for rel in differ + only_a + only_b
              if not (a_holds.get(rel) or b_holds.get(rel))]
    outside = [rel for rel in differ if a_holds.get(rel) and sorted(a_holds[rel]) == sorted(b_holds.get(rel, []))]
    total = len(common)
    return 3, (f"the same {total} function(s), every body identical; {len(moved)} of them are in "
               f"another file. {len(differ) + len(only_a) + len(only_b)} file(s) differ in the "
               "folder(s) where functions moved"
               + (f"; {len(others)} of them hold no function and were NOT analysed "
                  f"({by_kind(others, limit)})" if others else "")
               + (f"; {len(outside)} hold the same functions on both sides and differ outside "
                  f"them or in their order, NOT analysed ({by_kind(outside, limit)})"
                  if outside else ""))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("first", help="a folder of generated code, e.g. <tree>/generated")
    ap.add_argument("second", help="the folder it is compared with")
    ap.add_argument("--list", type=int, default=12, metavar="N",
                    help="how many names a line lists before it gives the count (default 12)")
    args = ap.parse_args(argv)

    def say(text=""):
        print(text, flush=True)

    try:
        roots = []
        for given in (args.first, args.second):
            if not os.path.isdir(given):
                raise Stop(f"{given} is not a folder")
            roots.append(os.path.realpath(given))
        a, b = roots
        if a == b or a.startswith(b + os.sep) or b.startswith(a + os.sep):
            raise Stop("the two folders are the same, or one is inside the other")
        code, text = compare(Path(a), Path(b), max(1, args.list), say)
    except Stop as stop:
        code, text = 2, str(stop)
    except OSError as error:
        code, text = 2, f"a file could not be read: {error}"
    say(f"VERDICT: {VERDICTS[code]} -- {text}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
