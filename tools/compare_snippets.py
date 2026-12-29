#!/usr/bin/env python3
"""Compares Blood's parse of the snippet pack with Roslyn's: the same tree where Roslyn finds no
error, an error where it finds one. Usage: compare_snippets.py ORACLE_DIR MINE NODES_BLOOD [SHOW]"""
import re,struct,sys,collections
d,mine,nodes=sys.argv[1:4];show=int(sys.argv[4]) if len(sys.argv)>4 else 20
name={int(v):k for k,v in re.findall(r'const (\w+): u16 = (\d+)',open(nodes).read())}
src=open(d+'/src.pack','rb').read();x=open(d+'/tree.pack','rb').read();y=open(mine,'rb').read()
u=lambda b,p:int.from_bytes(b[p:p+4],'little')
s=p=q=0;same=0;good=0;wrong=[];rejected=[];lax=collections.Counter();laxs={};caught=0
for ids in open(d+'/errors.txt').read().split('\n')[:-1]:
    n=u(src,s);text=src[s+4:s+4+n];s+=4+n
    c=u(x,p);a=x[p+4:p+4+c*12];p+=4+c*12
    m=u(y,q)
    if m: b=y[q+4:q+4+m*12];q+=4+m*12
    else: b=None;at=u(y,q+4);q+=8
    if ids:
        if b is None: caught+=1
        else:
            for i in ids.split(): lax[i]+=1; laxs.setdefault(i,text) if len(ids.split())>1 else laxs.__setitem__(i,text)
        continue
    good+=1
    if b is None: rejected.append((text,at))
    elif a==b: same+=1
    else: wrong.append((text,a,b))
if '-a' in sys.argv:
    for i,k in lax.most_common(): print(i,k,laxs[i][:200])
wrong.sort(key=lambda w:len(w[0]));rejected.sort(key=lambda w:len(w[0]))
for t,at in rejected[:show]: print('REJECTED',(t[max(0,at-150):at]+b' >>> '+t[at:at+70]).decode(errors='replace'))
for t,a,b in wrong[:show]:
    k=next((k for k in range(0,min(len(a),len(b)),12) if a[k:k+12]!=b[k:k+12]),min(len(a),len(b)))
    g=lambda z:(lambda r:(name.get(r[0],r[0]),)+r[1:])(struct.unpack('<HHII',z[k:k+12])) if len(z)>=k+12 else None
    r=g(a) or g(b);print('DIFFERS roslyn',g(a),'blood',g(b),(t[max(0,r[2]-60):r[2]]+b' >>> '+t[r[2]:r[2]+100]).decode(errors='replace'))
print(f'valid: {same} of {good} identical, {len(wrong)} differ, {len(rejected)} rejected; invalid: {caught} rejected, {sum(1 for _ in open(d+"/errors.txt"))-good-caught} accepted')
