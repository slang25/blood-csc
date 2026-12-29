#!/usr/bin/env python3
"""Compares definitions declared from source with those read from the assembly Roslyn built.

Usage: SOURCE REFERENCE [SHOW] [NAME]. Compiler-generated names (`<...>`) in the reference are skipped,
except backing fields. Types are matched by name, members as sets. The flag bits a compiler
adds once it maps interfaces (virtual, final, newslot) are not compared unless both sides are virtual.
"""
import sys,re,collections,os
PLAIN='NOCONST' in os.environ # leave out constant values
def load(p,first=None):
    r={};cur=None;on=first is None
    for l in open(p,encoding='utf-8',errors='replace').read().split('\n')[:-1]:
        if l.startswith('T '):
            if first and l.startswith(first): on=True;r={}
            if not on: continue
            w=l.split(' ');key=l[2:l.index(' : ')]
            cur=[l,[]];r[key]=cur
        elif not on: continue
        elif l.startswith('  g') and cur[1]: cur[1][-1]+='\n'+l
        elif l.startswith('  g'): cur[0]+='\n'+l
        else: cur[1].append(l)
    return r
def norm(l):
    if PLAIN: l=re.sub(r'(:\d+|^ f .* \d+)=\S+',r'\1',l)
    if l.startswith(' m '):
        w=l.split(' ');f=int(w[3])
        if f&0x40 and f&0x20 and f&0x100 and not f&0x400: f&=~0x160  # interface mapping
        w[3]=str(f);l=' '.join(w)
    return l
a=load(sys.argv[1]);b=load(sys.argv[2],'T <Module>');show=int(sys.argv[3]) if len(sys.argv)>3 else 10
only=sys.argv[4] if len(sys.argv)>4 else None
b={k:v for k,v in b.items() if '<' not in k.split(' ')[0]}
if only: a={k:v for k,v in a.items() if only in k}; b={k:v for k,v in b.items() if only in k}
print(len(a),len(b),'types')
m=[k for k in b if k not in a];e=[k for k in a if k not in b]
print('missing',len(m),m[:8]);print('extra',len(e),e[:8])
same=n=good=0;ka=collections.Counter()
for k in b:
    if k not in a: continue
    x,y=a[k],b[k]
    p=collections.Counter(map(norm,x[1]))
    q=collections.Counter(norm(l) for l in y[1] if not re.match(r' [mfpe] (\S*\.)?<(?!.*>k__Backing)',l))
    n+=sum(q.values());good+=sum((p&q).values())
    if x[0]==y[0] and p==q: same+=1;continue
    ka['head' if x[0]!=y[0] else 'members']+=1
    if show>0:
        show-=1
        print(x[0]) if x[0]==y[0] else print('MINE',x[0],'\nGOLD',y[0])
        for l in list((p-q).elements())[:4]: print('  MINE',l[:300])
        for l in list((q-p).elements())[:4]: print('  GOLD',l[:300])
print(f'{same} of {len(b)} types identical, {good} of {n} members;',dict(ka))
