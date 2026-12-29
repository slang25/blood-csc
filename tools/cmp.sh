#!/bin/bash
# cmp.sh [compare_il options]: compare the last run with gold
C=~/.cache/blood-csc; cd "$(cat $C/proj)"; python3 tools/compare_il.py $C/out-bodies.txt $C/gold/il.txt "$@" | cut -c1-${W:-190}
