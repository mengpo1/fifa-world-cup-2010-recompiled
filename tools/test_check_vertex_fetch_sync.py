#!/usr/bin/env python3
"""Tests for tools/check_vertex_fetch_sync.py, on synthetic command processors.

No SDK source is needed: each case writes two small files that hold the shape of the loop the
script reads, in the state patch 0010 leaves it, as it stands at the pin, or with one thing
changed. What is tested is that the invariant is accepted where it holds and that every way of
breaking it tried here is refused -- above all a cache brought back under another name, which
the build's earlier check (a search for one identifier) could not see.

    python3 tools/test_check_vertex_fetch_sync.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_vertex_fetch_sync.py"
FILES = ("src/graphics/vulkan/command_processor.cpp", "src/graphics/d3d12/command_processor.cpp")
failures = []

# The loop as patch 0010 leaves it. The log messages hold braces on purpose: a brace inside a
# string is not a block, and a parser that counted it would lose the loop.
FIXED = r"""
void Processor::ClearSync() {
  vertex_buffers_in_sync_[0] = 0;
  vertex_buffers_in_sync_[1] = 0;
}

void Processor::Invalidate(uint32_t vfetch_index) {
  if (vfetch_index >= kVertexFetchCount) {
    return;
  }
  vertex_buffers_in_sync_[vfetch_index >> 6] &= ~(uint64_t(1) << (vfetch_index & 63));
}

