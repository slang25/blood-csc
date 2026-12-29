#!/bin/bash
# d.sh try|real NAME [N methods] : differing methods, with the source text of each differing point
T=$(dirname $(realpath $0)); cd ~/.cache/blood-csc-pdb; P=$T/../pdb.py
if [ $1 = try ]; then a=op/$2/g.pdb; b=gp/$2/g.pdb; s=try/$2.cs; else a=$(ls op/$2/*.pdb); b=$(ls real/$2/*.pdb); s=; fi
python3 $P $a $b ${3:-6} 2>&1 | tail -n +2 | grep -v "^  [A-Z#]\|^--- \|^+++ \|^@@" | S=$s python3 -c "
import sys,re,os
L=open(os.environ['S'],encoding='utf-8-sig').read().split('\n') if os.environ['S'] else None
for l in sys.stdin:
    l=l.rstrip('\n'); m=re.search(r'\((\d+),(\d+)\)-\((\d+),(\d+)\)',l)
    if m and L:
        a,b,c,d=map(int,m.groups()); t=L[a-1][b-1:d-1] if a==c else L[a-1][b-1:]+' ... '+L[c-1][:d-1]
        l+='   '+t.strip()[:60]
    print(l[:150])
"
