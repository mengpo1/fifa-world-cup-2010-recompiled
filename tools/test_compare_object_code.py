#!/usr/bin/env python3
"""Tests of compare_object_code.py (reserve R-45).

Real objects, compiled here from one source in two folders, against a "SDK" header in two
folders of its own, with debug information and with __FILE__ in both the source and an inline
function of the header -- as the SDK's logging and assert macros put it in the generated code --
so that the two builds differ in their paths exactly as two trees of the port do. Same source,
same header, same flags: DIFFERENT in strings only without --path, IDENTICAL with the two folders
given. Then one thing at a time -- a header the source includes, a definition, an optimisation
flag, a constant, a path outside a string section, an object on one side only -- each must be
DIFFERENT, with the paths given.

Then the build as CMake really lays it out (F-107): the port's three targets in miniature -- an
executable that also compiles two sources of the SDK by absolute path, an object library, a
module -- configured by CMake and built by Ninja in two trees, against two SDK folders. It
reproduces the comparison of the owner's M5 build: the mandate's former command sees the
executable's own sources only and leaves the SDK's two unpaired on each side. Which objects are
paired, and every way of pairing them wrongly, is tested on it, and one changed byte in each kind
of content.

Needs a C and a C++ compiler, CMake and Ninja; without one the test fails rather than passing
unchecked.
"""

import os
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "compare_object_code.py"
failures = []

SOURCE = """#include "sdk.h"
static const int table[4] = {1, 2, 3, SDK_VALUE};
const char* generated_where(void) { return __FILE__; }
const char* generated_sdk_where(void) { return sdk_where(); }
const char* generated_message(void) { return "a message after the path"; }
int generated_function(int x) {
#ifdef EXTRA
  x += 7;
#endif
  return table[x & 3] * x + sdk_helper(x);
}
"""
HEADER = ("#define SDK_VALUE 4\nint sdk_helper(int);\n"
          "static inline const char* sdk_where(void) { return __FILE__; }\n")


def run(args, **environment):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                       env={**os.environ, **environment})
    return r.returncode, r.stdout + r.stderr


def expect(name, code, out, want_code, needle=None):
    if code != want_code:
        failures.append(f"{name}: expected exit {want_code}, got {code}\n      {out.strip()}")
    elif needle and needle not in out:
        failures.append(f"{name}: the output does not say '{needle}'\n      {out.strip()}")


