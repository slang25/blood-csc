#!/bin/bash
# cadiff.sh [x] [N]: attributes that only one of us has, by kind, then N examples of each; x = the try pair
export LC_ALL=C; C=~/.cache/blood-csc; cd $C
[ "$1" = x ] || [ -f ours/Microsoft.CodeAnalysis.CSharp.dll ] || { echo "no out.dll"; exit 1; }
if [ "$1" = x ]; then shift; python3 ca.py xg > try/g.ca; python3 ca.py xo > try/o.ca; G=try/g.ca; O=try/o.ca; else python3 ca.py o > o.ca; G=gold/ca.txt; O=o.ca; fi
sort $G > g.s; sort $O > o.s; comm -23 g.s o.s | sed 's/^/-\t/' > ca.diff; comm -13 g.s o.s | sed 's/^/+\t/' >> ca.diff
echo "same $(comm -12 g.s o.s | wc -l) of $(wc -l < $G), ours $(wc -l < $O)"
cut -f1,2,4 ca.diff | sort | uniq -c | sort -rn | head -${N:-50}
