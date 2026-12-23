#!/bin/sh
# one private temporary folder per test process
d=$(mktemp -d "${TMPDIR:-/tmp}/test.XXXXXXXX") || exit 99
TMPDIR=$d "$@"; s=$?
rm -rf "$d"; exit $s
