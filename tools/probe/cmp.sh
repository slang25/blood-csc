#!/bin/bash
# cmp.sh NAME [TABLE [N]]: compile NAME/NAME.rsp with Roslyn (once) and with ours, compare the files
cd ~/.cache/blood-csc/probe; n=$1; shift; dll=$(cat $n/dll); mkdir -p $n/ours $n/theirs
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
[ -f $n/theirs/$dll ] || DOTNET_ROLL_FORWARD=LatestMajor dotnet $R /noconfig /nologo @$n/$n.rsp /out:$PWD/$n/theirs/$dll 2>&1 | grep "error" | head -5 | cut -c1-250
rm -f $n/ours/$dll; systemd-run --user --scope -q -p MemoryMax=6G timeout 60 ../bin/csc @$n/$n.rsp /out:$PWD/$n/ours/$dll > $n/out.txt 2>&1; echo "$n exit $?"; head -${LINES_:-8} $n/out.txt | cut -c1-${W:-250}
[ -f $n/ours/$dll ] && [ -f $n/theirs/$dll ] && { cmp -s $n/ours/$dll $n/theirs/$dll && echo IDENTICAL; python3 "$(cat ../proj)/tools/pe.py" $n/ours/$dll $n/theirs/$dll "$@" | cut -c1-200 | grep "\(<--\|DIFF\|SAME\|^ \)"; }
exit 0
