#!/bin/bash
# options.sh: compiles src/ (#line, line ends, imports, parts of a type) with several forms of the options, with both compilers in
# the same place, and compares all that comes out.
T=$(dirname $(realpath $0))
if [ $# = 0 ]; then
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
X
  exit
fi
H=~/.cache/blood-csc-pdb; O=$H/options; n=$1; shift; R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
mkdir -p $O/{w,r,o}/$n $O/w/$n/sub; rm -f $O/{r,o}/$n/*; cp $T/src/*.cs $O/w/$n; cd $O/w/$n
DOTNET_ROLL_FORWARD=LatestMajor dotnet $R -noconfig -nologo -nostdlib+ -unsafe+ -optimize+ -target:library -deterministic+ -langversion:preview -warn:0 @$H/r.rsp "$@" > $O/r/$n.txt 2>&1
mv $(find . -name '*.dll' -o -name '*.pdb') $O/r/$n/
setarch -R $H/bin/csc @$H/r.rsp /nullable:disable /unsafe+ /optimize+ /highentropyva- /langversion:preview "$@" > $O/o/$n.txt 2>&1 || tail -1 $O/o/$n.txt
mv $(find . -name '*.dll' -o -name '*.pdb') $O/o/$n/
diff -rq $O/r/$n $O/o/$n > /dev/null && echo "options $n: $(ls $O/r/$n | tr '\n' ' ')same" || echo "options $n: DIFF"
