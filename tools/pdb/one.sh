#!/bin/bash
# one.sh try|real NAME [pdb]: compile with ours, say whether it is what Roslyn wrote
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-pdb; B=~/.cache/blood-csc; k=$1; n=$2; p=$3; cd $H
D=""; o=on; [ -n "$p" ] && { D="/debug:portable"; o=op; }
mkdir -p $o/$n; rm -f $o/$n/*.dll $o/$n/*.pdb
W=$H/$o/$n; [ -n "$p" ] && W=$H/w/$n; mkdir -p $W
if [ $k = try ]; then
  setarch -R timeout 60 bin/csc @$H/r.rsp /define:$(cat $B/cs.sym) /nullable:enable /unsafe+ /optimize+ /highentropyva- /langversion:preview $D /out:$W/g.dll $H/try/$n.cs > $o/$n/out.txt 2>&1
  G=gn/$n.dll; O=$o/$n/g.dll; [ -n "$p" ] && G=gp/$n/g.dll
else
  case $n in
    corpus) cd $B; dll=Microsoft.CodeAnalysis.CSharp.dll; A="@gold/gold.rsp $(grep '^/keyfile' cs.rsp) /publicsign+"; G=gold/$dll;;
    core) cd $B; dll=Microsoft.CodeAnalysis.dll; A="@core/core.rsp $(grep '^/keyfile' cs.rsp) /publicsign+"; G=core/theirs/$dll;;
    *) cd $B/probe; dll=$(cat $n/dll); A="@$n/$n.rsp"; G=$n/theirs/$dll;;
  esac
  G=$PWD/$G; [ -n "$p" ] && G=$H/real/$n/$dll; O=$H/$o/$n/$dll
  setarch -R timeout 100 $H/bin/csc $A $D /out:$W/$dll > $H/$o/$n/out.txt 2>&1
  cd $H
fi
[ -n "$p" ] && mv $W/* $H/$o/$n/ 2>/dev/null
[ -f $O ] || { echo "$n: FAILED $(tail -1 $o/$n/out.txt | cut -c1-150)"; exit; }
r=same; cmp -s $O $G || r=DIFF
if [ -n "$p" ]; then q=same; cmp -s ${O%.dll}.pdb ${G%.dll}.pdb || q="PDB $(python3 $T/../pdb.py ${O%.dll}.pdb ${G%.dll}.pdb 0 2>&1 | head -1 | cut -c1-120)"; r="$r $q"; fi
echo "$n: $r"
