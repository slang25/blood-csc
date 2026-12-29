#!/bin/bash
# corpus.sh DIR DLL [TABLE [N]]: compile DIR/DIR.rsp with Roslyn (once) and with ours into DIR/ours, compare
cd ~/.cache/blood-csc; n=$1; dll=$2; shift 2; K="$(grep '^/keyfile' cs.rsp) /publicsign+"
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll; mkdir -p $n/ours $n/theirs
[ -f $n/theirs/$dll ] || DOTNET_ROLL_FORWARD=LatestMajor dotnet $R /noconfig /nologo @$n/$n.rsp $K /out:$PWD/$n/theirs/$dll | grep -v warning | head
rm -f $n/ours/$dll; systemd-run --user --scope -q -p MemoryMax=6G timeout 60 bin/csc @$n/$n.rsp $K /out:$PWD/$n/ours/$dll > $n/out.txt 2>&1; echo "exit $?"; head -${LINES_:-30} $n/out.txt | cut -c1-${W:-250}
[ -f $n/ours/$dll ] && { cmp -s $n/ours/$dll $n/theirs/$dll && echo IDENTICAL; python3 "$(cat proj)/tools/pe.py" $n/ours/$dll $n/theirs/$dll "$@" | cut -c1-200 | grep "\(<--\|DIFF\|SAME\|^ \)"; }
