#!/usr/bin/env python3
"""Random correct snippets of Roslyn's own tests, compiled by both compilers: whole files. The best way to find what the try files do not have.
Usage: snip.py [COUNT] [SEED] [MIN_LENGTH] [ID...]; with IDs only those. MODE=debug (default), plus or release.
Outside of release, a difference that is there in release too is listed as such. Files are in ~/.cache/blood-csc-debug/snip-SEED/ID/{s.cs,r,o}:
r is Roslyn's, o ours. CSC=other compiler, WHY=N: the N most frequent reasons for refusing one."""
import sys,re,os,random,subprocess,concurrent.futures as cf,filecmp,collections
H=os.path.expanduser('~/.cache/'); B=H+'blood-csc'; CSC=os.environ.get('CSC',H+'blood-csc-debug/csc')
v=list(map(int,sys.argv[1:])); n,seed,least=(v[:3]+[300,1,500][len(v[:3]):]); ids=v[3:]; O=f'{H}blood-csc-debug/snip-{seed}'; os.makedirs(O,exist_ok=True)
OPTIONS={'debug':['/debug+','/debug:portable','/optimize-'],'plus':['/debug+','/debug:portable','/optimize+'],'release':['/debug:portable','/optimize+']}; MODE=os.environ.get('MODE','debug')
good=[];cur=None;bad=False
for l in open(B+'/diag/roslyn.txt',encoding='utf-8',newline='\n'):
    if re.match(r'#\d',l):
        if cur is not None and not bad: good.append(cur)
        p=l.split();cur=int(p[0][1:]) if p[1]=='B' else None;bad=False
    elif re.match(r'[A-Z]+\d+ E ',l): bad=True
src=open(B+'/snip/src.pack','rb').read();at=[];p=0
while p<len(src): k=int.from_bytes(src[p:p+4],'little');at.append((p+4,k));p+=4+k
good=[i for i in good if at[i][1]>=least]; random.seed(seed); pick=ids or random.sample(good,min(n,len(good)))
os.environ['DOTNET_ROLL_FORWARD']='LatestMajor'
R=os.path.expanduser('~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll')
rest=['/reference:'+x for x in open(B+'/refs.txt').read().split()]+['/target:library','/deterministic+','/unsafe+','/langversion:preview','/nowarn:RSEXPERIMENTAL006','/warn:0']
for m,o in OPTIONS.items(): open(f'{O}/{m}.rsp','w').write('\n'.join(rest+o))
def pair(i,m,d):
    os.makedirs(d+'/r',exist_ok=True); os.makedirs(d+'/o',exist_ok=True); f=d+'/s.cs'; open(f,'wb').write(src[at[i][0]:at[i][0]+at[i][1]])
    def run(c,to):
        for x in ('s.dll','s.pdb'):
            for z in (d+'/'+x,to+'/'+x):
                if os.path.exists(z): os.remove(z)
        try: p=subprocess.run(c+[f'@{O}/{m}.rsp',f,'/out:'+d+'/s.dll'],capture_output=True,timeout=60,cwd=d); text,code=(p.stdout+p.stderr).decode(errors='replace'),p.returncode
        except subprocess.TimeoutExpired: text,code='timeout',99
        for x in ('s.dll','s.pdb'):
            if os.path.exists(d+'/'+x): os.rename(d+'/'+x,to+'/'+x)
        return text,code
    run(['dotnet',R,'/shared:blood-csc-debug','/keepalive:20','/noconfig','/nologo'],d+'/r')
    if not os.path.exists(d+'/r/s.dll'): return i,'no reference',''
    text,code=run([CSC],d+'/o')
    if not os.path.exists(d+'/o/s.dll'): return i,'refused' if code==1 else 'crash',([l for l in text.split('\n') if 'error' in l or 'not supported' in l] or [text])[0][:200]
    x=[y for y in ('s.dll','s.pdb') if not filecmp.cmp(d+'/r/'+y,d+'/o/'+y,False)]
    return i,'differs' if x else 'same',' '.join(x)
def one(i):
    r=pair(i,MODE,f'{O}/{i}')
    if r[1]!='differs' or MODE=='release' or pair(i,'release',f'{O}/{i}/release')[1]!='same': return r
    return i,f'differs in {MODE} only',r[2]
count=collections.Counter();why=collections.Counter();known=[]
with cf.ThreadPoolExecutor(int(os.environ.get('JOBS','6'))) as ex:
    for i,k,t in ex.map(one,pick):
        count[k]+=1
        if k=='refused': why[re.sub(r'^\S+ ','',t)[:90]]+=1
        elif k=='differs': known.append(i)
        elif k not in ('same','no reference'): print(i,k,t)
if known: print('differs:' if MODE=='release' else 'in release too:',*sorted(known))
print(dict(count),'of',len(good),'to pick from')
for w,k in why.most_common(int(os.environ.get('WHY','0'))): print(k,w)
