#!/bin/bash
# il.sh NAME [compare_il options]: the method bodies of a probe, one by one
cd ~/.cache/blood-csc/probe; n=$1; shift; dll=$(cat $n/dll); T="$(cat ../proj)/tools"
[ -f $n/gold.il ] && [ $n/gold.il -nt $n/theirs/$dll ] || { grep -i '^/r[eference]*:' $n/$n.rsp | sed 's/^[^:]*://; s/"//g' > $n/refs.txt; grep '\.cs"\?$' $n/$n.rsp | tr -d '"' > $n/files.txt; { grep -i '^/define:' $n/$n.rsp | sed 's/^[^:]*://; s/"//g' | tr ',\n' ';;' ; } > $n/sym
 (cat $n/refs.txt; echo $PWD/$n/theirs/$dll) > $n/il-refs.txt; ../bin/csc il $n/il-refs.txt $n/gold.il > $n/il.out 2>&1 || cat $n/il.out; }
systemd-run --user --scope -q -p MemoryMax=6G timeout 60 ../bin/csc bodies $n/refs.txt $n/files.txt "$(cat $n/sym)" $n/o.il > $n/run.out 2>&1; echo "$n exit $?"; [ -n "$V" ] && head -$V $n/run.out | cut -c1-250
python3 $T/compare_il.py $n/o.il $n/gold.il --groups ${G:-0} --show ${S:-0} "$@" | cut -c1-${W:-170}
cut -f1 $n/o.il.bail | sort | uniq -c | sort -rn | head -${B:-15}
exit 0
