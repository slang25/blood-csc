#!/bin/bash
# intercept.sh: calls that `[InterceptsLocation]` of another file takes over, with both compilers; the files are named without
# their folders, as builds do. two.cs knows the hash of one.cs: change neither. Needs what all.sh makes.
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-exe; export DOTNET_ROLL_FORWARD=LatestMajor
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore
W=$H/w/intercept; mkdir -p $W/g $W/o; cd $T/intercept
for o in "/optimize+ /debug-" "/optimize- /debug:portable"; do
  a="/nologo /nostdlib+ /target:exe /deterministic+ /langversion:preview /nullable:enable /warn:0 /features:InterceptorsNamespaces=Gen @$H/net10.rsp $o /out:$W/o/p.dll one.cs two.cs"
  rm -f $W/o/* $W/g/*; dotnet $R/csc.dll /noconfig $a; mv $W/o/* $W/g/; ${CSC:-~/.cache/blood-csc-pdb/bin/csc} $a /roslyn:$R
  for f in $(ls $W/g); do cmp $W/o/$f $W/g/$f && echo "$o $f: same"; done
done
