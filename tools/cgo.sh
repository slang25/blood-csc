#!/bin/bash
# cgo.sh [compare options]: build, compile the bodies of the second corpus, compare
export PATH=$HOME/.blood/bin:$PATH; C=~/.cache/blood-csc; P="$(cat $C/proj)"; cd "$P"
if [ -z "$NOBUILD" ]; then blood check --all-errors > $C/check.out 2>&1 || { head -${LINES_:-60} $C/check.out | cut -c1-240; exit 1; }; blood build --symbols -o $C/bin/csc 2>&1 | grep -v ^ok; fi
cd $C; systemd-run --user --scope -q -p MemoryMax=6G timeout 60 bin/csc bodies core/refs.txt core/files.txt "$(cat core/sym)" core/o.il > core/run.out 2>&1; echo "exit $?"; head -${LINES_:-14} core/run.out | cut -c1-200
sort core/o.il.bail 2>/dev/null | cut -c1-200 | head -${B:-30}; python3 "$P/tools/compare_il.py" core/o.il core/gold.il "$@" | cut -c1-${W:-170}
