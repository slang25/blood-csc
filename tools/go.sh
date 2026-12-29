#!/bin/bash
# go.sh [try-name [lines]]: build, score the corpus, then compare one small file; stops at the first failure
C=~/.cache/blood-csc; cd $C
LINES_=40 ./run.sh > go.out 2>&1; r=$?; grep -v "^SLOW" go.out
[ $r = 0 ] && grep -q "^exit 0" go.out || exit 1
./cmp.sh --groups ${G:-12} --show ${S:-0}
[ -n "$1" ] && ./try.sh try/$1.cs --groups 0 --show 30 2>&1 | head -${2:-80}
exit 0
