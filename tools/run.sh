#!/bin/bash
# run.sh: check, build with symbols, compile all bodies, print the log and call chain of a trap
export PATH=$HOME/.blood/bin:$PATH; C=~/.cache/blood-csc; cd "$(cat $C/proj)"
if [ -z "$NOBUILD" ]; then
blood check --all-errors > $C/check.out 2>&1 || { head -${LINES_:-60} $C/check.out | cut -c1-240; exit 1; }
blood build --symbols -o $C/bin/csc 2>&1 | grep -v ^ok
fi
cd $C
systemd-run --user --scope -q -p MemoryMax=6G timeout ${T:-60} setarch -R bin/csc bodies refs.txt gold/files.txt "$(cat cs.sym)" out-bodies.txt "$@" > run.out 2>&1
echo "exit $?"
grep '^WHERE' run.out | tail -1
grep -v '^WHERE' run.out | cut -c1-300 | head -${LINES_:-60}
