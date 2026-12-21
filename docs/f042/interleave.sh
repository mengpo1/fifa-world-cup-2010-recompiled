#!/bin/bash
# Shows the interleaving itself: the unmodified test binary under strace, the write-only case held
# between its last close and its re-opening of the file, a neighbour run in that window.
# usage: interleave.sh UNIT_TESTS STRACE OUT
exe=$1; strace=$2; out=$3; mkdir -p "$out"
W='OpenExisting write-only handle writes at the requested offset'
N='OpenExisting read-only handle reads'
for mode in truncated removed alone; do
  t=$(mktemp -d); f=$t/rexglue_filesystem_test_0.bin
  # third open of the file by this process is the reader's: delay its entry by 400 ms
  TMPDIR=$t "$strace" -f -ttt -o "$out/$mode.writer.trace" -P "$f" -e trace=openat,open,unlink,unlinkat,write,pwrite64,read,pread64,close \
     -e inject=openat:delay_enter=400000:when=3 "$exe" "$W" > "$out/$mode.writer.txt" 2>&1 &
  w=$!
  sleep 0.25
  case $mode in
    # neighbour opens with "wb" and is held just after, before it writes: the file is empty
    truncated) TMPDIR=$t "$strace" -f -ttt -o "$out/$mode.neighbour.trace" -P "$f" -e trace=openat,open,unlink,unlinkat,write,read,pread64,close \
       -e inject=openat:delay_exit=600000:when=1 "$exe" "$N" > "$out/$mode.neighbour.txt" 2>&1;;
    # neighbour runs whole and deletes the file
    removed) TMPDIR=$t "$strace" -f -ttt -o "$out/$mode.neighbour.trace" -P "$f" -e trace=openat,open,unlink,unlinkat,write,read,pread64,close "$exe" "$N" > "$out/$mode.neighbour.txt" 2>&1;;
  esac
  wait $w; echo "$mode: write-only case exit $?  $(grep -oE '_test.cpp:[0-9]+: FAILED' "$out/$mode.writer.txt" | tr '\n' ' ')"
  rm -rf "$t"
done
