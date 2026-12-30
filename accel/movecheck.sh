#!/usr/bin/env bash
# Moves every assembly of one real build to where another is, and compares byte for byte:
#
#     accel/movecheck.sh A B
#
# A and B are two checkouts of the same commit, each built with `BLOOD_DOTNET=off dotnet build`. Assemblies of
# projects that say `<Deterministic>false` differ in any case.
set -euo pipefail
a=$(cd "$1" && pwd) b=$(cd "$2" && pwd)
export BLOOD_DOTNET=off
tool=$(mktemp -d)
trap 'rm -rf "$tool"' EXIT
(cd "$(dirname "$0")/.." && blood build accel.movecheck.main -o "$tool/movecheck" >&2)
sdk=$(cd "$a" && dotnet --version)
root=$(dirname "$(cd "$a" && dotnet --list-sdks | awk -v v="$sdk" '$1 == v { print substr($2, 2, length($2) - 2) }')")
key=$(git -C "$a" ls-files | grep '\.snk$' | head -1 || true)
# in the order in which they were made, so that each comes after those it refers to
find "$a" -path '*/obj/*' -name '*.dll' ! -path '*/ref/*' ! -path '*/refint/*' -printf '%T@ %p\n' | sort -n | cut -d' ' -f2- |
    xargs -d '\n' "$tool/movecheck" "$a" "$b" "$root" "$sdk" "${key:+$a/$key}"
