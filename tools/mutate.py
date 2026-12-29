# mutate.py !|? [NAME…]: real projects without any `!` that silences a warning, or without the `?` of reference types;
# the messages of both compilers are compared. NAME: core and gold (Roslyn's two), or a project in probe/. Differences: every/mutate-*.txt
import re,sys,os,subprocess,collections,shutil
C=os.path.expanduser('~/.cache/blood-csc');os.chdir(C)
R=os.path.expanduser('~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll')
key=[l.strip() for l in open('cs.rsp') if l.startswith('/keyfile')][0]
MODE=sys.argv[1];W='bang' if MODE=='!' else 'quest'
bang=re.compile(r'(?<=[\w\)\]>"])!(?=[.\)\],;\[?:} ]|$)(?! ?=[^=>])(?!=)',re.M)
def strip(t,cut):
    out=[]
    for l in t.split('\n'):
        code=l.split('//')[0]
        if '"' in code or "'" in code or l.lstrip().startswith(('*','#')): out.append(l); continue
        out.append(cut.sub(lambda m:m[0][:-1],code)+l[len(code):])
    return '\n'.join(out)
def key_of(l):
    m=re.match(r'(.*?\(\d+,\d+(?:,\d+,\d+)?\)): (\w+) (\w+): (.*)',l)
    return (m[1].split('/mutate/')[-1],m[3],m[4]) if m else None
total=collections.Counter()
for p in sys.argv[2:] or ['core','gold']:
    own=p in('core','gold');at=C if own else C+'/probe'
    dll={'core':'Microsoft.CodeAnalysis.dll','gold':'Microsoft.CodeAnalysis.CSharp.dll'}.get(p) or open(f'{at}/{p}/dll').read().strip()
    base=f'/dev/shm/mutate/{p}';shutil.rmtree(base,ignore_errors=True);os.makedirs(base)
    lines=[l.strip() for l in open(f'{at}/{p}/{p}.rsp')];files={}
    for s in lines:
        q=s.strip('"');q=q if q.startswith('/home') else os.path.join(at,q)
        if q.endswith('.cs') and os.path.exists(q): files[s]=(q,open(q,encoding='utf-8-sig',newline='').read())
    cut=bang
    if MODE=='?':
        names=set()
        for _,t in files.values(): names|=set(re.findall(r'\b(?:class|interface|delegate [\w<>?]+|record) ([A-Z]\w*)',t))
        for _,t in files.values(): names-=set(re.findall(r'\b(?:struct|enum) (\w+)',t))
        names|={'string','object','Exception','Type'}
        cut=re.compile(r'\b(?:'+'|'.join(sorted(names))+r')\?(?=[ >,)])(?! *[\w("]+[^;=,)]* : )')
    n=0;rsp=[]
    for s in lines:
        if s not in files: rsp.append(s);continue
        q,t=files[s];u=strip(t,cut);n+=len(t)-len(u);new=base+q;os.makedirs(os.path.dirname(new),exist_ok=True)
        open(new,'w',encoding='utf-8-sig',newline='').write(u);rsp.append('"'+new+'"')
    open(base+'/a.rsp','w').write('\n'.join(rsp))
    args=[f'@{base}/a.rsp',*([key,'/publicsign+'] if own else []),'/warnaserror-',f'/out:{base}/{dll}']
    a=subprocess.run(['dotnet',R,'-noconfig',*args],capture_output=True,text=True,cwd=at,env=dict(os.environ,DOTNET_ROLL_FORWARD='LatestMajor')).stdout
    b=subprocess.run([C+'/bin/csc',*args],capture_output=True,text=True,cwd=at);
    if b.returncode<0: print(p,'crash',b.returncode)
    A={key_of(l) for l in a.split('\n')}-{None};B={key_of(l) for l in b.stdout.split('\n')}-{None}
    total.update(roslyn=len(A),ours=len(B),same=len(A&B),errors=sum(': error ' in l for l in a.split('\n')))
    print(p,'cut',n,'roslyn',len(A),'ours',len(B),'same',len(A&B),'missed',len(A-B),'false',len(B-A),'errors',sum(': error ' in l for l in a.split('\n')),dict(collections.Counter(('missed ' if x in A else 'false ')+x[1] for x in A^B)),flush=True)
    open(f'every/mutate-{W}-{p}.txt','w').write('\n'.join(sorted(['- '+' '.join(x) for x in A-B]+['+ '+' '.join(x) for x in B-A],key=lambda s:s[2:])))
    if 'KEEP' not in os.environ: shutil.rmtree(base)
print(dict(total))
