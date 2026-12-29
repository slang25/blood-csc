# times.py [RUNS]: the compiler before error reporting (bin/csc-before) and now, in turns; medians of wall and CPU seconds
import subprocess,time,os,statistics as st,sys,re
BASE=os.environ.get('BASE','csc-before'); C=os.path.expanduser('~/.cache/blood-csc'); N=int(sys.argv[1]) if len(sys.argv)>1 else 9
key=[l.strip() for l in open(C+'/cs.rsp') if l.startswith('/keyfile')]
jobs=[('corpus1',C,['@gold/gold.rsp',*key,'/publicsign+']),('core',C,['@core/core.rsp',*key,'/publicsign+'])]
for p in ('human','npgsql','json','polly'): jobs.append((p,C+'/probe',[f'@{p}/{p}.rsp']))
for name,cwd,args in jobs:
    dll={'corpus1':'Microsoft.CodeAnalysis.CSharp.dll','core':'Microsoft.CodeAnalysis.dll'}.get(name) or open(f'{C}/probe/{name}/dll').read().strip()
    for pin in ('0','0-15'):
        r={BASE:[],'csc':[]}
        for i in range(N):
            for b in r:
                t=time.time();u=os.times()
                p=subprocess.run(['taskset','-c',pin,C+'/bin/'+b,*args,'/out:/dev/shm/'+dll],cwd=cwd,capture_output=True)
                v=os.times();r[b].append((time.time()-t,v.children_user+v.children_system-u.children_user-u.children_system,p.returncode))
        print(name,'cpus',pin,*[f"{b}: wall {min(x[0] for x in l):.3f}/{st.median(x[0] for x in l):.3f} cpu {st.median(x[1] for x in l):.3f} rc {l[0][2]}" for b,l in r.items()],sep='  ',flush=True)
