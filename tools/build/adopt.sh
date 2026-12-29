#!/usr/bin/env bash
# adopt.sh WORK REPO SOLUTION : is adopting another worktree's output the same as building?
# WORK/r/REPO is a clone. Builds two new worktrees with `dotnet`, keeps the second as the truth, cleans it,
# gives it the output of the first, and compares.
set -euo pipefail
H=$(cd "${1:?}" && pwd); R=${2:?}; HERE=$(cd "$(dirname "$0")" && pwd); S=$(date +%H%M%S); export BLOOD_DOTNET=off NuGetAudit=false
D=$H/w/$R-donor$S; N=$H/w/$R-elsewhere-new$S; mkdir -p "$H/w"
for x in "$D" "$N"; do git -C "$H/r/$R" worktree add -q -f --detach "$x" HEAD; done
cd "$D"; dotnet build "$3" -v q --nologo
cd "$N"; time dotnet build "$3" -v q --nologo
cp -a --reflink=always "$N" "$H/w/$R-truth$S"; git clean -xdfq
python3 "$HERE/adopt.py" "$D" "$N"
python3 "$HERE/compare.py" "$H/w/$R-truth$S" "$N"