def build(cc, folder, source=SOURCE, header=HEADER, flags=(), extra_object=False, sdk=None):
    """A build folder: src/ with the sources, obj/gen/ with the objects, compiled by absolute
    path so the debug information and __FILE__ hold the folder's own path; the header in a
    folder of its own, as the SDK's are in its store path."""
    src = folder / "src"
    src.mkdir(parents=True)
    sdk = sdk or folder.parent / f"sdk-of-{folder.name}" / "include"
    sdk.mkdir(parents=True, exist_ok=True)
    (sdk / "sdk.h").write_text(header, encoding="utf-8")
    (src / "gen.c").write_text(source, encoding="utf-8")
    names = ["gen"]
    if extra_object:
        (src / "more.c").write_text("int more(void) { return 1; }\n", encoding="utf-8")
        names.append("more")
    obj = folder / "obj" / "gen"
    obj.mkdir(parents=True)
    for name in names:
        r = subprocess.run([cc, "-c", "-g", "-O2", "-ffunction-sections", *flags,
                            "-I", str(sdk), "-o", str(obj / f"{name}.o"), str(src / f"{name}.c")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            failures.append(f"the fixture does not compile: {r.stderr.strip()}")
    return folder


# The port in miniature: the shape of pc/CMakeLists.txt and of the SDK's rexglue_setup_target and
# rexglue_configure_target at the pin, with synthetic sources.
CMAKELISTS = """cmake_minimum_required(VERSION 3.25)
project(port LANGUAGES CXX)
add_compile_options(-O2 -g -ffunction-sections)
include_directories(${SDK}/include)
add_library(port_recomp OBJECT generated/default/init.cpp generated/default/recomp.0.cpp)
add_executable(port src/main.cpp ${SDK}/share/sdk/entry.cpp ${SDK}/share/sdk/app.cpp)
target_link_libraries(port PRIVATE port_recomp)
add_library(port_module SHARED generated/module/recomp.0.cpp fixes/fix.cpp)
"""
PORT = {
    "src/main.cpp": "int recomp_value(int);\nint app();\n"
                    "int host() { return recomp_value(1) + app(); }\n",
    "generated/default/init.cpp": "int init_value = 7;\n",
    "generated/default/recomp.0.cpp": '#include "sdk.h"\nextern int init_value;\n'
                                      "int recomp_value(int x) { return x * init_value + 3; }\n"
                                      "const char* recomp_where() { return sdk_where(); }\n",
    "generated/module/recomp.0.cpp": "int module_table[3] = {1, 2, 3};\n"
                                     "int module_value(int x) { return module_table[x]; }\n",
    "fixes/fix.cpp": "const char* fix_where() { return __FILE__; }\n",
}
SDK = {
    "include/sdk.h": "inline const char* sdk_where() { return __FILE__; }\n",
    "share/sdk/entry.cpp": "int host();\nint main() { return host(); }\n",
    "share/sdk/app.cpp": "int app() { return 5; }\nconst char* app_where() { return __FILE__; }\n",
}
EXE = "CMakeFiles/port.dir"
RECOMP = "CMakeFiles/port_recomp.dir/generated/default/recomp.0.cpp.o"
MODULE = "CMakeFiles/port_module.dir/generated/module/recomp.0.cpp.o"


def write(folder, files, changes=None):
    for name, text in {**files, **(changes or {})}.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    return folder


def cmake_build(tree, sdk, changes=None):
    """The port's miniature in `tree`, against the SDK folder `sdk`; its build folder."""
    write(tree / "pc", {"CMakeLists.txt": CMAKELISTS, **PORT}, changes)
    for command in (["cmake", "-S", str(tree / "pc"), "-B", str(tree / "build"), "-G", "Ninja",
                     "-DCMAKE_BUILD_TYPE=Release", f"-DSDK={sdk}"],
                    ["cmake", "--build", str(tree / "build")]):
        r = subprocess.run(command, capture_output=True, text=True)
        if r.returncode != 0:
            failures.append(f"the CMake fixture does not build: {r.stdout}{r.stderr}")
    return tree / "build"


def flip(obj, prefix, at=0, table=False, bits=1):
    """Changes one byte of the first non-empty section named `prefix...`, or of its header."""
    data = bytearray(obj.read_bytes())
    shoff, = struct.unpack_from("<Q", data, 0x28)
    size, count, names = struct.unpack_from("<HHH", data, 0x3A)
    headers = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * size) for i in range(count)]
    for i, h in enumerate(headers):
        start = headers[names][4] + h[0]
        if data[start:data.index(0, start)].decode().startswith(prefix) and h[5]:
            data[(shoff + i * size if table else h[4]) + at] ^= bits
            obj.write_bytes(data)
            return
    failures.append(f"the fixture has no section {prefix} in {obj.name}")


