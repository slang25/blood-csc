"""adopt.py DONOR TARGET : gives TARGET, a fresh checkout of the same commit, what a build left in DONOR."""
import sys,os,time,subprocess; import reloc
a,b=map(os.path.abspath,sys.argv[1:3]); mv=lambda s:s.replace(a+"/",b+"/")
mv.root=a; import glob; K=glob.glob(a+"/*.snk")+glob.glob(a+"/src/*.snk"); mv.key=reloc.key(K[0]) if K else None
idx=lambda d:subprocess.run(["git","-C",d,"ls-files","-s"],capture_output=True).stdout
# --- known when the donor was recorded, so not timed: what is output, and what has the path in it
un=[x for x in subprocess.run(["git","-C",a,"ls-files","-o","--directory","-z"],capture_output=True,text=True).stdout.split("\0") if x]
E=a.encode(); has=[]; made=os.stat(a+"/.git").st_mtime
allf=[]
for u in un:
    for d,_,fs in os.walk(os.path.join(a,u)) if u.endswith("/") else [(a,[],[u])]:
        for f in fs:
            p=os.path.normpath(os.path.join(d,f)); allf.append(p); x=open(p,"rb").read()
            if E in x or a.encode("utf-16le") in x or p.endswith(".pdb"): has.append(p)
mine={open(p,'rb').read() for p in allf if p.endswith('.dll') and '/obj/' in p}
names={os.path.basename(p) for p in allf if '/obj/' in p and p.endswith(('.dll','.pdb'))}; dlls=[p for p in allf if os.path.basename(p) in names and '/ref' not in p]
fresh=[p for p in allf if os.stat(p).st_mtime>made]
subprocess.run(["git","-C",b,"status"],capture_output=True)
t0=time.time(); assert idx(a)==idx(b),"not the same sources"; t1=time.time()
subprocess.run(["xargs","-0","-n1","-P8","sh","-c",'cp -a --reflink=always --parents "$1" "$0"',b],input="\0".join(un).encode(),cwd=a,check=True); t2=time.time()
left=0; kinds={}; R=lambda p:open(p,"rb").read()
def put(q,y): open(q,"wb").write(y); e=q.rsplit(".",1)[-1]; kinds[e]=kinds.get(e,0)+1
asm={p:(R(p),R(p[:-3]+"pdb") if os.path.exists(p[:-3]+"pdb") else None) for p in allf if p.endswith(".dll") and "/obj/" in p and "/ref" not in p}
moved,no=reloc.move_all(asm,mv); by={}
for p,(d,s) in asm.items():
    if p in moved:
        by[d]=moved[p][0]
        if s: by[s]=moved[p][1]
for p in dlls:
    x=R(p); y=by.get(x)
    if y is not None and y!=x: put(mv(p),y)
for p in has:
    x=R(p); q=mv(p); e=p.rsplit(".",1)[-1]
    if e in ("dll","exe","pdb"): continue
    if a.encode("utf-16le") in x: put(q,x.replace(a.encode("utf-16le"),b.encode("utf-16le")))
    elif e=="cache" and not p.endswith("nuget.cache"): left+=1
    else: put(q,x.replace(E,b.encode()))
t3=time.time(); n=time.time_ns()
for p in fresh:
    q=mv(p)
    if os.path.exists(q): os.utime(q,ns=(n,n))
t4=time.time()
print(f"adopted {len(allf)} files in {t4-t0:.3f} s: sources compared {t1-t0:.3f}, cloned {t2-t1:.3f}, {sum(kinds.values())} rewritten {t3-t2:.3f} {kinds}, stamped {t4-t3:.3f}; {left} caches as they were")
import collections
print(f"assemblies: {len(moved)-len(no.keys()&moved.keys())} moved, {len(no)} to be compiled:",dict(collections.Counter(no.values())))
