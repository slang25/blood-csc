#!/bin/bash
# nullreal.sh: our messages for Roslyn's own two assemblies; Roslyn's are kept in every/real-*.txt
cd ~/.cache/blood-csc; R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll; mkdir -p /dev/shm/o /dev/shm/r
for x in core:Microsoft.CodeAnalysis.dll gold:Microsoft.CodeAnalysis.CSharp.dll; do p=${x%%:*}; d=${x#*:}; K="$(grep '^/keyfile' cs.rsp) /publicsign+"
  [ -f every/real-$p.txt ] || DOTNET_ROLL_FORWARD=LatestMajor dotnet $R -noconfig @$p/$p.rsp $K /out:/dev/shm/r/$d 2>&1 | grep -E "(warning|error) " | sort -u > every/real-$p.txt
  bin/csc @$p/$p.rsp $K /out:/dev/shm/o/$d 2>&1 | grep -E "(warning|error) " | sort -u > every/ours-$p.txt
  echo "$p roslyn $(wc -l < every/real-$p.txt) ours $(wc -l < every/ours-$p.txt)"; diff <(sed 's/^.*src/src/' every/real-$p.txt) <(sed 's/^.*src/src/' every/ours-$p.txt) | grep '^[<>]' | cut -c1-220 > every/diff-$p.txt; wc -l < every/diff-$p.txt
done