def layout_tests(root):
    sdk_l = write(root / "store" / "aaaa-sdk-eleven", SDK)
    sdk_r = write(root / "store" / "bbbb-sdk-candidate-a", SDK)
    tree_l, tree_r = root / "current", root / "current-new"     # one name begins the other
    left, right = cmake_build(tree_l, sdk_l), cmake_build(tree_r, sdk_r)
    trees, sdks = ["--path", f"{tree_l}={tree_r}"], ["--path", f"{sdk_l}={sdk_r}"]
    both = [*trees, *sdks]

    def check(name, args, code, *needles, right=right, left=left):
        got, out = run([str(left), str(right), *args])
        for needle in needles or (None,):
            expect(name, got, out, code, needle)
        return out

    def copy(name, source=right):
        """A copy of a build folder, to change objects in: what is compared is its files."""
        return Path(shutil.copytree(source, root / "copies" / name))

    def sdk_object(build, name):
        return next(build.glob(f"{EXE}/**/{name}.cpp.o"))

    # --- the reported case ---
    check("the SDK's sources stay unpaired when its folder is not declared",
          ["--under", EXE, *trees], 1, "DIFFERENT: 4 object(s) on one side only, 0 of 1 pair(s)",
          "4 object(s) on the left, 4 on the right")
    check("--under the executable says what it leaves out", ["--under", EXE, *sdks], 0,
          "IDENTICAL: 3 object(s)", f"WITHIN {EXE} ONLY",
          "NOT looked at: 4 object(s) on the left, 4 on the right")
    out = check("the whole build, both folders declared, is identical", ["--complete", *both], 0,
                "IDENTICAL: 7 object(s)", "complete by its own build.ninja on both sides",
                "3 pair(s) in CMakeFiles/port.dir", "2 pair(s) in CMakeFiles/port_recomp.dir",
                "2 pair(s) in CMakeFiles/port_module.dir")
    if out.count("paired through a declared folder:") != 2 or str(root) in out:
        failures.append(f"the two SDK pairs are not listed, or a folder is printed\n      {out}")
    if out != check("the order of --path changes nothing", ["--complete", *trees, *sdks], 0):
        failures.append("the same comparison printed something else the second time")
    check("the two builds the other way round", ["--complete", "--path", f"{tree_r}={tree_l}",
          "--path", f"{sdk_r}={sdk_l}"], 0, "IDENTICAL: 7", left=right, right=left)

    # --- a real difference in each target, and what the former scope says of it ---
    for number, (name, changed) in enumerate({
            "generated/default/recomp.0.cpp": ("+ 3", "+ 4"),
            "generated/module/recomp.0.cpp": ("2, 3", "2, 9"),
            "fixes/fix.cpp": ("return __FILE__", 'return "x"')}.items()):
        other = cmake_build(root / f"changed-{number}", sdk_r,
                            {name: PORT[name].replace(*changed)})
        paths = ["--path", f"{tree_l}={root / f'changed-{number}'}", *sdks]
        check(f"a change of {name} is found", ["--complete", *paths], 1,
              "0 object(s) on one side only, 1 of 7", f"{name}.o", right=other)
        check(f"a change of {name} is outside the executable's folder", ["--under", EXE, *sdks],
              0, "WITHIN", right=other)
    sdk_x = write(root / "store" / "cccc-sdk", SDK,
                  {"share/sdk/app.cpp": SDK["share/sdk/app.cpp"].replace("5", "6")})
    other = cmake_build(root / "other-sdk", sdk_x)
    check("a change of a source of the SDK is found in its pair",
          ["--complete", "--path", f"{tree_l}={root / 'other-sdk'}", "--path",
           f"{sdk_l}={sdk_x}"], 1, "1 of 7", "<path 2>/share/sdk/app.cpp.o", right=other)

    # --- pairing is by name, whatever the contents ---
    other = copy("renamed")
    (other / RECOMP).rename((other / RECOMP).with_name("recomp.1.cpp.o"))
    check("an identical object under another name is never paired", both, 1,
          "DIFFERENT: 2 object(s) on one side only, 0 of 6", right=other)
    other = copy("swapped")
    a, b = sdk_object(other, "app"), sdk_object(other, "entry")
    a.rename(a.with_suffix(".tmp"))
    b.rename(a)
    a.with_suffix(".tmp").rename(b)
    check("two objects with each other's contents are two differences", ["--complete", *both], 1,
          "0 object(s) on one side only, 2 of 7", right=other)

    # --- missing and additional objects ---
    other = copy("missing")
    (other / MODULE).unlink()
    check("an object missing on one side", both, 1, f"only left: {MODULE}", right=other)
    check("an incomplete build", ["--complete", *both], 2, "not in the folder", MODULE,
          right=other)
    other_left = copy("missing-left", left)
    (other_left / MODULE).unlink()
    check("an object missing on BOTH sides is not a complete build", ["--complete", *both], 2,
          "not a complete build", left=other_left, right=other)
    extra_l, extra_r = copy("extra-left", left), copy("extra-right")
    for build_folder in (extra_l, extra_r):
        shutil.copy(build_folder / RECOMP, (build_folder / RECOMP).with_name("old.cpp.o"))
    check("an additional object on one side", both, 1, "only right:", right=extra_r)
    check("a left-over object on both sides is not the build's", ["--complete", *both], 2,
          "not declared by build.ninja", left=extra_l, right=extra_r)
    other = copy("no-record")
    (other / "build.ninja").unlink()
    check("--complete without the build's record", ["--complete", *both], 2, "build.ninja",
          right=other)
    check("--complete is of the whole build", ["--complete", "--under", EXE, *both], 2,
          "not allowed with")

    # --- the declared folders ---
    check("a folder no string and no name holds", ["--complete", *both, "--path",
          f"{root / 'nowhere'}={root / 'elsewhere'}"], 2, "justifies --path 3")
    quiet = {"fixes/fix.cpp": "int fix_value() { return 1; }\n"}     # no __FILE__ of the tree
    one, two = (cmake_build(root / name, sdk, quiet)
                for name, sdk in (("quiet", sdk_l), ("quiet-too", sdk_r)))
    check("a folder only the debug information holds", ["--complete", "--path",
          f"{root / 'quiet'}={root / 'quiet-too'}", *sdks], 2, "justifies --path 1",
          left=one, right=two)
    check("the same without it", ["--complete", *sdks], 0, "IDENTICAL: 7", left=one, right=two)
    check("one folder declared twice on the left", [*both, "--path", f"{sdk_l}={root / 'x'}"], 2,
          "ambiguous")
    check("two folders declared as the same one", [*both, "--path", f"{root / 'x'}={sdk_r}"], 2,
          "ambiguous")
    for bad in (f"{sdk_l}=", "store/a=store/b", f"{sdk_l}={sdk_l}/", f"{sdk_l}/../a={sdk_r}",
                f"/={sdk_r}"):
        check(f"--path {bad} is refused", ["--path", bad], 2, "expected" if "=" in bad and
              not bad.endswith("eleven/") else "the same")
    # The SDKs' folders declared as each other's parents would hide which SDK it was.
    crossed = cmake_build(root / "crossed", sdk_l)
    check("a right build made with the LEFT build's SDK is a difference",
          ["--complete", "--path", f"{tree_l}={root / 'crossed'}", *sdks], 1,
          "4 object(s) on one side only", right=crossed)
    mixed = copy("mixed")
    shutil.copy(crossed / RECOMP, mixed / RECOMP)
    check("one object that names the left SDK in its strings only is a difference",
          ["--complete", *both], 1, "0 object(s) on one side only, 1 of 7", "string(s) differ",
          right=mixed)
    neighbour = cmake_build(root / "current-new-er", sdk_r)
    check("a folder is not read inside one whose name it begins", ["--complete", *both], 1,
          "fixes/fix.cpp.o", "string(s) differ", right=neighbour)
    check("a build compared with itself", ["--complete"], 2, "one and the same file", right=left)
    linked = copy("linked")
    (linked / MODULE).unlink()
    os.symlink(left / MODULE, linked / MODULE)
    check("an object that is a link to the other side's", ["--complete", *both], 2,
          "one and the same file", right=linked)

    # --- one byte of each kind of content ---
    for what, name, section, at, table, needle in (
            ("the code", RECOMP, ".text._Z", 0, False, "section .text._Z"),
            ("the data", MODULE, ".data", 0, False, "section .data"),
            ("a relocation's place", RECOMP, ".rela.text._Z", 0, False, "section .rela.text._Z"),
            ("a relocation's type", RECOMP, ".rela.text._Z", 8, False, "section .rela.text._Z"),
            ("a relocation's addend", RECOMP, ".rela.text._Z", 16, False,
             "section .rela.text._Z"),
            ("the last symbol's size", MODULE, ".symtab", -8, False, "symbols"),
            ("a section's alignment", MODULE, ".data", 48, True, "section .data")):
        other = copy(what.replace(" ", "-").replace("'", ""))
        if at < 0:
            at += symtab_size(other / name)
        flip(other / name, section, at, table)
        check(f"one byte of {what}", ["--complete", *both], 1, "1 of 7", f"differs: {name}",
              needle, right=other)

    # An offset past what a file can hold, the top bit of its eight bytes set (R-132, R-136).
    other = copy("an-offset-no-file-holds")
    flip(other / MODULE, ".symtab", 31, table=True, bits=0x80)
    check("a section's offset that no file can hold", ["--complete", *both], 2,
          "CANNOT TELL", "malformed ELF", right=other)
    # The other ways an object can be malformed, each its own error in the reader (R-137).
    data = (right / MODULE).read_bytes()
    for what, broken in (
            ("cut before its section headers", data[:64]),
            ("whose section names are in no section", data[:0x3E] + b"\xfe\xff" + data[0x40:]),
            ("whose names never end", names_without_end(data))):
        other = copy(what.replace(" ", "-"))
        (other / MODULE).write_bytes(broken)
        check(f"an object {what}", ["--complete", *both], 2, "CANNOT TELL", "malformed ELF",
              right=other)

    # --- a folder is read at one place in a name, and whole ---
    moved = []
    for name, sdk in (("moved-left", sdk_l), ("moved-right", sdk_r)):
        moved.append(root / "moved" / name)
        for place in ("elsewhere", f"{EXE}/deeper"):
            folder = moved[-1] / place / str(sdk)[1:]
            folder.mkdir(parents=True)
            shutil.copy(left / RECOMP, folder / "x.o")
    check("a declared folder elsewhere in a name is not read", sdks, 1,
          "4 object(s) on one side only", left=moved[0], right=moved[1])
    check("a folder after another character of a name is not read", ["--complete", "--path",
          f"{root / 'prefixed-l'}={root / 'prefixed'}", *sdks], 1, "fixes/fix.cpp.o", "string(s) differ",
          left=cmake_build(root / "prefixed-l", sdk_l, {"fixes/fix.cpp":
              'const char* fix_where() { return "-I" __FILE__; }\n'}),
          right=cmake_build(root / "prefixed", sdk_r, {"fixes/fix.cpp":
              'const char* fix_where() { return "-I" __FILE__; }\n'}))
    odd_l, odd_r = root / "odd $ one", root / "odd $ and two"
    shutil.copytree(left, odd_l)
    shutil.copytree(right, odd_r)
    for folder in (odd_l, odd_r):         # an output whose name build.ninja has to escape
        shutil.copy(folder / RECOMP, folder / "a $b:c.o")
        with (folder / "build.ninja").open("a", encoding="utf-8") as f:
            f.write("build a$ $$b$:c.o $\n    | side.txt: phony\n")
    check("names that build.ninja escapes", ["--complete", *both], 0, "IDENTICAL: 8",
          left=odd_l, right=odd_r)

    # --- a pointer into a string that holds a folder ---
    for name, tail, code in (("the file's own name", "sizeof(__FILE__) - 8", 0),
                             ("a fixed number of characters", "12", 1)):
        source = {"fixes/fix.cpp": f"const char* fix_where() {{ return __FILE__ + ({tail}); }}\n"}
        slug = str(code)
        one = cmake_build(root / f"at-{slug}", sdk_l, source)
        two = cmake_build(root / f"at-{slug}-in-a-longer-folder", sdk_r, source)
        check(f"a pointer to {name} within __FILE__", ["--complete", "--path",
              f"{root / f'at-{slug}'}={root / f'at-{slug}-in-a-longer-folder'}", *sdks], code,
              "IDENTICAL" if code == 0 else "fixes/fix.cpp.o", left=one, right=two)


