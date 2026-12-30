#!/bin/bash
# ref.sh debug|plus try|probe|core|corpus NAME: Roslyn's version with /optimize- (debug) or /debug+ /optimize+ (plus), and its response file.
# Both compilers write to w/, because the path of the PDB is in the DLL.
m=$1; k=$2; n=$3; H=~/.cache/blood-csc-debug/$m; O=$H/$k-$n; W=$H/w/$k-$n; B=~/.cache/blood-csc; mkdir -p $O/theirs $O/ours $W
[ $k = try ] && s=$B/try/$n.cs || s=$O/dll
[ -f $O/theirs/done ] && [ ! $s -nt $O/theirs/done ] && exit
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore; export DOTNET_ROLL_FORWARD=LatestMajor
[ $m = debug ] && o=/optimize- || o=/optimize+
not='^[-/]\(debug\|optimize\|o\)\([-+:]\|\s*$\)'; cd $B
case $k in
  try) dll=g.dll; { sed 's|^|/reference:|' refs.txt; printf '/target:library\n/deterministic+\n/nullable:enable\n/unsafe+\n/langversion:preview\n/define:%s\n' "$(cat cs.sym)"; echo $s; } > $O/rsp;;
  probe) cd probe; dll=$(cat $n/dll); grep -v "$not" $n/$n.rsp > $O/rsp;;
  core) dll=Microsoft.CodeAnalysis.dll; { grep -v "$not" core/core.rsp; grep '^/keyfile' cs.rsp; echo /publicsign+; } > $O/rsp;;
  corpus) dll=Microsoft.CodeAnalysis.CSharp.dll; { grep -v "$not" gold/gold.rsp; grep '^/keyfile' cs.rsp; echo /publicsign+; } > $O/rsp;;
esac
echo /skipanalyzers+ >> $O/rsp; echo $dll > $O/dll; pwd > $O/folder; rm -f $O/theirs/*
{ dotnet $R/csc.dll /shared:blood-csc-debug /keepalive:60 /noconfig /nologo @$O/rsp /debug+ /debug:portable $o /out:$W/$dll > $O/theirs/out 2>&1; } 2>/dev/null  # it crashes on two files
mv $W/* $O/theirs/ 2>/dev/null; touch $O/theirs/done
