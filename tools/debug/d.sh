#!/bin/bash
# d.sh debug|plus KIND NAME [options of compare_il.py]: after one.sh, the bodies that differ, then the PDB's methods that do.
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-debug; O=$H/$1/$2-$3; d=$(cat $O/dll); C=${CSC:-$H/csc}; shift 3; cd $(cat $O/folder)
for w in ours theirs; do { sed -n 's/^[-/]\(r\|reference\)://p' $O/rsp | tr -d '"'; echo $O/$w/$d; } > $O/$w/refs; $C il $O/$w/refs $O/$w/il; done
python3 $T/../compare_il.py $O/ours/il $O/theirs/il "$@"; python3 $T/../pdb.py $O/ours/${d%.dll}.pdb $O/theirs/${d%.dll}.pdb ${N:-5} | cut -c1-${WIDTH:-180}
