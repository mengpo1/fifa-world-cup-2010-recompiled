#!/usr/bin/env python3
"""Checks, in an SDK source tree, the invariant that patch 0010 restores.

Each command processor keeps one bit per vertex fetch slot, `vertex_buffers_in_sync_`. While the
bit is set the draw path leaves the slot alone; the bit is cleared when the fetch constant is
written. The defect of the pinned SDK was a second cache: a slot whose address and size were
unchanged was marked in sync again WITHOUT its range being requested from the shared memory, so
contents invalidated by a guest write were never uploaded again.

The invariant, then, is one sentence:

    a vertex fetch slot is marked in sync only directly after its own range was requested,
    and nothing else lets a slot that is out of sync skip that request.

Until this script the build checked a name: the string `vertex_buffer_states_` had to be gone.
A cache brought back under another name passed that check. This one reads the structure of the
loop instead, in both command processors:

  * the in-sync bit is set at exactly one place in the file;
  * that place directly follows `if (!shared_memory_->RequestRange(vfetch_constant.address << 2,
    vfetch_constant.size << 2)) { ... return false; }`, with nothing between the two;
  * the request is the only one in the loop body and stands alone in its condition;
  * every `continue` in the loop body is the one guarded by the in-sync bit itself, so no
    other test lets a slot leave the loop without its request.

It is still a reading of the source. It does not run a draw, and no test in the SDK does: a
defect with the same effect written in a way this script does not look for would pass it.

    check_vertex_fetch_sync.py --source SDK_TREE [--expect fixed|cached]

--expect fixed (the default) requires the invariant in both files. --expect cached is the
inverse, for the pin and the nine-patch tree: it requires the invariant to be BROKEN in both,
by a slot marked in sync with no request before it.

Exit 0 when the tree is as expected, 1 when it is not, 2 when it cannot be read.
"""

import argparse
import re
import sys
from pathlib import Path

FILES = (
    "src/graphics/vulkan/command_processor.cpp",
    "src/graphics/d3d12/command_processor.cpp",
)

SET = re.compile(r"vertex_buffers_in_sync_\s*\[[^\]]*\]\s*\|=")
SET_EXACT = re.compile(r"vertex_buffers_in_sync_\s*\[\s*vfetch_index\s*>>\s*6\s*\]\s*\|=\s*vfetch_bit\s*;")
GUARD = re.compile(
    r"if\s*\(\s*vertex_buffers_in_sync_\s*\[\s*vfetch_index\s*>>\s*6\s*\]\s*&\s*vfetch_bit\s*\)"
    r"\s*\{\s*continue\s*;\s*\}")
REQUEST = re.compile(
    r"if\s*\(\s*!\s*shared_memory_\s*->\s*RequestRange\s*\(\s*vfetch_constant\s*\.\s*address\s*<<\s*2\s*,"
    r"\s*vfetch_constant\s*\.\s*size\s*<<\s*2\s*\)\s*\)\s*\{")
ANY_REQUEST = re.compile(r"\bRequestRange\s*\(")
CONTINUE = re.compile(r"\bcontinue\s*;")

UNREQUESTED = "a slot is marked in sync with no range request directly before it"


class CannotRead(Exception):
    """The tree cannot be read; distinct from 'read, and the invariant does not hold'."""


