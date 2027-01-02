#!/bin/bash
# options.sh: compiles src/ (#line, line ends, imports, parts of a type) with several forms of the options, with both compilers in
# the same place, and compares all that comes out.
T=$(dirname $(realpath $0))
if [ $# = 0 ]; then
  [ -f $T/src/key.snk ] || python3 $T/key.py $T/src/key.snk || exit 1
  S="one.cs two.cs three.cs four.cs five.cs six.cs"
  xargs -P 5 -L 1 $T/options.sh <<X
portable /debug:portable /out:g.dll $S
none /out:g.dll $S
full /debug:full /out:g.dll $S
pdbonly /debug:pdbonly /out:g.dll $S
debug /debug /out:g.dll $S
off /debug:portable /debug- /out:g.dll $S
pdb /debug:portable /pdb:sub/other.pdb /out:g.dll $S
sub /debug:portable /out:sub/g.dll $S
dots /debug:portable /out:g.dll ./one.cs ../dots/two.cs three.cs
linked /debug:portable /sourcelink:link.json /out:g.dll $S
embed /debug:portable /embed /out:g.dll three.cs four.cs five.cs large.cs
some /debug:portable /embed:five.cs,link.json /embed:three.cs /out:g.dll $S
inside /debug:embedded /embed /sourcelink:link.json /out:g.dll three.cs four.cs five.cs large.cs
inside2 /debug:embedded /out:g.dll $S
signed /keyfile:key.snk /publicsign- /out:g.dll $S
signed2 /keyfile:key.snk /debug:embedded /out:g.dll $S
open /keyfile:key.snk /publicsign+ /debug:portable /out:g.dll $S
files /resource:link.json /resource:five.cs,other.name /resource:four.cs,third,private /out:g.dll $S
both /resource:link.json,a /keyfile:key.snk /publicsign- /debug:portable /subsystemversion:6.00 /out:g.dll $S
manifest /win32manifest:app.manifest /out:g.dll $S
refs /refout:r.dll /debug:portable /out:g.dll seen.cs $S
refs2 /refout:r.dll /define:FRIENDS /resource:link.json /out:g.dll seen.cs
refs3 /refout:r.dll /keyfile:key.snk /publicsign- /debug:embedded /optimize- /out:g.dll seen.cs
docs /doc:d.xml /debug:portable /out:g.dll docs.cs $S
docs2 /doc:d.xml /debug:portable /out:g.dll docs2.cs
rules /ruleset:rules.ruleset /debug:portable /out:g.dll $S
X
  exit
fi
H=~/.cache/blood-csc-pdb; O=$H/options; n=$1; shift; R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
mkdir -p $O/{w,r,o}/$n $O/w/$n/sub; rm -f $O/{r,o}/$n/*; cp $T/src/* $O/w/$n; cd $O/w/$n
# Both tell the version of the runtime that Roslyn runs on.
export DOTNET_ROLL_FORWARD=LatestMajor
dotnet $R -noconfig -nologo -nostdlib+ -unsafe+ -optimize+ -target:library -deterministic+ -langversion:preview -warn:0 @$H/r.rsp "$@" > $O/r/$n.txt 2>&1
mv $(find . -name '*.dll' -o -name '*.pdb' -o -name '*.xml') $O/r/$n/
setarch -R $H/bin/csc @$H/r.rsp /roslyn:$(dirname $R) /nullable:disable /unsafe+ /optimize+ /highentropyva- /langversion:preview "$@" > $O/o/$n.txt 2>&1 || tail -1 $O/o/$n.txt
mv $(find . -name '*.dll' -o -name '*.pdb' -o -name '*.xml') $O/o/$n/
[ -n "$(ls $O/r/$n)" ] && diff -rq $O/r/$n $O/o/$n > /dev/null && echo "options $n: $(ls $O/r/$n | tr '\n' ' ')same" || echo "options $n: DIFF"
