# pairs.py [N] [K]: for syntax errors, what Roslyn says first against what we say
import sys,subprocess,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
N=int(sys.argv[1]) if len(sys.argv)>1 else 6000;K=int(sys.argv[2]) if len(sys.argv)>2 else 3
src=open('snip/src.pack','rb').read();at=[];p=0
while p<len(src): n=int.from_bytes(src[p:p+4],'little');at.append((p+4,n));p+=4+n
gold={};every={};cur=None
for l in open('diag/roslyn.txt',encoding='utf-8',newline='\n'):
    if l[:1]=='#': q=l.split();cur=int(q[0][1:]) if q[1]=='P' else None
    elif l[:1]=='@' or not l.strip(): cur=None
    elif cur is not None:
        q=l.rstrip('\n').split(' ',5)
        if q[1]=='E':
            x=(int(q[3]),int(q[4]),q[0],q[5] if len(q)>5 else '')
            if cur not in gold or x[:2]<gold[cur][:2]: gold[cur]=x;every[cur]=set()
            if x[:2]==gold[cur][:2]: every[cur].add(x[2:])
ids=sorted(gold);k=len(ids)/N;ids=[ids[int(i*k)] for i in range(N)]
def run(part):
    with tempfile.NamedTemporaryFile('w',suffix='.lst') as f:
        f.write('\n'.join(map(str,part))+'\n');f.flush()
        return subprocess.run(['bin/csc','diagnose','snip/src.pack','diag/refs.txt',f.name,'-'],capture_output=True,timeout=50).stdout.decode(errors='replace')
mine={}
with ThreadPoolExecutor(8) as ex:
    for o in ex.map(run,[ids[i::24] for i in range(24)]):
        cur=None
        for l in o.split('\n'):
            if l[:1]=='#': cur=int(l.split()[0][1:])
            elif l[:2]=='CS' and cur is not None and cur not in mine: q=l.split(' ',5);mine[cur]=(int(q[3]),int(q[4]),q[0],q[5] if len(q)>5 else '')
c=collections.defaultdict(list);good=0
for i in ids:
    g=gold[i];m=mine.get(i,(0,0,'none',''))
    if g[:2]==m[:2] and m[2:] in every[i]: good+=1; continue
    a=g[2] if g[2] not in('CS1003','CS1519') else g[2]+g[3][-14:];b=m[2] if m[2] not in('CS1003','CS1519') else m[2]+m[3][-14:]
    c[(a,b,'same place' if g[0]==m[0] else 'ours later' if m[0]>g[0] else 'ours earlier')].append(i)
print('the first the same: %d of %d, %.1f%%'%(good,N,100*good/N))
for k,v in sorted(c.items(),key=lambda x:-len(x[1]))[:28]:
    print('=====',len(v),k)
    for i in sorted(v,key=lambda i:at[i][1])[len(v)//4:][:K]:
        t=src[at[i][0]:at[i][0]+min(at[i][1],260)].decode(errors='replace');print('  ',i,gold[i],mine.get(i),repr(t))
