#!/bin/bash
# run.sh FOLDER [CASE...]: small sources with awkward analyzers and generators, by Roslyn and by FOLDER/csc, with and
# without a server. Everything has to be the same: the exit code, what is printed, the assembly and the PDB.
# OURS: options for ours only. With `/aot+`, all are run by a library made ahead of time, of FOLDER/cases/aot.rsp. Where
# in an analyzer it was that something was thrown is left out then, as machine code does not know the lines.
W=$(readlink -f "$1"); shift; here=$(dirname "$(readlink -f "$0")"); d=$W/cases; mkdir -p $d; export DOTNET_ROLL_FORWARD=LatestMajor
R=${ROSLYN:-~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore}
if [ $here/Cases.cs -nt $d/a/Cases.dll ]; then dotnet build $here/Cases.csproj -c Release -o $d/a --artifacts-path $d/obj --disable-build-servers -v q -nologo -clp:NoSummary 2>&1 | grep -E 'error|warn' | sort -u | head; fi
[ -f $d/a/Cases.dll ] || exit 1
printf '/analyzer:%s\n/roslyn:%s\n' $d/a/Cases.dll $R > $d/aot.rsp
pack=$(ls -d "$(dirname "$(readlink -f "$(command -v dotnet)")")"/packs/Microsoft.NETCore.App.Ref/*/ref/net* | sort -V | tail -1)
ls $pack/*.dll | sed 's|^|/reference:|' > $d/r.rsp; printf '/target:library\n/optimize+\n/deterministic+\n/debug:portable\n/nullable:enable\n/highentropyva+\n/langversion:preview\n' >> $d/r.rsp
OURS=${OURS:-/aot-}; only="$*"; A=/analyzer:$d/a/Cases.dll; SETUP=; all=()
# try NAME OPTIONS: the source comes on stdin; four at a time
try() {
  local n=$1; shift; [ -z "$only" ] || [[ " $only " == *" $n "* ]] || { cat > /dev/null; return; }
  local t=$d/t/$n; rm -rf "${t:?}"; mkdir -p $t/out $t/roslyn $t/here $t/server; cat > $t/$n.cs; all+=($t/result)
  while [ "$(jobs -rp | wc -l)" -ge 4 ]; do wait -n; done
  run "$n" "$SETUP" "$@" > $t/result &
}
run() {
  local n=$1 t=$d/t/$1 o what=ok; cd $t || exit 1; eval "$2"; shift 2; local options=("$@")
  one() { local to=$1; shift; "$@" @$d/r.rsp $n.cs /out:$t/out/$n.dll "${options[@]}" > $t/$to/text 2>&1; echo "exit $?" >> $t/$to/text; mv $t/out/* $t/$to/ 2> /dev/null; [[ $OURS != */aot+* ]] || sed -i '/^   at /d' $t/$to/text; sort -o $t/$to/text $t/$to/text; }
  one roslyn dotnet $R/csc.dll /noconfig /nologo; one here $W/csc /roslyn:$R $OURS; one server $W/csc /roslyn:$R /shared $OURS
  for o in here server; do diff -r $t/roslyn $t/$o > $t/$o.diff || { what="DIFFERENT $o"; break; }; done
  echo "$n: $what ($(grep -x "exit [0-9]*" $t/roslyn/text), $(($(wc -l < $t/roslyn/text) - 1)) messages)"; [ "$what" = ok ] || head -${LINES_:-12} $t/$o.diff | cut -c1-400
}
try plain $A <<< 'class A { }'
try poor $A <<< 'class Poor { } class PoorToo { }'
try bad $A <<< 'class Bad { }'
try quiet $A <<< 'class Quiet { } class Off { }'
try off-on $A /warnaserror+:T004 <<< 'class Off { }'
try as-error $A /warnaserror+ <<< 'class Poor { }'
try not-as-error $A /warnaserror+ /warnaserror-:T002 <<< 'class Poor { }'
try silenced $A /nowarn:T002 <<< 'class Poor { }'
try pragma $A <<< $'#pragma warning disable T002\nclass Poor { }\n#pragma warning restore T002\nclass PoorToo { }'
try attribute $A <<< $'[System.Diagnostics.CodeAnalysis.SuppressMessage("Test", "T002")] class Poor { }\nclass PoorToo { }'
try no-place $A <<< 'class Count { }'
try throws $A <<< 'class Throws { }'
try skipped $A /skipanalyzers+ <<< 'class Bad { }'
try suppressed $A <<< $'// calmCS0169 calmCS8618\nclass A { int x; public string S; }'
try suppressed-some $A <<< $'// calmCS0169\nclass A { int x; public string S; }'
try suppressed-own $A <<< $'// calmT002\nclass Poor { int x; }'
try suppressed-error $A /warnaserror+ <<< $'// calmCS0169\nclass A { int x; }'
try suppressed-skipped $A /skipanalyzers+ <<< $'// calmCS0169\nclass A { int x; }'
try our-error $A <<< 'class Bad { int M() => ""; }'
try our-syntax $A <<< 'class Bad { int M() => 1 }'
try uses-made $A <<< 'class A { GeneratedMarker? m = null; object? M() => m; }'
try made-wrong $A <<< 'class WrongText { }'
try made-error $A <<< 'class NoText { }'
try generator-throws $A <<< 'class GeneratorThrows { }'
try generator-throws-error $A /warnaserror+ <<< 'class GeneratorThrows { }'
SETUP='printf "hello\n" > Hello.txt; printf "is_global = true\nbuild_property.RootNamespace = My.Root\n[%s/Hello.txt]\nbuild_metadata.AdditionalFiles.Kind = greeting\n" $PWD > g.editorconfig'
try additional $A /additionalfile:Hello.txt /analyzerconfig:g.editorconfig <<< 'class A { string M() => Hello.Text + Hello.Kind + Hello.Root; }'
SETUP='printf "root = true\n[*.cs]\ndotnet_diagnostic.T002.severity = error\ndotnet_diagnostic.T004.severity = warning\ndotnet_diagnostic.T001.severity = none\n" > .editorconfig'
try severities $A /analyzerconfig:.editorconfig <<< 'class Poor { } class Off { } class Bad { }'
SETUP='printf "root = true\n[*.cs]\ngenerated_code = true\n" > .editorconfig'
try says-generated $A /analyzerconfig:.editorconfig <<< 'class Poor { }'
SETUP=
try missing /analyzer:not-there.dll <<< 'class A { }'
SETUP='echo hello > text.dll'; try not-an-assembly /analyzer:text.dll <<< 'class A { }'
SETUP=; try no-analyzers-in /analyzer:$pack/System.Runtime.dll <<< 'class A { }'
SETUP='mkdir made'; try writes-files $A /generatedfilesout:made <<< 'class A { }'; SETUP=
try full-paths $A /fullpaths <<< 'class Poor { int x; }'
try inside $A <<< 'class Poor { int x; void M() { int y; } }'
try declared-wrong $A <<< 'class Poor { Nothing x; }'
try no-pdb $A /debug- <<< 'class A { }'
wait; cat "${all[@]}"; bad=$(cat "${all[@]}" | grep -c ': DIFFERENT'); echo "${#all[@]} cases, $bad different"; [ $bad = 0 ]
