#!/bin/bash
# one.sh NAME FOLDER [OPTION...]: a probe project with its analyzers and generators, by Roslyn (once) and by FOLDER/csc.
# Compares the assembly, the PDB and what was printed. OURS: options for ours only, such as /shared.
n=$1; W=$2; shift 2; d=$W/$n; mkdir -p $d/ours $d/theirs $d/to; here=$(dirname "$(readlink -f "$0")")
export DOTNET_ROLL_FORWARD=LatestMajor
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore
base=$(python3 "$here/args.py" $n $d/$n.rsp /fullpaths /debug:portable "$@") || { echo "$n: $base"; exit 1; }
dll=$(cat ~/.cache/blood-csc/probe/$n/dll); cd "$base" || exit 1
# both write to one place, as the path of the PDB is in the assembly
if ! cmp -s $d/$n.rsp $d/theirs/rsp; then
  rm -f $d/theirs/* $d/to/*; dotnet $R/csc.dll /noconfig /nologo @$d/$n.rsp /out:$d/to/$dll > $d/theirs/out 2>&1; echo $? > $d/theirs/code; mv $d/to/* $d/theirs; cp $d/$n.rsp $d/theirs/rsp
fi
rm -f $d/ours/* $d/to/*; /usr/bin/time -o $d/ours/time -f '%e s, %U+%S CPU, %M KB' timeout 100 $W/csc $OURS @$d/$n.rsp /roslyn:$R /out:$d/to/$dll > $d/ours/out 2> $d/ours/err; echo $? > $d/ours/code; mv $d/to/* $d/ours 2> /dev/null
same() { [ -f $1 ] && [ -f $2 ] && if cmp -s $1 $2; then echo same; else echo DIFFERENT; fi || { [ -f $1 ] || [ -f $2 ] && echo MISSING || echo none; }; }
# Some generators do not write the same twice, or not in the same order. Then Roslyn gets the files that ours wrote, as
# sources in our order.
again=
if [ -f $d/ours/$dll ] && [ -f $d/theirs/$dll ] && ! cmp -s $d/ours/$dll $d/theirs/$dll; then
  rm -rf $d/gen $d/again $d/to/*; mkdir -p $d/again/ours $d/again/theirs; pdb=${dll%.dll}.pdb
  $W/csc @$d/$n.rsp /roslyn:$R /skipanalyzers+ /generatedfilesout:$d/gen /out:$d/to/$dll > $d/again/ours/out 2>&1; mv $d/to/* $d/again/ours
  python3 "$here/../pdb.py" $d/again/ours/$pdb | sed -nE "s|^document [0-9]+ ($d/gen/.*\.cs) [0-9a-f]{8} .*|\1|p" > $d/order
  { grep -v '^/analyzer:' $d/$n.rsp; sed 's|.*|"&"\n/embed:"&"|' $d/order; } > $d/again.rsp
  dotnet $R/csc.dll /noconfig /nologo @$d/again.rsp /out:$d/to/$dll > $d/again/theirs/out 2>&1; mv $d/to/* $d/again/theirs
  again="; from our $(wc -l < $d/order) generated files: $(python3 "$here/alike.py" $d/again/ours/$dll $d/again/theirs/$dll $d/gen 2>&1 | tail -1)"
fi
sort -u $d/theirs/out > $d/a; sort -u $d/ours/out > $d/b
echo "$n: exit $(cat $d/ours/code) and $(cat $d/theirs/code); assembly $(same $d/ours/$dll $d/theirs/$dll); PDB $(same $d/ours/${dll%.dll}.pdb $d/theirs/${dll%.dll}.pdb); messages $(comm -12 $d/a $d/b | wc -l) same, $(comm -13 $d/a $d/b | wc -l) only ours, $(comm -23 $d/a $d/b | wc -l) only Roslyn's$again; $(cat $d/ours/time) $(head -c 300 $d/ours/err)"
