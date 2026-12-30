#!/usr/bin/env bash
# Builds the compiler and what it runs analyzers and generators with, into one folder:
#
#     host/build.sh ~/some/folder
set -euo pipefail
to=$(mkdir -p "${1:?where to put it}" && cd "$1" && pwd)
cd "$(dirname "$0")/.."
made=$(mktemp -d "$to/.made.XXXXXX")
trap 'rm -rf "$made"' EXIT
BLOOD_DOTNET=off dotnet build host/Host.csproj -c Release -o "$made" -v q --nologo --disable-build-servers >&2 &
blood build -o "$made/csc" >&2
wait $!
# each into place in one step, as a server may have the old ones open
mv "$made/csc-host.dll" "$to/csc-host.dll"
mv "$made/csc" "$to/csc"
echo "$to/csc"
