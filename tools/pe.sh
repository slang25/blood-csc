#!/bin/bash
# pe.sh [TABLE [N]]: build csc, write the corpus as an assembly, compare it with Roslyn's; X=name compiles try/name.cs instead
export PATH=$HOME/.blood/bin:$PATH; C=~/.cache/blood-csc; cd "$(cat $C/proj)"; P=$PWD
if [ -z "$NOBUILD" ]; then
blood check --all-errors > $C/check.out 2>&1 || { head -${LINES_:-60} $C/check.out | cut -c1-240; exit 1; }
blood build --symbols -o $C/bin/csc 2>&1 | grep -v ^ok
fi
cd $C
if [ -n "$X" ]; then rm -f try/g.dll; ./try.sh try/$X.cs --groups 0 --show 0 > /dev/null; echo "$C/try/$X.cs" > try/files.txt; F=try/files.txt; O=try/o.dll; G=try/g.dll; else F=gold/files.txt; O=out.dll; G=gold/Microsoft.CodeAnalysis.CSharp.dll; fi
rm -f $O
if [ -n "$X" ]; then A="$(sed 's|^|/reference:|' refs.txt) /define:$(cat cs.sym) /nullable:enable /unsafe+ /optimize+ /highentropyva- /out:$C/try/o/g.dll $C/try/$X.cs"; O=try/o/g.dll; mkdir -p try/o; rm -f $O; else A="@gold/gold.rsp $(grep '^/keyfile' cs.rsp) /publicsign+ /out:$C/ours/Microsoft.CodeAnalysis.CSharp.dll"; O=ours/Microsoft.CodeAnalysis.CSharp.dll; mkdir -p ours; rm -f $O; fi
systemd-run --user --scope -q -p MemoryMax=6G timeout 60 setarch -R bin/csc $A > pe.out 2>&1; echo "exit $?"; head -${LINES_:-40} pe.out | cut -c1-300
[ -f $O ] && python3 $P/tools/pe.py $O $G "$@" | cut -c1-${W:-200} | grep "\(<--\|DIFF\|SAME\|^ \)"
