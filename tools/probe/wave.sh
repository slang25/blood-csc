#!/bin/bash
# wave.sh NAMES: one line for each probe: does it compile, are its bodies right, is the file identical
cd ~/.cache/blood-csc/probe
for p in $@; do [ -s $p/dll ] || { echo "$p: not built"; continue; }
r=$(./cmp.sh $p 2>&1); id=$(echo "$r" | grep -c IDENTICAL); b=$(B=0 ./il.sh $p | grep "bodies identical"); echo "$p | $(echo "$r" | sed -n 1p) | $(grep -h "errors:" $p/out.txt | cut -c1-90) | $b | file $([ $id = 1 ] && echo IDENTICAL || echo differs) $(stat -c %s $p/theirs/$(cat $p/dll) 2>/dev/null)"; done