ONE, TWO = "/w/one", "/w/a/longer/two"          # declared, in the strings of the objects below
STRINGS = '.section .rodata.str1.1,"aMS",@progbits,1\n'
ASSEMBLED = {
    # name: (left, right or None for the same text with ONE read as TWO, exit status, words)
    "the same symbols, sections and strings": (
        STRINGS + f'.asciz "x"\n.asciz "{ONE}/f.c"\n.data\n.globl d\nd: .quad 1\n', None, 0,
        "IDENTICAL"),
    "two calls exchanged": (".text\n.globl a\na: .quad f\n.quad g\n.quad f\n",
                            ".text\n.globl a\na: .quad f\n.quad f\n.quad g\n", 1,
                            "section .rela.text differs"),
    "a weak symbol": (".data\n.globl d\nd: .quad 1\n", ".data\n.weak d\nd: .quad 1\n", 1,
                      "symbols"),
    "a hidden symbol": (".data\n.globl d\nd: .quad 1\n",
                        ".data\n.globl d\n.hidden d\nd: .quad 1\n", 1, "symbols"),
    "a function's symbol": (".data\n.globl d\n.type d,@object\nd: .quad 1\n",
                            ".data\n.globl d\n.type d,@function\nd: .quad 1\n", 1, "symbols"),
    "a symbol's value": (".data\n.globl d\nd: .quad 0\n.quad 0\n",
                         ".data\n.globl d\n.quad 0\nd: .quad 0\n", 1, "symbols"),
    "a symbol's section": (".data\n.globl d\nd: .quad 0\n.section .data.x,\"aw\"\n.quad 0\n",
                           ".data\n.quad 0\n.section .data.x,\"aw\"\n.globl d\nd: .quad 0\n",
                           1, "symbols"),
    "a section's flags": ('.section .x,"a"\n.quad 0\n', '.section .x,"aw"\n.quad 0\n', 1,
                          "section .x"),
    "a section's element size": ('.section .x,"aM",@progbits,8\n.quad 0,0\n',
                                 '.section .x,"aM",@progbits,16\n.quad 0,0\n', 1, "section .x"),
    "a section on one side": ('.section .x,"a"\n.quad 0\n', ".data\n", 1, "name or order"),
    "two sections exchanged": ('.section .x,"a"\n.quad 0\n.section .y,"a"\n.quad 0\n',
                               '.section .y,"a"\n.quad 0\n.section .x,"a"\n.quad 0\n', 1,
                               "name or order"),
    "the size of .bss": (".bss\n.zero 8\n", ".bss\n.zero 16\n", 1, "section .bss"),
    "two strings exchanged": (STRINGS + '.asciz "ab"\n.asciz "cd"\n',
                              STRINGS + '.asciz "cd"\n.asciz "ab"\n', 1, "2 string(s) differ"),
    "the alignment of strings": (STRINGS + '.asciz "ab"\n',
                                 STRINGS + '.balign 8\n.asciz "ab"\n', 1, "alignment"),
    "an unterminated string": (STRINGS + '.asciz "abc"\n', STRINGS + '.ascii "abc"\n', 2,
                               "does not end a string"),
    "a loaded section with a debug name": ('.section .debug_x,"a"\n.quad 1\n',
                                           '.section .debug_x,"a"\n.quad 2\n', 1, ".debug_x"),
    # Two sections of one name, as a compiler makes .text.startup and .group.
    "which of two sections of one name a pointer reaches": tuple(
        '.section .r,"a",@progbits,unique,1\nl1: .quad 1\n'
        '.section .r,"a",@progbits,unique,2\nl2: .quad 2\n'
        f".data\n.quad {label}\n" for label in ("l1", "l2")) + (1, ".rela.data"),
    "which of two sections of one name a symbol is in": (
        '.globl d\n.section .r,"a",@progbits,unique,1\nd: .quad 0\n'
        '.section .r,"a",@progbits,unique,2\n.quad 0\n',
        '.globl d\n.section .r,"a",@progbits,unique,1\n.quad 0\n'
        '.section .r,"a",@progbits,unique,2\nd: .quad 0\n', 1, "symbols"),
    "a section really named like the key of a second one": tuple(
        '.section .r,"a",@progbits,unique,1\n.quad 1\n.section .r,"a",@progbits,unique,2\n'
        f'.quad {n}\n.section ".r#2","a"\n.quad 3\n' for n in (2, 9)) + (1, "section .r#2"),
    "names that are not text": (".data\n.globl bad1\nbad1: .quad 1\n",
                                ".data\n.globl bad2\nbad2: .quad 1\n", 1, "symbols"),
    "the size of a symbol on a string": (
        STRINGS + '.globl s\ns: .asciz "abcdef"\n.size s,7\n',
        STRINGS + '.globl s\ns: .asciz "abcdef"\n.size s,3\n', 1, "symbols"),
    "the size of a symbol longer than its string": tuple(
        STRINGS + f'.globl s\ns: .asciz "abcdef"\n.size s,{n}\n' for n in (7, 9)) + (
        1, "symbols"),
    # A compiler gives a string's symbol the string's size, which a folder in it changes (R-136).
    "the size of a symbol on a whole string that holds the folder": (
        STRINGS + f'.globl s\ns: .asciz "{ONE}/f.c"\n.size s,.-s\n', None, 0, "IDENTICAL"),
    # As long as the string, but from a place within it: no whole string, so its size counts.
    "the size of a symbol that begins within a string": tuple(
        STRINGS + f'.globl s\n.asciz "{folder}/f.c"\n.set s,.-5\n.size s,{len(folder) + 5}\n'
        for folder in (ONE, TWO)) + (1, "symbols"),
    "the section another is tied to": tuple(
        '.section .t1,"a"\nl1: .quad 1\n.section .t2,"a"\nl2: .quad 2\n'
        f'.section .m,"ao",@progbits,{label}\n.quad 0\n' for label in (".t1", ".t2")) + (
        1, "section .m"),
    "the signature of a group": tuple(
        f'.weak a\n.weak b\n.section .g,"aG",@progbits,{label},comdat\na:\nb: .quad 0\n'
        for label in "ab") + (1, "section .group"),
    "a relocation of a loaded section with a debug name": tuple(
        f'.data\n.quad f\n.quad g\n.section .debug_x,"a"\n.quad {label}\n'
        for label in "fg") + (1, ".rela.debug_x"),
    # Pointers into a string that holds a folder: before it, after it, inside it, and to the
    # string that follows one that is the folder and nothing else.
    "a pointer before the folder": (
        STRINGS + f's: .asciz " in {ONE}/f.c"\n.data\n.quad s+1\n', None, 0, "IDENTICAL"),
    "a pointer after the folder": (
        STRINGS + f's: .asciz " in {ONE}/f.c"\n.data\n.quad s+{4 + len(ONE) + 1}\n',
        STRINGS + f's: .asciz " in {TWO}/f.c"\n.data\n.quad s+{4 + len(TWO) + 1}\n', 0,
        "IDENTICAL"),
    "a pointer inside the folder, as far from the end": (
        STRINGS + f's: .asciz "{ONE}/f.c"\n.data\n.quad s+{len(ONE) - 3}\n',
        STRINGS + f's: .asciz "{TWO}/f.c"\n.data\n.quad s+{len(TWO) - 3}\n', 1, ".rela.data"),
    "a pointer inside the folder, as far from the start": (
        STRINGS + f's: .asciz "{ONE}/f.c"\n.data\n.quad s+4\n', None, 1, ".rela.data"),
    "a string after one that is the folder": (
        STRINGS + f'.asciz "{ONE}"\nt: .asciz "next"\n.data\n.quad t\n', None, 0,
        "IDENTICAL"),
    # The addend of an x86-64 instruction; elsewhere four bytes back is what it says.
    "the same, relative to the program counter": (
        STRINGS + f'.asciz "{ONE}"\nt: .asciz "next"\n.data\n.long t-.-4\n', None,
        *((0, "IDENTICAL") if platform.machine() == "x86_64" else (1, ".rela.data"))),
    "a folder whose name begins with the declared one's": (
        STRINGS + f'.asciz "{ONE}-more/f.c"\n', None, 1, "string(s) differ"),
}