bool Processor::IssueDraw() {
  // Ensure vertex buffers are resident { not a block }
  for (uint32_t i = 0; i < 3; ++i) {
    uint32_t vfetch_bits_remaining = bitmap[i];
    uint32_t j;
    while (bit_scan_forward(vfetch_bits_remaining, &j)) {
      vfetch_bits_remaining &= ~(uint32_t(1) << j);
      uint32_t vfetch_index = i * 32 + j;
      uint64_t vfetch_bit = uint64_t(1) << (vfetch_index & 63);
      if (vertex_buffers_in_sync_[vfetch_index >> 6] & vfetch_bit) {
        continue;
      }
      fetch_t vfetch_constant = regs.GetVertexFetch(vfetch_index);
      switch (vfetch_constant.type) {
        case kVertex:
          break;
        case kInvalidVertex:
          if (allow_invalid) {
            break;
          }
          WARN("Vertex fetch constant {} ({:08X} {:08X}) has \"invalid\" type! {", vfetch_index);
          return false;
        default:
          WARN("Vertex fetch constant {} is completely invalid! }", vfetch_index);
          return false;
      }
      if (!shared_memory_->RequestRange(vfetch_constant.address << 2, vfetch_constant.size << 2)) {
        ERROR("Failed to request vertex buffer at 0x{:08X} (size {})", 0xFFFF'FFFFu, '{');
        return false;
      }
      vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;
    }
  }
  if (!shared_memory_->RequestRange(0, kBufferSize)) {
    return false;
  }
  return true;
}
"""

GUARD = """      if (vertex_buffers_in_sync_[vfetch_index >> 6] & vfetch_bit) {
        continue;
      }
"""
FETCH = "      fetch_t vfetch_constant = regs.GetVertexFetch(vfetch_index);\n"
REQUEST_HEAD = ("      if (!shared_memory_->RequestRange(vfetch_constant.address << 2, "
                "vfetch_constant.size << 2)) {\n")
SET = "      vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;\n"


def changed(old, new):
    assert FIXED.count(old) == 1, f"the fixture does not hold exactly one:\n{old}"
    return FIXED.replace(old, new)


# The pin: the cache 0010 removes, in shape. The bit is set twice there -- once in the
# shortcut, with no request, and once after the request with the cache update in between.
SHORTCUT = """      VertexBufferState& state = vertex_buffer_states_[vfetch_index];
      if (state.address == vfetch_constant.address && state.size == vfetch_constant.size) {
        vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;
        continue;
      }
"""
PIN = changed(
    SET, "      state.address = vfetch_constant.address;\n"
         "      state.size = vfetch_constant.size;\n" + SET).replace(REQUEST_HEAD, SHORTCUT + REQUEST_HEAD)
assert PIN.count("|= vfetch_bit") == 2 and PIN.count("state.size = ") == 1

# Changes that leave the invariant standing, and must therefore be accepted.
HARMLESS = {
    "the guard on the in-sync bit removed (the range is then requested at every draw)":
        changed(GUARD, ""),
    "a comment and a message that only look like code": changed(
        FETCH,
        FETCH + "      // if (old) { vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit; continue; }\n"
                "      TRACE(\"continue; } RequestRange(0, 0) vertex_buffers_in_sync_[0] |= 1;\");\n"),
}

MUTATIONS = {
    # The one the earlier check could not see: no `vertex_buffer_states_` anywhere.
    "the cache brought back under another name": changed(
        "      if (!shared_memory_->RequestRange",
        """      if (last_seen_[vfetch_index] == vfetch_constant.address) {
        vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;
        continue;
      }
      if (!shared_memory_->RequestRange"""),
    "a slot skipped before its request, bit left alone": changed(
        "      if (!shared_memory_->RequestRange",
        "      if (Unchanged(vfetch_constant)) {\n        continue;\n      }\n"
        "      if (!shared_memory_->RequestRange"),
    "the request behind a second condition": changed(
        REQUEST_HEAD,
        "      if (dirty && !shared_memory_->RequestRange(vfetch_constant.address << 2, "
        "vfetch_constant.size << 2)) {\n"),
    "the request made for another range": changed(
        REQUEST_HEAD,
        "      if (!shared_memory_->RequestRange(vfetch_constant.address << 2, 0)) {\n"),
    "the bit set before the request": changed(SET, "").replace(
        REQUEST_HEAD, SET + REQUEST_HEAD),
    "a statement between the request and the bit": changed(
        SET, "      Remember(vfetch_constant);\n" + SET),
    "the bit set in the failure branch": changed(
        "        return false;\n      }\n" + SET,
        "  " + SET + "        return false;\n      }\n"),
    "a failed request that does not abandon the draw": changed(
        "        ERROR(\"Failed to request vertex buffer at 0x{:08X} (size {})\", 0xFFFF'FFFFu, '{');\n"
        "        return false;\n",
        "        ERROR(\"Failed to request vertex buffer at 0x{:08X} (size {})\", 0xFFFF'FFFFu, '{');\n"),
    "a second place that sets the bit": changed(
        "void Processor::ClearSync() {",
        "void Processor::MarkAll(uint32_t vfetch_index, uint64_t vfetch_bit) {\n"
        "  vertex_buffers_in_sync_[vfetch_index >> 6] |= vfetch_bit;\n}\n\n"
        "void Processor::ClearSync() {"),
    "every bit set at once": changed(
        "void Processor::ClearSync() {",
        "void Processor::MarkAll() {\n  vertex_buffers_in_sync_[0] |= ~uint64_t(0);\n}\n\n"
        "void Processor::ClearSync() {"),
    "the bit never set": changed(SET, ""),
}


def tree(root, name, vulkan, d3d12):
    source = root / name
    for relative, text in zip(FILES, (vulkan, d3d12)):
        path = source / relative
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
    return source


def run(source, expect=None):
    args = [sys.executable, str(SCRIPT), "--source", str(source)]
    if expect:
        args += ["--expect", expect]
    r = subprocess.run(args, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, result, want_code, needle=None):
    code, out = result
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the message does not say '{needle}'\n      {out.strip()}")


with tempfile.TemporaryDirectory() as d:
    root = Path(d)

    fixed = tree(root, "fixed", FIXED, FIXED)
    expect("the loop 0010 leaves is accepted", run(fixed), 0, needle="only directly after")
    expect("the loop 0010 leaves, asked for explicitly", run(fixed, "fixed"), 0)
    expect("the loop 0010 leaves is not the pin", run(fixed, "cached"), 1,
           needle="it was not found")

    pin = tree(root, "pin", PIN, PIN)
    expect("the pin is refused as fixed", run(pin, "fixed"), 1, needle="no range request")
    expect("the pin is recognised as the pin", run(pin, "cached"), 0, needle="as at the pin")

    # One renderer fixed and the other not is neither state.
    expect("only Vulkan fixed", run(tree(root, "half-a", FIXED, PIN)), 1,
           needle="d3d12/command_processor.cpp")
    expect("only Direct3D fixed", run(tree(root, "half-b", PIN, FIXED)), 1,
           needle="vulkan/command_processor.cpp")
    expect("only Vulkan fixed is not the pin either", run(tree(root, "half-c", FIXED, PIN), "cached"),
           1, needle="vulkan/command_processor.cpp")

    for number, (name, text) in enumerate(HARMLESS.items()):
        if text == FIXED:
            failures.append(f"{name}: the change changed nothing")
        expect(name, run(tree(root, f"h{number}", text, text)), 0, needle="only directly after")

    # Every mutation is refused, in either file.
    for number, (name, text) in enumerate(MUTATIONS.items()):
        if text == FIXED:
            failures.append(f"{name}: the mutation changed nothing")
            continue
        expect(f"{name} (Vulkan)", run(tree(root, f"m{number}-v", text, FIXED)), 1,
               needle="vulkan/command_processor.cpp")
        expect(f"{name} (Direct3D)", run(tree(root, f"m{number}-d", FIXED, text)), 1,
               needle="d3d12/command_processor.cpp")

    # The mutation the name check missed says what it found.
    renamed = MUTATIONS["the cache brought back under another name"]
    if "vertex_buffer_states_" in renamed:
        failures.append("the renamed-cache fixture still holds the old identifier")
    expect("a renamed cache is named for what it is", run(tree(root, "renamed", renamed, renamed)),
           1, needle="no range request directly before it")

    # Things that cannot be read are errors, not refusals and not passes.
    expect("a tree that does not exist", run(root / "nowhere"), 2, needle="could not be read")
    partial = root / "partial"
    (partial / FILES[0]).parent.mkdir(parents=True)
    (partial / FILES[0]).write_text(FIXED, encoding="utf-8")
    expect("a tree with one command processor missing", run(partial), 2, needle="could not be read")
    code = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True).returncode
    if code != 2:
        failures.append(f"no --source: expected exit 2, got {code}")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for f in failures:
        print(f"  {f}")
    sys.exit(1)
print(f"OK: the invariant is accepted where it holds ({1 + len(HARMLESS)} forms), the pin is "
      f"recognised, and {len(MUTATIONS)} ways of breaking it are each refused in both command "
      "processors")
