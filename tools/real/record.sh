#!/bin/bash
# record.sh NAME CLONE [what to build]: builds a copy of a repository with the real dotnet and keeps every command line that
# its build gives to csc, for all.py. The copies stay in ~/.cache/blood-csc-real/w: the command lines name files in them.
# Needs the stand-in for dotnet, built with accel/build.sh into ~/.cache/blood-csc-real/bin: its recorder listens to the build.
H=~/.cache/blood-csc-real; n=$1; src=$2; shift 2; d=$H/w/$n; mkdir -p $H/w $H/out $H/said
if [ ! -d $d ]; then
  git clone -q --shared $src $d; b=$(git -C $src symbolic-ref -q refs/remotes/origin/HEAD || echo HEAD)
  git -C $d checkout -q --detach $(git -C $src rev-parse $b); git -C $d remote set-url origin $(git -C $src remote get-url origin)
  git -C $d submodule update -q --init 2>/dev/null
fi
# no project is up to date for a compiler that depends on a file that is not there
cd $d; BLOOD_DOTNET=off NonExistentFile=__none__/__none__ timeout 1500 dotnet build "$@" "-logger:Recorder,$(ls $H/bin/Recorder.*.dll);$H/said/$n" > $H/out/$n.txt 2>&1
echo "$n: exit $?, $(grep -c "^command	.*	Csc	" $H/said/$n) compiled, by $(dotnet --version)"
