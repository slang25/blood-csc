#!/bin/bash
# ref.sh try|real NAME: Roslyn's version of try/NAME.cs without and with a PDB, or of a real project with one.
# Both compilers write to w/NAME, because the path of the PDB is in the DLL.
H=~/.cache/blood-csc-pdb; B=~/.cache/blood-csc; n=$2; cd $H
R="dotnet $HOME/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll -noconfig -nologo"
export DOTNET_ROLL_FORWARD=LatestMajor
if [ $1 = try ]; then
  A="-nostdlib+ -nullable:enable -unsafe+ -optimize+ -target:library -deterministic+ -langversion:preview -features:strict -warn:0 -nowarn:RSEXPERIMENTAL006,CS8019 -define:$(cat $B/cs.sym) @r.rsp $H/try/$n.cs"
  [ gn/$n.dll -nt try/$n.cs ] || { mkdir -p gn/$n; $R $A -debug- -out:gn/$n/g.dll && mv gn/$n/g.dll gn/$n.dll; }
  [ gp/$n/g.pdb -nt try/$n.cs ] || { mkdir -p gp/$n w/$n; $R $A -debug:portable -out:$H/w/$n/g.dll -pdb:$H/w/$n/g.pdb && mv w/$n/g.* gp/$n/; }
  exit
fi
[ -d real/$n ] && exit
case $n in
  corpus) cd $B; dll=Microsoft.CodeAnalysis.CSharp.dll; A="@gold/gold.rsp $(grep '^/keyfile' cs.rsp) /publicsign+";;
  core) cd $B; dll=Microsoft.CodeAnalysis.dll; A="@core/core.rsp $(grep '^/keyfile' cs.rsp) /publicsign+";;
  *) cd $B/probe; dll=$(cat $n/dll); A="@$n/$n.rsp";;
esac
mkdir -p $H/w/$n; $R $A -debug:portable -out:$H/w/$n/$dll -pdb:$H/w/$n/${dll%.dll}.pdb || exit 1
mkdir -p $H/real/$n; mv $H/w/$n/$dll $H/w/$n/${dll%.dll}.pdb $H/real/$n/
