#!/usr/bin/env bash
# Builds the stand-in for `dotnet`, the recorder that goes with it, and our C# compiler, into one folder:
#
#     accel/build.sh ~/some/folder
#     PATH=~/some/folder:$PATH dotnet build
set -euo pipefail
to=$(mkdir -p "${1:?where to put it}" && cd "$1" && pwd)
cd "$(dirname "$0")/.."
# the real one, even if a stand-in is already first on the PATH
export BLOOD_DOTNET=off
made=$(mktemp -d)
trap 'rm -rf "$made"' EXIT
(dotnet build accel/recorder/Recorder.csproj -c Release -o "$made" -v q --nologo &&
    dotnet build accel/versions/Versions.csproj -c Release -o "$made/versions" -v q --nologo) >&2 &
blood build accel.main -o "$made/dotnet" >&2
wait $!
# MSBuild's processes stay, and keep the first assembly they load from a path: a new recorder has a new name
name=Recorder.$(sha256sum "$made/Recorder.dll" | cut -c1-12).dll
find "$to" -maxdepth 1 -name 'Recorder.*.dll' ! -name "$name" -delete
cp "$made/Recorder.dll" "$to/$name"
for f in Versions.dll Versions.runtimeconfig.json; do cp "$made/versions/$f" "$to/.$f.new" && mv "$to/.$f.new" "$to/$f"; done
host/build.sh "$to" >&2
# into place in one step, as the old one may be running
cp "$made/dotnet" "$to/.dotnet.new" && mv "$to/.dotnet.new" "$to/dotnet"
echo "$to/dotnet"
