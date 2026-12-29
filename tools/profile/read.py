import re
import sys,subprocess,bisect,collections
exe=sys.argv[1];L=open(sys.argv[2]).read().split('--\n')
base=min(int(l.split('-')[0],16)-int(l.split()[2],16) for l in L[0].split('\n') if l.endswith(exe.split('/')[-1]))
sy=sorted((int(a,16),n) for a,t,n in (l.split(None,2) for l in subprocess.run(['nm',exe],capture_output=True,text=True).stdout.split('\n') if len(l.split())==3) if t in 'tTwW')
K=[a for a,_ in sy]
def nm(x):
    x-=base
    if not 0<x<K[-1]+100000: return 'lib'
    return sy[bisect.bisect(K,x)-1][1][:70]
c=collections.Counter();t=0;pc=collections.Counter()
want=sys.argv[3] if len(sys.argv)>3 else None
for l in L[1].split('\n'):
    if not l.strip(): continue
    fr=[re.sub(r'^blood\$|\$[0-9a-f]{20,}.*','',nm(int(x,16))) for x in l.split()];t+=1
    for f in set(fr): c[f]+=1
    if want:
        for i,f in enumerate(fr[:-1]):
            if want in f and want not in fr[i+1]: pc[' < '.join(fr[i:i+5])]+=1;break
print(t)
for k,v in (pc if want else c).most_common(60 if not want else 40): print(f'{v/t:6.1%} {k}')
