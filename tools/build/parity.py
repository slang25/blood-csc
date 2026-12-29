"""parity.py DIR PLAN FILE: same edit by MSBuild and by replay; are the trees the same?"""
import subprocess,os,hashlib,sys,time
D,PLAN,FILE=sys.argv[1:4]; EXTRA=sys.argv[4:]; H=os.path.dirname(os.path.abspath(__file__)); ST=PLAN+".state"
def snap():
    r={}
    for d,ds,fs in os.walk(D):
        ds[:]=[x for x in ds if x!=".git"]
        if any(f"/{x}" in d for x in("obj","bin","artifacts")):
            for f in fs:
                if not f.endswith((".cache",".Up2Date",".cache.json")): p=f"{d}/{f}"; r[p[len(D)+1:]]=hashlib.sha1(open(p,'rb').read()).hexdigest()
    return r
def ms():
    t=time.time(); p=subprocess.run(["dotnet","build","--no-restore","-v:q",*EXTRA],cwd=D,capture_output=True,text=True)
    if p.returncode: sys.exit("msbuild failed "+p.stdout[-1500:])
    return time.time()-t
def rp(*a):
    t=time.time(); p=subprocess.run([sys.executable,H+"/replay.py",PLAN,ST,*a],capture_output=True,text=True); print("  ",flush=True,*[p.stdout.strip()[-1500:],p.stderr[-800:]])
    if p.returncode: open(FILE,"w").write(src); sys.exit("replay failed")
    return time.time()-t
def cmp(a,b): x=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]; return f"{len(a)} files, {len(x)} differ {sorted(x)[:8]}"
src=open(FILE).read()
ms(); base=snap()
if os.path.exists(ST): os.remove(ST)
rp("--record"); print("no-op replay %.2f s"%rp())
EDITS=(("private edit","\ninternal static class BloodProbe { internal static int P() => 41; }\n"),("public edit","\npublic static class BloodProbe2 { public static int P() => 42; }\n"))[:int(os.environ.get("EDITS","2"))]
for name,add in EDITS:
    open(FILE,"w").write(src+add); r=rp(); a=snap()
    open(FILE,"w").write(src); os.utime(FILE); ms(); 
    open(FILE,"w").write(src+add); os.utime(FILE); m=ms(); b=snap()
    print(f"{name}: replay {r:.2f} s, msbuild {m:.2f} s; {cmp(a,b)}",flush=True)
    open(FILE,"w").write(src); os.utime(FILE); ms(); rp("--record")
print("back to base:",cmp(base,snap()))