if platform.machine() == "x86_64":
    # Two local symbols of one name (SAME_NAME below makes them so): which one is meant.
    ASSEMBLED["which of two local symbols of one name"] = tuple(
        '.section .tdata,"awT",@progbits\nzz1: .long 1\nzz2: .long 2\n'
        f".data\n.long {label}@tpoff\n" for label in ("zz1", "zz2")) + (1, ".rela.data")
# Names no assembler writes, put in the finished objects.
SAME_NAME = {b"\0zz2\0": b"\0zz1\0", b"\0bad1\0": b"\0bad\xff\0", b"\0bad2\0": b"\0bad\xfe\0"}


def assembled_tests(root):
    """One thing at a time, written in assembly so that nothing else can change with it. Needs an
    assembler that knows `unique` sections: clang's, or GNU as 2.35 and later."""
    for number, (name, (one, two, code, words)) in enumerate(ASSEMBLED.items()):
        sides = []
        for side, text in (("left", one), ("right", two or one.replace(ONE, TWO))):
            folder = root / str(number) / side
            folder.mkdir(parents=True)
            # A string of each side holds its folder, so that --path is always justified.
            text += '.section .rodata.always,"aMS",@progbits,1\n' + (
                f'.asciz "{ONE if side == "left" else TWO}/always"\n')
            (folder / "x.s").write_text(text, encoding="utf-8")
            r = subprocess.run([cc, "-c", "-o", str(folder / "x.o"), str(folder / "x.s")],
                               capture_output=True, text=True)
            if r.returncode != 0:
                failures.append(f"{name}: the fixture does not assemble: {r.stderr.strip()}")
            else:
                data = (folder / "x.o").read_bytes()
                for old, new in SAME_NAME.items():
                    data = data.replace(old, new)
                (folder / "x.o").write_bytes(data)
            sides.append(str(folder))
        got, out = run([*sides, "--path", f"{ONE}={TWO}"])
        expect(name, got, out, code, words)


