#!/usr/bin/env python3
"""Compares two directories of tree dumps (u16 kind, u16 children, u32 start, u32 end per node,
parents first) file by file. ERRORS is what `csc trees` printed: file number and byte offset.
Usage: compare_trees.py ORACLE MINE ERRORS NODES_BLOOD [SHOW]"""
import re,struct,sys,os,collections
a,b,errs,nodes=sys.argv[1:5];show=int(sys.argv[5]) if len(sys.argv)>5 else 15
name={int(v):k for k,v in re.findall(r'const (\w+): u16 = (\d+)',open(nodes).read())}
files=open(a+'/files.txt').read().split('\n')[:-1]
skip={int(x) for x in open(a+'/bad.txt').read().split()} if os.path.exists(a+'/bad.txt') else set()
err={int(l.split()[0]):int(l.split()[1]) for l in open(errs) if l.strip()}
ok=bad=n=0
for i,f in enumerate(files):
    if i in skip: continue
    x=open(f'{a}/{i}.tree','rb').read()
    y=open(f'{b}/{i}.tree','rb').read() if os.path.exists(f'{b}/{i}.tree') else b''
    n+=len(x)//12
    if x==y and i not in err: ok+=1;continue
    bad+=1
    if bad>show: continue
    src=open(f,'rb').read();at=lambda s:f"{src.count(10,0,s)+1}: "+repr(src[max(0,s-50):s]+b' >>> '+src[s:s+70])[2:-1]
    if i in err: print(f'{f}\n  error at {at(err[i])}');continue
    p=next((k for k in range(0,min(len(x),len(y)),12) if x[k:k+12]!=y[k:k+12]),min(len(x),len(y)))
    g=lambda z:(lambda r:(name.get(r[0],r[0]),)+r[1:])(struct.unpack('<HHII',z[p:p+12])) if len(z)>=p+12 else None
    r,m=g(x),g(y);print(f'{f}\n  roslyn {r} blood {m}\n  {at((r or m)[2])}')
print(f'{ok} files identical, {bad} differ, {len(skip)} skipped, {n} nodes')
