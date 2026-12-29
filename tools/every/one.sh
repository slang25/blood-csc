#!/bin/bash
# one.sh FILE: our messages against Roslyn's
cd ~/.cache/blood-csc/every
R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
refs=$(sed 's|^|/reference:|' ../refs.txt)
DOTNET_ROLL_FORWARD=LatestMajor dotnet $R -noconfig -nologo $refs /nostdlib+ /t:library /optimize+ /unsafe+ /out:/dev/shm/r.dll $1 2>&1 | sort -V > r.txt &
../bin/csc $refs /unsafe+ /optimize+ /highentropyva- /out:/dev/shm/o.dll $1 2>&1 | sort -V > o.txt; wait
diff <(sed 's/^[^(]*\///' r.txt) <(sed 's/^[^(]*\///' o.txt) | cut -c1-230
echo "roslyn $(wc -l < r.txt) ours $(wc -l < o.txt)"
