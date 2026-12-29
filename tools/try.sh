#!/bin/bash
# try.sh FILE.cs [compare_il options]: compile one file with Roslyn and with ours, compare the IL
C=~/.cache/blood-csc; f=$(realpath "$1"); shift; cd $C; mkdir -p try; P="$(cat proj)"
{ sed 's|^|/reference:|' refs.txt > try/r.rsp
DOTNET_ROLL_FORWARD=LatestMajor dotnet ${CSC:-/home/stu/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll} -noconfig -nologo -nostdlib+ -nullable:enable -unsafe+ -optimize+ -target:library -deterministic+ -langversion:preview -features:strict -debug- -nowarn:RSEXPERIMENTAL006,CS8019 -warn:0 -out:try/g.dll @try/r.rsp "$f" || exit 1
(cat refs.txt; echo $C/try/g.dll) > try/il-refs.txt
bin/csc il try/il-refs.txt try/g.il > try/il.out 2>&1 || { cat try/il.out; exit 1; }; }
echo "$f" > try/files.txt
bin/csc bodies refs.txt try/files.txt "$(cat cs.sym)" try/o.il > try/run.out 2>&1; echo "exit $?"; tail -${LINES_:-3} try/run.out
cat try/o.il.bail
python3 "$P/tools/compare_il.py" try/o.il try/g.il "$@" | cut -c1-${W:-170}
exit 0
