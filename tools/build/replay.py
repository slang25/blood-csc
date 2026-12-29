"""replay.py PLAN STATE [--record]: does what the recorded build would do, without MSBuild."""
import json,os,sys,hashlib,shlex,socket,struct,uuid,shutil,time,re,subprocess
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
T0=time.time(); plan=json.load(open(sys.argv[1])); SP=sys.argv[2]
st=json.load(open(SP)) if os.path.exists(SP) else {"files":{},"nodes":{},"globs":{},"evalin":{}}
F=st["files"]; hashed=0
def sha(p):
    global hashed
    try: s=os.stat(p)
    except FileNotFoundError: return None
    k=[s.st_mtime_ns,s.st_size]; o=F.get(p)
    if o and o[0]==k: return o[1]
    hashed+=1; h=hashlib.sha1(open(p,"rb").read()).hexdigest(); F[p]=[k,h]; return h
SDK=os.environ["DOTNET_ROOT"]
nodes=[]
def split(c):
    """As csc splits a response file: quotes group, and stay unless they are around the whole word."""
    o=[];w="";q=False
    for ch in c:
        if ch=='"': q=not q
        if ch==" " and not q:
            if w: o.append(w)
            w=""
        else: w+=ch
    if w: o.append(w)
    return [x[1:-1] if len(x)>1 and x[0]==x[-1]=='"' and x.count('"')==2 else x for x in o]
for c in plan["compiles"]:
    a=split(c["cmd"]); i=next(i for i,x in enumerate(a) if os.path.basename(x) in("csc","csc.dll","csc.exe")); csc=a[i]; a=a[i+1:]
    d=os.path.dirname(c["project"]); ab=lambda p:os.path.normpath(os.path.join(d,p)); ins=[];out=refout=None
    for x in a:
        x=x.replace('"',"")
        m=re.match(r"/(reference|r|analyzer|a|additionalfile|analyzerconfig|resource|res|linkresource|keyfile|ruleset|win32icon|win32manifest|sourcelink|embed|appconfig|link):(.*)$",x)
        if m:
            v=m[2].split(",")[0] if m[1] in("resource","res") else m[2]
            v=re.sub(r"^[\w,]+=","",v) if m[1] in("reference","r") else v
            ins+=[ab(q) for q in v.split(";") if q]
        elif x.startswith("/out:"): out=ab(x[5:])
        elif x.startswith("/refout:"): refout=ab(x[8:])
        elif not (x.startswith("/") and ":" in x) and x.endswith(".cs"): ins.append(ab(x))
    ref=refout.replace("/refint/","/ref/") if refout else None
    nodes.append(dict(project=c["project"],dir=d,csc=csc,args=a,ins=ins,out=out,refout=refout,ref=ref,key=hashlib.sha1("\0".join(a).encode()).hexdigest()))
# is the plan still the plan? project files and imports outside the SDK, and which sources exist
evalin=[p for p in set(plan["imports"])|{n["project"] for n in nodes} if not p.startswith(SDK)]
def globs():
    r={}
    for d in {n["dir"] for n in nodes}:
        l=[]
        for q,ds,fs in os.walk(d):
            ds[:]=[x for x in ds if x not in("bin","obj") and x[0]!="."]
            l+=[f"{q}/{f}" for f in fs if f.endswith((".cs",".cshtml",".razor",".resx",".json"))]
        r[d]=hashlib.sha1("\n".join(sorted(l)).encode()).hexdigest()
    return r
g=globs(); ev={p:sha(p) for p in evalin}
if "--record" in sys.argv: st["globs"]=g; st["evalin"]=ev
elif st["globs"]!=g or st["evalin"]!=ev:
    print("STALE PLAN:",[p for p in ev if st["evalin"].get(p)!=ev[p]][:3],[p for p in g if st["globs"].get(p)!=g[p]][:3]); sys.exit(3)