def names_without_end(data):
    """The object with its first section's name starting past the end of the file."""
    data = bytearray(data)
    shoff, = struct.unpack_from("<Q", data, 0x28)
    struct.pack_into("<I", data, shoff, 0xFFFFFFFF)
    return bytes(data)


def symtab_size(obj):
    """The size of an object's symbol table, to address its last entry from the end."""
    data = obj.read_bytes()
    shoff, = struct.unpack_from("<Q", data, 0x28)
    size, count = struct.unpack_from("<HH", data, 0x3A)
    return next(h[5] for h in (struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * size)
                               for i in range(count)) if h[1] == 2)


cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
if not cc:
    failures.append("a C compiler is needed to make the fixtures")
else:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        left = build(cc, root / "tree-one")
        right = build(cc, root / "a-longer-name-for-the-other-tree")

        def paths(other):
            return ["--path", f"{left}={other}",
                    "--path", f"{root / 'sdk-of-tree-one'}={root / ('sdk-of-' + other.name)}"]

        code, out = run([str(left), str(right)])
        expect("the same source in two folders differs in its path strings only", code, out, 1,
               "strings only")
        code, out = run([str(left), str(right), *paths(right)])
        expect("the same source in two folders, the folders given, is identical", code, out, 0,
               "IDENTICAL: 1 object(s)")
        code, out = run([str(left), str(right), "--path", f"{left}={right}"])
        expect("with the tree given but not the SDK's folder, the header's path still differs",
               code, out, 1, "string(s) differ")
        code, out = run([str(left), str(right), "--under", "obj/gen", *paths(right)])
        expect("--under limits the comparison to a subfolder", code, out, 0, "IDENTICAL")
        code, out = run([str(left), str(right), "--path", "no-equals-sign"])
        expect("a --path without '=' is a usage error", code, out, 2)

        header = build(cc, root / "header", header=HEADER.replace("4", "5"))
        code, out = run([str(left), str(header), *paths(header)])
        expect("identical sources over another SDK header are different", code, out, 1,
               "section .rodata")

        define = build(cc, root / "define", flags=("-DEXTRA",))
        code, out = run([str(left), str(define), *paths(define)])
        expect("identical sources under another definition are different", code, out, 1,
               "DIFFERENT")

        optimised = build(cc, root / "optimised", flags=("-O0",))
        code, out = run([str(left), str(optimised), *paths(optimised)])
        expect("identical sources under another optimisation level are different", code, out, 1,
               "DIFFERENT")

        constant = build(cc, root / "constant", source=SOURCE.replace("{1, 2, 3", "{1, 9, 3"))
        code, out = run([str(left), str(constant), *paths(constant)])
        expect("a changed constant is different", code, out, 1, "differs: obj/gen/gen.o")

        more = build(cc, root / "more", extra_object=True)
        code, out = run([str(left), str(more), *paths(more)])
        expect("an object on one side only is different", code, out, 1,
               "only right: obj/gen/more.o")

        message = build(cc, root / "message",
                        source=SOURCE.replace("a message after the path", "another message"))
        code, out = run([str(left), str(message), *paths(message)])
        expect("a string of code that differs is still different, the paths given", code, out, 1,
               "string(s) differ")

        # A path outside a string section (an initialised char array) is not rewritten.
        array = SOURCE + "char generated_path_array[] = __FILE__;\n"
        array_left = build(cc, root / "array-one", source=array)
        array_right = build(cc, root / "array-other-and-longer", source=array)
        code, out = run([str(array_left), str(array_right),
                         "--path", f"{array_left}={array_right}",
                         "--path", f"{root / 'sdk-of-array-one'}="
                                   f"{root / 'sdk-of-array-other-and-longer'}"])
        expect("a path in a data section is a difference, never rewritten", code, out, 1,
               "DIFFERENT")

        empty = root / "empty"
        empty.mkdir()
        code, out = run([str(left), str(empty)])
        expect("a folder without objects cannot be compared", code, out, 2, "no *.o")
        code, out = run([str(left), str(root / "nowhere")])
        expect("a missing folder cannot be compared", code, out, 2, "not a folder")

        # A target's name that is not UTF-8, printed where the output takes UTF-8 only, as in a
        # terminal: the verdict is still given (R-136).
        named = []
        for side, source in (("named-left", left), ("named-right", right)):
            named.append(root / side)
            folder = Path(os.fsdecode(os.fsencode(root / side) + b"/CMakeFiles/bad\xff.dir"))
            folder.mkdir(parents=True)
            shutil.copy(source / "obj" / "gen" / "gen.o", folder / "gen.o")
        code, out = run([*map(str, named), *paths(right)], PYTHONIOENCODING="utf-8:strict")
        expect("a name that is not text is printed, and the verdict given", code, out, 0,
               "1 pair(s) in CMakeFiles/bad\\udcff.dir")
        expect("the verdict after a name that is not text", code, out, 0, "IDENTICAL: 1")

        foreign = root / "foreign" / "obj" / "gen"
        foreign.mkdir(parents=True)
        (foreign / "gen.o").write_bytes(b"\xcf\xfa\xed\xfe" + bytes(60))   # a Mach-O magic
        code, out = run([str(left), str(root / "foreign")])
        expect("an object that is not ELF64 cannot be compared, never passes", code, out, 2,
               "not an ELF64")

missing = [tool for tool in ("cmake", "ninja", "c++") if not shutil.which(tool)]
if missing:
    failures.append(f"needed to make the fixtures of the build's layout: {', '.join(missing)}")
else:
    with tempfile.TemporaryDirectory() as d:
        layout_tests(Path(d).resolve())
        if cc:
            assembled_tests(Path(d).resolve() / "assembled")

if failures:
    print(f"FAILED: {len(failures)} case(s)")
    for failure in failures:
        print(f"   {failure}")
    sys.exit(1)
print("OK: objects are paired by name, one to one, over the whole build; they compare equal across "
      "folders only when their code, data, relocations and symbols are; and a header, a "
      "definition, a flag, an unpaired object or an unjustified --path is caught")
