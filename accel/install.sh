#!/usr/bin/env bash
# Puts the stand-in before the real `dotnet` on your PATH, for the repositories that you name.
#
#     accel/install.sh [--check N] [--csc N] [REPOSITORY ...]     builds and installs it, or a newer version of it
#     accel/install.sh --remove                                   takes it off the PATH again
#
# It goes into ~/.local/share/blood-dotnet, its settings into ~/.config/blood-dotnet, and a line that puts it on the PATH
# into ~/.profile and ~/.bashrc, for shells that start from now on. Without a REPOSITORY the settings stay as they are, but
# for those that are given, and if there are none it is used everywhere.
#   --check N   the real `dotnet` does one in N of our builds again and compares (10)
#   --csc N     our own C# compiler does builds that ask for no compiler server, where accel/native.py has made a library of
#               their analyzers, and Roslyn checks one in N of its compilations behind the build; `off` leaves all to Roslyn (off)
set -euo pipefail
at=$HOME/.local/share/blood-dotnet
settings=${XDG_CONFIG_HOME:-$HOME/.config}/blood-dotnet
files=("$HOME/.profile" "$HOME/.bashrc")
check= csc=
if [ "${1:-}" = --remove ]; then
    for f in "${files[@]}"; do [ -f "$f" ] && sed -i '/^# blood-dotnet: begin$/,/^# blood-dotnet: end$/d' "$f"; done
    echo "No longer on the PATH of new shells. In one that is open: export BLOOD_DOTNET=off. What is left: $at, $settings, ~/.cache/blood-dotnet"
    exit
fi
while [[ ${1:-} == --* ]]; do
    case $1 in
        --check) check=${2:-}; [[ $check =~ ^[0-9]+$ ]] || { echo "--check wants a number" >&2; exit 1; } ;;
        --csc) csc=${2:-}; [[ $csc =~ ^[0-9]+$|^off$ ]] || { echo "--csc wants a number, or off" >&2; exit 1; } ;;
        *) sed -n '2,15s/^# \{0,1\}//p' "$0" >&2; exit 1 ;;
    esac
    shift 2
done
named=()
for r in "$@"; do named+=("in $(cd "$r" && pwd -P)"); done
"$(dirname "$0")/build.sh" "$at"

# what was set before, but for what is given now
before() { [ -f "$settings" ] && sed -n "s/^$1 \(.*\)/\1/p" "$settings" | tail -1 || true; }
check=${check:-$(before check)} csc=${csc:-$(before csc)}
if [ ${#named[@]} -eq 0 ] && [ -f "$settings" ]; then mapfile -t named < <(grep '^in ' "$settings" || true); fi
mkdir -p "$(dirname "$settings")"
{ echo "# Where the stand-in for dotnet is used: these folders, and every worktree of their repositories. None means everywhere."
  [ ${#named[@]} -eq 0 ] || printf '%s\n' "${named[@]}"
  echo "# One in this many builds of ours is done again by the real dotnet, and compared."
  echo "check ${check:-10}"
  if [ "${csc:-off}" != off ]; then
      echo "# Our own C# compiler does builds without a compiler server, and Roslyn checks one in this many of its compilations."
      echo "csc $csc"
  fi; } > "$settings.new"
mv "$settings.new" "$settings"
for f in "${files[@]}"; do
    grep -qs '^# blood-dotnet: begin$' "$f" && continue
    cat >> "$f" <<'X'
# blood-dotnet: begin
if [ -x "$HOME/.local/share/blood-dotnet/dotnet" ]; then export PATH="$HOME/.local/share/blood-dotnet:$PATH"; fi
# blood-dotnet: end
X
done
cat "$settings"
echo "On the PATH of new shells. accel/used.py says what becomes of it, BLOOD_DOTNET=off goes around it, and --remove takes it away."
