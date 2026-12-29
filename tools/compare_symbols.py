#!/usr/bin/env python3
"""Compares two symbol dumps type by type, whatever the order of members. Usage: A B [SHOW]"""
import sys
def load(p):
    r=[];cur=None
    for l in open(p,encoding='utf-8',errors='replace').read().split('\n')[:-1]:
        if l.startswith('T '): cur=[l,[]];r.append(cur)
        elif l.startswith('  g') and cur[1]: cur[1][-1]+='\n'+l
        elif l.startswith('  g'): cur[0]+='\n'+l
        else: cur[1].append(l)
    return r
a,b=load(sys.argv[1]),load(sys.argv[2]);show=int(sys.argv[3]) if len(sys.argv)>3 else 10
bad=0;n=0
print(len(a),len(b),'types')
for x,y in zip(a,b):
    n+=len(x[1]);p,q=sorted(x[1]),sorted(y[1])
    if x[0]==y[0] and p==q: continue
    bad+=1
    if bad<=show:
        print(x[0]) if x[0]==y[0] else print('A',x[0],'\nB',y[0])
        for l in [l for l in p if l not in q][:4]: print('  A',l[:260])
        for l in [l for l in q if l not in p][:4]: print('  B',l[:260])
print(f'{len(a)-bad} types identical, {bad} differ, {n} member lines')
