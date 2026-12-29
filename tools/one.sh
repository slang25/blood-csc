#!/bin/bash
# one.sh KIND NAME: compile one project with ours and compare it with Roslyn's kept assembly, byte for byte
cd ~/.cache/blood-csc; k=$1; n=$2; R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
run() { timeout 60 setarch -R bin/csc "$@"; }
case $k in
try)
  G=try/gold/$n; O=try/mine/$n; mkdir -p $G $O; F=try/$n.cs
  if [ ! -f $G/g.dll -a ! -f $G/none ] || [ $F -nt $G/stamp ]; then
    rm -f $G/none; [ -f try/r.rsp ] || sed 's|^|/reference:|' refs.txt > try/r.rsp
    DOTNET_ROLL_FORWARD=LatestMajor dotnet $R -noconfig -nologo -nostdlib+ -nullable:enable -unsafe+ -optimize+ -target:library -deterministic+ -langversion:preview -features:strict -debug- -nowarn:RSEXPERIMENTAL006,CS8019 -warn:0 -out:$G/g.dll @try/r.rsp $PWD/$F > $G/out.txt 2>&1 || { rm -f $G/g.dll; touch $G/none; }
    touch $G/stamp
  fi
  rm -f $O/g.dll; run $(sed 's|^|/reference:|' refs.txt) "/define:$(cat cs.sym)" /nullable:enable /unsafe+ /optimize+ /highentropyva- /out:$PWD/$O/g.dll $PWD/$F > $O/out.txt 2>&1; a=$O/g.dll; b=$G/g.dll; q=1;;
probe) cd probe; d=$(cat $n/dll); a=$PWD/$n/ours/$d; b=$PWD/$n/theirs/$d; rm -f $a; mkdir -p $n/ours; timeout 60 ../bin/csc @$n/$n.rsp /out:$a > $n/out.txt 2>&1;;
core) d=Microsoft.CodeAnalysis.dll; a=core/ours/$d; b=core/theirs/$d; rm -f $a; run @core/core.rsp $(grep '^/keyfile' cs.rsp) /publicsign+ /out:$PWD/$a > core/out.txt 2>&1;;
cs) d=Microsoft.CodeAnalysis.CSharp.dll; a=ours/$d; b=; rm -f $a; mkdir -p ours; run @gold/gold.rsp $(grep '^/keyfile' cs.rsp) /publicsign+ /out:$PWD/$a > pe.out 2>&1; sha256sum $a | grep -q ^7ba2cf60f0b97a2b && b=$a;;
esac
if [ -n "$b" ] && cmp -s $a $b; then echo "$n SAME"; else echo "$n DIFFERENT"; fi
