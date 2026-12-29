#!/usr/bin/env python3
# ca.py: list custom attributes: ca.py g|o|xg|xo -> parent kind, parent name, attribute, blob
import sys,collections; sys.path.insert(0,open(__import__('os').path.expanduser('~/.cache/blood-csc/proj')).read().strip()+'/tools')
from pe import *
P={'cg':'core/theirs/Microsoft.CodeAnalysis.dll','co':'core/ours/Microsoft.CodeAnalysis.dll','g':'gold/Microsoft.CodeAnalysis.CSharp.dll','o':'ours/Microsoft.CodeAnalysis.CSharp.dll','xg':'try/g.dll','xo':'try/o/g.dll'}
class A:
    def __init__(s,path):
        p=s.p=Pe(path); s.nt=p.count[2]; s.rows=[p.raw(2,i) for i in range(s.nt)]
        s.out={p.raw(0x29,i)[0]:p.raw(0x29,i)[1] for i in range(p.count.get(0x29,0))}
        s.own={}
        for t,col in ((4,4),(6,5)):
            o=[0]
            for i in range(s.nt):
                e=s.rows[i+1][col] if i+1<s.nt else p.count.get(t,0)+1
                o+=[i+1]*(e-s.rows[i][col])
            s.own[t]=o
        for t,m in ((0x17,0x15),(0x14,0x12)):
            o=[0]*(p.count.get(t,0)+2); n=p.count.get(m,0)
            for i in range(n):
                a,b=p.raw(m,i); e=p.raw(m,i+1)[1] if i+1<n else p.count[t]+1
                for k in range(b,e): o[k]=a
            s.own[t]=o
        o=[0]*(p.count.get(8,0)+2)
        for i in range(p.count.get(6,0)):
            a=p.raw(6,i)[5]; e=p.raw(6,i+1)[5] if i+1<p.count[6] else p.count.get(8,0)+1
            for k in range(a,e): o[k]=i+1
        s.pown=o
    def ty(s,r):
        p=s.p; n=p.show('S',s.rows[r-1][1])
        return s.ty(s.out[r])+'/'+n if r in s.out else n
    def name(s,t,r):
        p=s.p
        if t==2: return s.ty(r)
        if t==4: return s.ty(s.own[4][r])+'.'+p.show('S',p.raw(4,r-1)[1])
        if t==6: return s.ty(s.own[6][r])+'.'+p.show('S',p.raw(6,r-1)[3])
        if t==0x17: return s.ty(s.own[0x17][r])+'.'+p.show('S',p.raw(0x17,r-1)[1])
        if t==0x14: return s.ty(s.own[0x14][r])+'.'+p.show('S',p.raw(0x14,r-1)[1])
        if t==8: x=p.raw(8,r-1); return s.name(6,s.pown[r])+'('+str(x[1])+' '+p.show('S',x[2])+')'
        if t==9: x=p.raw(9,r-1); return s.ty(x[0])+' : '+s.tok(x[1])
        if t==0x2a: x=p.raw(0x2a,r-1); o=x[2]; return s.name(6 if o&1 else 2,o>>1)+'<'+p.show('S',x[3])+'>'
        if t==0x2c: x=p.raw(0x2c,r-1); return s.name(0x2a,x[0])+' : '+s.tok(x[1])
        return str(r)
    def tok(s,v):
        k,r=v&3,v>>2
        return s.ty(r) if k==0 else s.p.show('S',s.p.raw(1,r-1)[1]) if k==1 else 'spec'
    def attr(s,c):
        p=s.p; k,r=c&7,c>>3
        if k==2: return s.ty(s.own[6][r])
        m=p.raw(10,r-1); q=m[0]; k,r=q&7,q>>3
        if k==1: return p.show('S',p.raw(1,r-1)[1])
        if k==0: return s.ty(r)
        return 'spec'
    def all(s):
        K=[6,4,1,2,8,9,10,0,0xe,0x17,0x14,0x11,0x1a,0x1b,0x20,0x23,0x26,0x27,0x28,0x2a,0x2c,0x2b]
        for i in range(s.p.count.get(12,0)):
            a,b,c=s.p.raw(12,i); t=K[a&31]
            yield {6:'M',4:'F',2:'T',8:'P',9:'I',0:'mod',0x17:'Pr',0x14:'E',0x20:'asm',0x2a:'G',0x2c:'C'}.get(t,hex(t)),s.name(t,a>>5),s.attr(b),s.p.show('B',c)
if __name__=='__main__':
    for x in A(P.get(sys.argv[1],sys.argv[1])).all(): print(*x,sep='\t')