def digest(n): return hashlib.sha1((n["key"]+"".join(f"{p}{sha(p)}" for p in n["ins"])).encode()).hexdigest()
PIPE="blood-fastpath-"+hashlib.sha1(nodes[0]["csc"].encode()).hexdigest()[:10]
def s_(v): return struct.pack("<i",len(v.encode("utf-16-le"))//2)+v.encode("utf-16-le")
def b_(v):
    e=v.encode("utf-16-le"); n=len(e); h=b""
    while n>127: h+=bytes([n&127|128]); n>>=7
    return h+bytes([n])+e
def connect(csc):
    path="/tmp/"+PIPE
    for k in range(200):
        s=socket.socket(socket.AF_UNIX); s.settimeout(40)
        try: s.connect(path); return s
        except OSError:
            if k==0: subprocess.Popen(["dotnet",os.path.join(os.path.dirname(csc),"VBCSCompiler.dll"),"-pipename:"+PIPE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
            time.sleep(.05)
    raise SystemExit("no compiler server")
def compiler_hash(csc):
    k="hash:"+csc
    if k not in st:
        b=open(os.path.join(os.path.dirname(csc),"VBCSCompiler.dll"),"rb").read(); st[k]=[x.decode() for x in dict.fromkeys(re.findall(rb"\x01\x00\x28([0-9a-f]{40})\x00\x00",b))]
    return st[k]
def compile_(n):
    for h in compiler_hash(n["csc"]):
        ar=[(0x51147221,0,n["dir"]),(0x51147226,0,"/tmp/")]+[(0x51147222,i,x) for i,x in enumerate(n["args"])]
        b=b_(str(uuid.uuid4()))+struct.pack("<I",0x44532521)+b_(h)+struct.pack("<i",len(ar))+b"".join(struct.pack("<ii",a,i)+s_(v) for a,i,v in ar)
        s=connect(n["csc"]); s.sendall(struct.pack("<i",len(b))+b)
        def rd(k):
            r=b""
            while len(r)<k:
                q=s.recv(k-len(r))
                if not q: raise EOFError
                r+=q
            return r
        L,=struct.unpack("<i",rd(4)); r=rd(L); t,=struct.unpack("<i",r[:4])
        if t==1: rc,=struct.unpack("<i",r[4:8]); return rc,r[9:]
    return -1,("server answered type %d: "%t).encode("utf-16-le")+r[8:]
T1=time.time(); built=[];fail=[]
by={}; 
for n in nodes: by[n["out"]]=n; 
for n in nodes:
    if n["ref"]: by[n["ref"]]=n
COP=[]; seen=set()
for a,b in plan["copies"]:
    if (a,b) not in seen and a!=b: seen.add((a,b)); COP.append((a,b))
made={}
for n in nodes:
    made[n["out"]]=n
    pdb=os.path.splitext(n["out"])[0]+".pdb"; made[pdb]=n
for _ in range(9):
    k=len(made)
    for a,b in COP:
        if a in made and b not in made: made[b]=made[a]
    if len(made)==k: break
for b,n in made.items(): by.setdefault(b,n)
mine={id(n):[] for n in nodes}
for a,b in COP:
    if a in made and made.get(b) is made[a]: mine[id(made[a])].append((a,b))
cp=0
def copy(l):
    global cp
    for s,d in l:
        if os.path.exists(s) and sha(s)!=sha(d): os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copy2(s,d); F.pop(d,None); cp+=1
deps={id(n):{id(by[p]) for p in n["ins"] if p in by and by[p] is not n} for n in nodes}
done=set(); pend=list(nodes)
def work(n):
    d=digest(n)
    if st["nodes"].get(n["out"])==d and os.path.exists(n["out"]): return
    if "--record" in sys.argv: st["nodes"][n["out"]]=d; return
    rc,o=compile_(n)
    if rc: fail.append((n["project"],rc,o.decode("utf-16-le","replace")[:1500])); return
    built.append(os.path.basename(n["project"]))
    if n["ref"] and sha(n["refout"])!=sha(n["ref"]): shutil.copy2(n["refout"],n["ref"])
    copy(mine[id(n)]); st["nodes"][n["out"]]=d
with ThreadPoolExecutor(6) as ex:
    run={}
    while pend or run:
        for n in [n for n in pend if deps[id(n)]<=done]: pend.remove(n); run[ex.submit(work,n)]=n
        if not run: raise SystemExit("cycle")
        for f in wait(run,return_when=FIRST_COMPLETED)[0]: f.result(); done.add(id(run.pop(f)))
        if fail: break
T2=time.time()
if not fail and "--record" not in sys.argv: copy([c for c in COP if c[0] not in made])
json.dump(st,open(SP,"w"))
for f in fail: print("FAILED",*f)
print(f"replay: {len(nodes)} compiles in plan, built {len(built)}, copied {cp}, hashed {hashed}; check {T1-T0:.3f} compile {T2-T1:.3f} copy {time.time()-T2:.3f} total {time.time()-T0:.3f}")
sys.exit(1 if fail else 0)
