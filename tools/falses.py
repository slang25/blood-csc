# falses.py [N] [K]: errors on what Roslyn accepts, by normalised first message
import subprocess,sys,re,collections,concurrent.futures,tempfile
N=int(sys.argv[1]) if len(sys.argv)>1 else 8000;K=int(sys.argv[2]) if len(sys.argv)>2 else 90
gold={};cur=None
for l in open('diag/roslyn.txt',encoding='utf-8',newline='\n'):
    if l[:1]=='#': q=l.split();cur=int(q[0][1:]) if q[1]=='B' else None;err=False
    if cur is None: continue
    if l[:1]=='#': gold[cur]=False
    else:
        q=l.split(' ',2)
        if len(q)>1 and q[1]=='E': gold[cur]=True
ids=[i for i in sorted(gold) if not gold[i]]
k=len(ids)/min(N,len(ids));ids=[ids[int(i*k)] for i in range(min(N,len(ids)))]
def run(part):
    with tempfile.NamedTemporaryFile('w',suffix='.lst') as f:
        f.write('\n'.join(map(str,part))+'\n');f.flush()
        try: return subprocess.run(['bin/csc','diagnose','snip/src.pack','diag/refs.txt',f.name,'-'],capture_output=True,timeout=60).stdout.decode(errors='replace')
        except subprocess.TimeoutExpired as x: return (x.stdout or b'').decode(errors='replace')
bad={}
with concurrent.futures.ThreadPoolExecutor(10) as ex:
    for o in ex.map(run,[ids[i::60] for i in range(60)]):
        cur=None
        for l in o.split('\n'):
            if l[:1]=='#': cur=int(l.split()[0][1:])
            elif l[:2]=='CS' and cur is not None and cur not in bad:
                q=l.split(' ',5)
                if q[1]=='E': bad[cur]=(q[0],q[5] if len(q)>5 else '')
c=collections.defaultdict(list)
for i,(a,t) in bad.items(): c[(a,re.sub(r"'[^']*'","'_'",re.sub(r'\d+','N',t))[:90])].append(i)
print(len(ids),'accepted by Roslyn; refused',len(bad))
for (a,t),v in sorted(c.items(),key=lambda x:-len(x[1]))[:K]: print(len(v),a,t,v[:4])
import os
if os.environ.get('W'):
    src=open('snip/src.pack','rb').read();at=[];p=0
    while p<len(src): n=int.from_bytes(src[p:p+4],'little');at.append((p+4,n));p+=4+n
    M=int(os.environ.get('M','4'));seen=collections.Counter()
    for i,(a,t) in sorted(bad.items(),key=lambda x:at[x[0]][1]):
        if a in os.environ['W'].split(','):
            seen[a]+=1
            if seen[a]<=M: print('-----',i,a,t[:150]);print(re.sub(r'\s*\n\s*',' ',src[at[i][0]:at[i][0]+at[i][1]].decode(errors='replace'))[:600])
