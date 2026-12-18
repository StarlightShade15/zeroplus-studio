#!/bin/bash
set -eu
cd "$(dirname "$0")"
"${CLANG:-clang}" -target bpfel -O2 -g -fdebug-prefix-map="$PWD"=. -c studio.bpf.c -o studio.o
bpftool gen skeleton studio.o >/dev/null
test "$(grep -abo ZDPM studio.o|wc -l)" = 1
