#!/bin/bash
# df.sh NAME [N]: compile try/NAME.cs with both, then the first N lines that differ of each table
cd ~/.cache/blood-csc; n=${2:-8}
X=$1 ./pe.sh > df.out 2>&1; if grep -q "rejected\|refused\|^\[" df.out || ! [ -f try/o/g.dll ]; then head -20 df.out | cut -c1-240; head -5 try/o.il.bail; exit 1; fi
cmp -s try/o/g.dll try/g.dll && { echo SAME; exit; }
for t in $(grep "<--" df.out | grep "^[A-Z][A-Za-z]* *ours" | cut -d' ' -f1); do echo "== $t"; python3 "$(cat proj)/tools/pe.py" try/o/g.dll try/g.dll $t 400 | tail -n +2 | grep "^[+-]" | grep -v "^+++\|^---" | cut -c1-180 | head -$n; done; grep "^#\|headers" df.out
