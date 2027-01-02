#!/bin/bash
# all.sh [NAME ...]: compiles every program in src/ with both compilers, with and without a PDB, like a Debug build, and for
# .NET 11 too; says which are not the same. CSC=the compiler, or else the one that tools/pdb/all.sh builds.
T=$(dirname $(realpath $0)); H=~/.cache/blood-csc-exe; export T H CSC=${CSC:-$HOME/.cache/blood-csc-pdb/bin/csc} DOTNET_ROLL_FORWARD=LatestMajor
export R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore
mkdir -p $H; P=~/.local/share/dotnetup/dotnet/packs/Microsoft.NETCore.App.Ref
for v in 10 11; do ls $(ls -d $P/$v.0.[0-9]*/ref/net$v.0 | grep -v -- - | sort -V | tail -1)/*.dll | sed 's|^|/reference:|' > $H/net$v.rsp; done
one() {
  n=$1; form=$2; W=$H/w/$form-$n-$3; K=$H/kept/$form-$n-$3; mkdir -p $W $K
  case $form in plain) o="/optimize+ /debug-";; pdb) o="/optimize+ /debug:portable";; debug) o="/optimize- /debug+ /debug:portable";; win) o="/optimize+ /debug- /target:winexe";; esac
  cd $W; rm -f p.*; a="/noconfig /nologo /nostdlib+ /target:exe /deterministic+ /langversion:preview /warn:0 /highentropyva+ @$H/net${3}.rsp"
  if [ ! -f $K/p.dll ] || [ $T/src/$n.cs -nt $K/p.dll ]; then
    dotnet $R/csc.dll $a $o /out:$W/p.dll $T/src/$n.cs > $K/out 2>&1; mv p.* $K/ 2>/dev/null; touch $K/p.dll
  fi
  timeout 60 $CSC ${a#/noconfig } /roslyn:$R $o /out:$W/p.dll $T/src/$n.cs > out 2>&1
  [ -s p.dll ] || { echo "$form $n $3: FAILED $(grep -v warning out | head -1 | cut -c1-200)"; return; }
  s=same; for f in p.dll $(cd $K; ls p.pdb 2>/dev/null); do cmp -s $f $K/$f || s="$s, $f DIFF"; done
  echo "$form $n $3: $s"
}
export -f one
for n in ${*:-$(cd $T/src; ls *.cs | sed 's/\.cs$//')}; do for f in plain pdb debug; do echo $n $f 10; done; case $n in waits*|main2|main3) echo $n debug 11;; hello) echo $n win 10;; esac; done |
  xargs -P ${JOBS:-6} -L 1 bash -c 'one $0 $1 $2' | sort > $H/out.txt
echo "$(grep -c ': same$' $H/out.txt) of $(wc -l < $H/out.txt) the same"; grep -v ': same$' $H/out.txt
