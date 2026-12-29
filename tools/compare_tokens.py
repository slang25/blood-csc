#!/usr/bin/env python3
"""Compares two directories of token dumps (u16 kind, u32 start, u32 end) file by file."""
import struct,sys
a,b=sys.argv[1:3];files=open(a+'/files.txt').read().split('\n')[:-1];bad=ok=0;toks=0
for i,f in enumerate(files):
    x=open(f'{a}/{i}.tok','rb').read();y=open(f'{b}/{i}.tok','rb').read()
    toks+=len(x)//10
    if x==y: ok+=1;continue
    bad+=1
    if bad<=8:
        p=next((k for k in range(0,min(len(x),len(y)),10) if x[k:k+10]!=y[k:k+10]),min(len(x),len(y)))
        g=lambda z:struct.unpack('<HII',z[p:p+10]) if len(z)>=p+10 else None
        s=(g(x) or g(y))[1];src=open(f,'rb').read()
        print(f'{f}\n  roslyn {g(x)} blood {g(y)}: {src[max(0,s-40):s+60]!r}')
print(f'{ok} files identical, {bad} differ, {toks} tokens')
