#!/bin/bash
# fast.sh: check and build only
export PATH=$HOME/.blood/bin:$PATH; C=~/.cache/blood-csc; cd "$(cat $C/proj)"
blood check --all-errors > $C/check.out 2>&1 || { head -${LINES_:-60} $C/check.out | cut -c1-240; exit 1; }; blood build --symbols -o $C/bin/csc 2>&1 | grep -v ^ok
exit 0
