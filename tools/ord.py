# ord.py [x] [N]: order in which references get their rows, with names in full
import sys,os,difflib; sys.path.insert(0,open(os.path.expanduser('~/.cache/blood-csc/proj')).read().strip()+'/tools')
from pe import *
a=sys.argv[1:]; x=a[:1]==['x']; a=a[1:] if x else a; N=int(a[0]) if a else 12
class R:
    def __init__(s,path):
        s.p=Pe(path); p=s.p
        s.tr=[p.raw(1,i) for i in range(p.count.get(1,0))]; s.td=[p.raw(2,i) for i in range(p.count[2])]
        s.nest={p.raw(41,i)[0]:p.raw(41,i)[1] for i in range(p.count.get(41,0))}
        s.sp=[bytes.fromhex(p.blob(p.raw(27,i)[0])) for i in range(p.count.get(27,0))]
        s.own=[0]
        for i,r in enumerate(s.td):
            e=s.td[i+1][5] if i+1<len(s.td) else p.count[6]+1
            s.own+=[i+1]*(e-r[5])
    def ref(s,i):
        r=s.tr[i-1]; k,v=r[0]&3,r[0]>>2; n=s.p.string(r[1])
        return s.ref(v)+'/'+n if k==3 else s.p.string(r[2])+'.'+n
    def df(s,i):
        r=s.td[i-1]; n=s.p.string(r[1])
        return s.df(s.nest[i])+'/'+n if i in s.nest else (s.p.string(r[2])+'.'+n)
    def tok(s,v):
        k,i=v&3,v>>2
        return s.df(i) if k==0 else s.ref(i) if k==1 else '<'+s.sig(s.sp[i-1])+'>'
    def num(s):
        b=s.b[s.o]
        if b<0x80: s.o+=1; return b
        if b<0xc0: r=(b&0x3f)<<8|s.b[s.o+1]; s.o+=2; return r
        r=(b&0x1f)<<24|s.b[s.o+1]<<16|s.b[s.o+2]<<8|s.b[s.o+3]; s.o+=4; return r
    def ty(s):
        c=s.b[s.o]; s.o+=1
        T={1:'void',2:'bool',3:'char',4:'sbyte',5:'byte',6:'short',7:'ushort',8:'int',9:'uint',10:'long',11:'ulong',12:'float',13:'double',14:'string',0x18:'nint',0x19:'nuint',0x1c:'object',0x16:'typedref'}
        if c in T: return T[c]
        if c in(0x11,0x12): v=s.num(); b,o=s.b,s.o; r=s.tok(v); s.b,s.o=b,o; return r
        if c==0x13: return '!%d'%s.num()
        if c==0x1e: return '!!%d'%s.num()
        if c==0x1d: return s.ty()+'[]'
        if c==0xf: return s.ty()+'*'
        if c==0x10: return s.ty()+'&'
        if c==0x45: return s.ty()+' pinned'
        if c in(0x1f,0x20): v=s.num(); b,o=s.b,s.o; r=s.tok(v); s.b,s.o=b,o; return 'mod('+r+')'+s.ty()
        if c==0x15:
            h=s.ty(); n=s.num(); return h+'<'+','.join(s.ty() for _ in range(n))+'>'
        if c==0x14:
            h=s.ty(); s.num(); [s.num() for _ in range(s.num())]; [s.num() for _ in range(s.num())]; return h+'[,]'
        return '?%x'%c
    def sig(s,b):
        s.b,s.o=b,0; return s.ty()
    def msig(s,b):
        s.b,s.o=b,0; c=s.num()
        if c==6: return ' '+s.ty()
        if c&0x10: s.num()
        n=s.num(); r=s.ty(); return '('+','.join(s.ty() for _ in range(n))+')'+r
    def mem(s,i):
        r=s.p.raw(10,i-1); k,v=r[0]&7,r[0]>>3
        o=s.df(v) if k==0 else s.ref(v) if k==1 else '<'+s.sig(s.sp[v-1])+'>' if k==4 else '%d:%d'%(k,v)
        return o+'::'+s.p.string(r[1])+s.msig(bytes.fromhex(s.p.blob(r[2])))
    def meth(s,i): return s.df(s.own[i])+'::'+s.p.string(s.p.raw(6,i-1)[3])
    def spec(s,i):
        r=s.p.raw(43,i-1); v=r[0]>>1; h=s.mem(v) if r[0]&1 else s.meth(v)
        s.b,s.o=bytes.fromhex(s.p.blob(r[1])),1; n=s.num(); return h+'<<'+','.join(s.ty() for _ in range(n))+'>>'
    def all(s):
        c=s.p.count
        return {'TypeRef':[s.ref(i+1) for i in range(c.get(1,0))],'TypeSpec':[s.sig(b) for b in s.sp],'MemberRef':[s.mem(i+1) for i in range(c.get(10,0))],'MethodSpec':[s.spec(i+1) for i in range(c.get(43,0))]}
C=os.path.expanduser('~/.cache/blood-csc/')
o=R(C+('try/o/g.dll' if x else 'ours/Microsoft.CodeAnalysis.CSharp.dll')).all(); g=R(C+('try/g.dll' if x else 'gold/Microsoft.CodeAnalysis.CSharp.dll')).all()
for t in o:
    d=list(difflib.unified_diff(g[t],o[t],'theirs','ours',n=1,lineterm=''))
    print('==',t,len(g[t]),'changes',sum(l[0] in '+-' and l[:3] not in('+++','---') for l in d))
    for l in d[2:2+N]: print(l[:int(os.environ.get('W','230'))])
