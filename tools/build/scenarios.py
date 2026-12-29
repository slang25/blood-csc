"""scenarios.py REPO FILE SLN : the everyday changes, by `dotnet` and by the stand-in, each in a worktree of its own.
WORK holds r/REPO (a clone), w/ (worktrees, made here) and bin/ (the stand-in). N rounds."""
import os,subprocess,sys,time,json,statistics as st
H=os.path.abspath(os.environ["WORK"]); name,file,sln=sys.argv[1:4]; N=int(os.environ.get("N","1"))
base=dict(os.environ,NuGetAudit="false",XDG_CACHE_HOME=H+"/xdg")
def git(d,*a): return subprocess.run(["git","-C",d,"-c","user.name=v","-c","user.email=v@localhost",*a],check=True,capture_output=True,text=True).stdout
out={}
for who in ("dotnet","ours"):
    env=dict(base)
    if who=="ours": env["PATH"]=H+"/bin:"+env["PATH"]; env["BLOOD_DOTNET"]="explain"
    else: env["BLOOD_DOTNET"]="off"
    d=f"{H}/r/{name}"; wt=f"{H}/w/{name}-{who}"
    if os.path.exists(wt): subprocess.run(["git","-C",d,"worktree","remove","--force",wt],check=True,capture_output=True)
    git(d,"worktree","add","-f","--detach",wt,"HEAD")
    f=f"{wt}/{file}"; src=open(f,encoding="utf-8-sig").read(); where=os.path.dirname(f)
    while not [x for x in os.listdir(where) if x.endswith("proj")]: where=os.path.dirname(where)
    proj=[where+"/"+x for x in os.listdir(where) if x.endswith("proj")][0]
    def b(label,n=1):
        t=time.time(); p=subprocess.run(["dotnet","build",sln],cwd=wt,env=env,capture_output=True,text=True); t=time.time()-t
        how="; ".join(l[7:] for l in p.stderr.split("\n") if l.startswith("accel: "))
        out.setdefault(label,{}).setdefault(who,[]).append((t,p.returncode,how))
        if p.returncode: print("FAILED",who,label,[l for l in p.stdout.split("\n") if "error" in l][:2],flush=True)
    if who=="dotnet": subprocess.run(["dotnet","build",sln],cwd=wt,env=env,capture_output=True); subprocess.run(["git","-C",wt,"clean","-xdfq"],check=True)
    b("fresh worktree")
    b("nothing")
    if who=="ours": b("(second recording)")
    open(f,"w").write(src+"\ninternal static class Zz { internal static int P() => 99; }\n"); b("internal member")
    for i in range(N):
        open(f,"w").write(src+f"\ninternal static class Zz {{ internal static int P() => {i+1}; }}\n"); b("body")
        open(where+f"/Zz{i}.cs","w").write(f"internal static class ZzN{i} {{ }}\n"); b("new file")
        s=open(proj,encoding="utf-8-sig").read(); open(proj,"w").write(s.replace("</Project>",f"<!-- {i} --></Project>")); b("project comment")
        git(wt,"commit","-qam","x","--allow-empty"); b("commit")
print(f"\n== {name}  (SDK {subprocess.run(['dotnet','--version'],cwd=wt,env=dict(base,BLOOD_DOTNET='off'),capture_output=True,text=True).stdout.strip()})")
for l,v in out.items():
    m={w:st.median([x[0] for x in v[w]]) if w in v else 0 for w in ('dotnet','ours')}
    print(f"{l:18} dotnet {m['dotnet']:7.2f}  ours {m['ours']:7.3f}   {v['ours'][-1][2][:170]}")
