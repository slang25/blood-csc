import sys,os; sys.path.insert(0,open(os.path.expanduser('~/.cache/blood-csc/proj')).read().strip()+'/tools')
from pe import *
x=len(sys.argv)>1
o=Pe('try/o/g.dll' if x else 'ours/Microsoft.CodeAnalysis.CSharp.dll'); g=Pe('try/g.dll' if x else 'gold/Microsoft.CodeAnalysis.CSharp.dll')
a=o.part('#Strings').split(b'\0'); b=g.part('#Strings').split(b'\0')
A,B=set(a),set(b); print(len(a),len(b),len(A-B),len(B-A)); print([y[:60] for y in sorted(A-B)[:20]]); print([y[:60] for y in sorted(B-A)[:20]])
for i,(p,q) in enumerate(zip(a,b)):
    if p!=q: print(i,a[i-1:i+4],b[i-1:i+4]); break
def bl(p):
    o,z=p.streams['#Blob']; e=o+z; o+=1; r=[]
    while o<e:
        s=o; n=p.d[o]
        if n<0x80: o+=1
        elif n<0xc0: n=(n&0x3f)<<8|p.d[o+1]; o+=2
        else: n=(n&0x1f)<<24|p.d[o+1]<<16|p.d[o+2]<<8|p.d[o+3]; o+=4
        r.append(p.d[o:o+n].hex()); o+=n
    return r
a,b=bl(o),bl(g); print('blobs',len(a),len(b))
for i,(p,q) in enumerate(zip(a,b)):
    if p!=q: print(i,[y[:80] for y in a[i-2:i+4]],[y[:80] for y in b[i-2:i+4]]); break
import collections; print('blobs elsewhere', sum((collections.Counter(a)-collections.Counter(b)).values()))