def blank_literals_and_comments(text):
    """`text` with comments, string and character literals replaced by spaces, offsets kept.

    The loop holds log messages with braces in them ("constant {} ({:08X})"), and a brace in
    a string must not count as a block.
    """
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and nxt == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:j]))
            i = j
        elif c == "'" and i > 0 and text[i - 1].isalnum() and nxt.isalnum():
            out.append(c)                      # a digit separator (0xFFFF'FFFF), not a literal
            i += 1
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(c + "".join(ch if ch == "\n" else " " for ch in text[i + 1:j - 1]) + c
                       if j - i >= 2 else text[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def enclosing_block(text, position):
    """(start, end) of the innermost {...} holding `position`, braces excluded; None if none."""
    depth = 0
    start = None
    for i in range(position - 1, -1, -1):
        if text[i] == "}":
            depth += 1
        elif text[i] == "{":
            if depth == 0:
                start = i + 1
                break
            depth -= 1
    if start is None:
        return None
    end = block_end(text, start)
    return None if end is None else (start, end)


def block_end(text, start):
    """Offset of the brace closing the block whose content starts at `start`; None if unclosed."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            if depth == 0:
                return i
            depth -= 1
    return None


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def problems_in(text):
    """What breaks the invariant in one command processor; an empty list when it holds."""
    code = blank_literals_and_comments(text)
    sets = [m.start() for m in SET.finditer(code)]
    if not sets:
        # Not a breach of the invariant, but nothing was found to check, and a check that
        # found nothing must not report that all is well.
        return ["the in-sync bit is never set in this file, so there is nothing here to check: "
                "this is not the loop 0010 leaves behind"]

    problems = []
    for position in sets:
        where = f"line {line_of(code, position)}"
        if not SET_EXACT.match(code, position):
            problems.append(f"{where}: the in-sync bits are set by something other than "
                            "`vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;`")
            continue
        block = enclosing_block(code, position)
        if block is None:
            problems.append(f"{where}: the in-sync bit is set outside any block")
            continue
        start, end = block
        body = code[start:end]
        requests = [m for m in REQUEST.finditer(body)]
        preceding = [m for m in requests if start + m.end() <= position]
        if not preceding:
            problems.append(f"{where}: {UNREQUESTED}")
            continue
        request = preceding[-1]
        closing = block_end(code, start + request.end())
        if closing is None or closing > position:
            problems.append(f"{where}: the in-sync bit is set inside the failure branch of the "
                            "range request")
            continue
        if code[closing + 1:position].strip():
            problems.append(f"{where}: {UNREQUESTED} (something stands between the request and "
                            "the bit)")
            continue
        if not re.search(r"\breturn\s+false\s*;", code[start + request.end():closing]):
            problems.append(f"{where}: a failed range request does not abandon the draw")
        if len(ANY_REQUEST.findall(body)) != 1:
            problems.append(f"{where}: the loop body holds more than one range request, or one "
                            "that is not the plain request of the slot's own range")
        guards = GUARD.findall(body)
        continues = CONTINUE.findall(body)
        if len(continues) != len(guards):
            problems.append(f"{where}: the loop body holds {len(continues)} `continue` and "
                            f"{len(guards)} guarded by the in-sync bit; only that guard may let "
                            "a slot skip its range request")
    if len(sets) != 1:
        lines = ", ".join(str(line_of(code, p)) for p in sets)
        problems.append(f"the in-sync bit is set at {len(sets)} places (lines {lines}); "
                        "0010 leaves exactly one")
    return problems


def check(source, expect):
    verdicts = {}
    for relative in FILES:
        path = Path(source) / relative
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise CannotRead(f"{path} could not be read: {exc}") from exc
        verdicts[relative] = problems_in(text)

    if expect == "fixed":
        broken = {f: p for f, p in verdicts.items() if p}
        if broken:
            print("REFUSED: the invariant of patch 0010 does not hold")
            for relative, problems in broken.items():
                for problem in problems:
                    print(f"   {relative}: {problem}")
            return 1
        print("OK: in both command processors a vertex fetch slot is marked in sync only "
              "directly after its range was requested, and nothing else skips the request")
        return 0

    # expect == "cached": the pin and the nine-patch tree
    not_cached = [f for f, p in verdicts.items() if not any(UNREQUESTED in line for line in p)]
    if not_cached:
        print("REFUSED: expected the vertex buffer cache of the pin, and it was not found in")
        for relative in not_cached:
            detail = "; ".join(verdicts[relative]) or "the invariant holds there"
            print(f"   {relative}: {detail}")
        return 1
    print("OK: both command processors still mark a slot in sync with no range request, "
          "as at the pin")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True, help="the root of an SDK source tree")
    ap.add_argument("--expect", choices=("fixed", "cached"), default="fixed")
    args = ap.parse_args(argv[1:])
    try:
        return check(args.source, args.expect)
    except CannotRead as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
