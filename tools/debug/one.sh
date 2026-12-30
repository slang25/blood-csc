#!/bin/bash
# one.sh debug|plus KIND NAME: ours next to Roslyn's; are assembly and PDB the same? CSC=other compiler.
T=$(dirname $(realpath $0)); m=$1; k=$2; n=$3; H=~/.cache/blood-csc-debug/$m; O=$H/$k-$n; W=$H/w/$k-$n; $T/ref.sh $m $k $n
d=$(cat $O/dll); p=${d%.dll}.pdb; [ $m = debug ] && o=/optimize- || o=/optimize+
[ -f $O/theirs/$d ] || { echo "$m $k $n: none of Roslyn's"; exit; }
cd $(cat $O/folder); rm -f $O/ours/*
timeout 100 ${CSC:-~/.cache/blood-csc-debug/csc} @$O/rsp /debug+ /debug:portable $o /out:$W/$d > $O/ours/out 2>&1; r=$?
[ -f $W/$d ] || { echo "$m $k $n: FAILED $r $(grep -v warning $O/ours/out | head -1 | cut -c1-150)"; exit; }
mv $W/$d $W/$p $O/ours/
a=same; cmp -s $O/ours/$d $O/theirs/$d || a=DIFF
b=same; cmp -s $O/ours/$p $O/theirs/$p || b="PDB $(python3 $T/../pdb.py $O/ours/$p $O/theirs/$p 0 2>&1 | head -1 | cut -c1-120)"
echo "$m $k $n: $a $b"
