#!/usr/bin/env bash
# Checks a file that is copied to the output only if it is newer, and that has a target path of its own, so that
# nothing but MSBuild's list of what to copy names it.
#
#     accel/verify_copies.sh FOLDER WORK
#
# FOLDER holds the stand-in (accel/build.sh), and WORK is a folder to make. The file is edited after builds in which it
# did not have to be copied, and lost from the output after such a build. Then two targets copy files that are the same to
# one place, and each of the files is edited. After each build the output has to hold what MSBuild puts there.
set -uo pipefail
tool=$(cd "$1" && pwd)
mkdir "${2:?a folder to make}" && cd "$2" || exit 2
export NuGetAudit=false
wrong=0
real() { BLOOD_DOTNET=off dotnet build A/A.csproj > /dev/null; }
ours() {
    PATH=$tool:$PATH XDG_CACHE_HOME=$PWD/cache BLOOD_DOTNET=explain dotnet build A/A.csproj 2>&1 > /dev/null | grep -m1 "recording\|replayed\|took over"
    if cmp -s A/data/x.txt A/bin/Debug/net10.0/d/x.txt; then echo "  RIGHT $1"; else echo "  WRONG $1"; wrong=1; fi
}
mkdir -p A/data
cat > A/A.csproj <<'E'
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <ItemGroup><ContentWithTargetPath Include="data/x.txt" CopyToOutputDirectory="PreserveNewest" TargetPath="d/x.txt" /></ItemGroup>
</Project>
E
echo 'class C { }' > A/C.cs
echo one > A/data/x.txt
for first in nobody dotnet; do
    echo "built before by $first"
    rm -rf A/bin A/obj A/D.cs cache
    [ $first = nobody ] || real
    ours "first"
    echo "$first 1" > A/data/x.txt; ours "edited"
    echo 'class D { }' > A/D.cs; ours "a new source"
    echo "$first 2" > A/data/x.txt; ours "edited after that"
    ours "nothing"
done
export MSBuildProbe=1; ours "another environment, with nothing to copy"
rm A/bin/Debug/net10.0/d/x.txt; ours "lost after that"

echo "two files for one place"
mkdir B
cat > B/B.csproj <<'E'
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>
  <Target Name="One" AfterTargets="CopyFilesToOutputDirectory"><Copy SourceFiles="one.txt" DestinationFiles="$(OutDir)x.txt" SkipUnchangedFiles="true" /></Target>
  <Target Name="Two" AfterTargets="One"><Copy SourceFiles="two.txt" DestinationFiles="$(OutDir)x.txt" SkipUnchangedFiles="true" /></Target>
</Project>
E
echo 'class C { }' > B/C.cs
# what it says, what has to be there, how it is to be built, if that matters
both() {
    how=$(PATH=$tool:$PATH XDG_CACHE_HOME=$PWD/cache BLOOD_DOTNET=explain dotnet build B/B.csproj 2>&1 > /dev/null | grep -m1 "recording\|replayed\|left to")
    echo "$how"
    if [ "$(cat B/bin/Debug/net10.0/x.txt)" = "$2" ] && [[ $how == *"${3:-}"* ]]; then echo "  RIGHT $1"; else echo "  WRONG $1"; wrong=1; fi
}
start() { rm -rf B/bin B/obj cache; echo same > B/one.txt; echo same > B/two.txt; both "both the same" same; both "nothing" same replayed; }
start; echo edited > B/two.txt; both "the second edited" edited
start; echo edited > B/one.txt; both "the first edited" same
exit $wrong
