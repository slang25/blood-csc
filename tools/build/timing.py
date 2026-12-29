import subprocess,sys,time,os,statistics as st
S=sys.argv[1]; H=S+"/scripts"
def t(cmd,cwd):
    a=time.time(); p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)
    if p.returncode: print("FAIL",cmd[:3],p.stdout[-600:],p.stderr[-300:])
    return time.time()-a,p.stdout
for name,d,f,x in (("sln10 (.NET 11)",S+"/w/n11/sln10","L0/Class1.cs",[]),("FusionCache (.NET 10)",S+"/real/FusionCache","src/ZiggyCreatures.FusionCache/Backplane/BackplaneConnectionInfo.cs",["-p:NuGetAudit=false"]),("JustSaying (.NET 10)",S+"/real/JustSaying","src/JustSaying.Models/Message.cs",[])):
    F=d+"/"+f; src=open(F).read(); plan=S+"/logs/"+{"s":"sln","F":"fc","J":"js"}[name[0]]+".json"
    ms=["dotnet","build","--no-restore","-v:q",*x]; rp=[sys.executable,H+"/replay.py",plan,plan+".state"]
    k=[0]
    def edit(): k[0]+=1; open(F,"w").write(src+f"\ninternal static class BloodProbe {{ internal static int P() => {k[0]}; }}\n")
    try:
        edit(); t(ms,d); t(ms,d); t(rp+["--record"],d)
        a=[t(ms,d)[0] for _ in range(3)]; r=[t(["dotnet","build","-v:q",*x],d)[0] for _ in range(2)]; b=[t(rp,d)[0] for _ in range(3)]
        m=[]
        for _ in range(4): edit(); m.append(t(ms,d)[0])
        q=[]
        t(rp+["--record"],d)
        for _ in range(4): edit(); z=t(rp,d); q.append(z[0])
        print(f"{name}: no-op msbuild {st.median(a):.2f} (with restore {min(r):.2f}) replay {st.median(b):.2f} | body edit msbuild {st.median(m[1:]):.2f} replay {st.median(q[1:]):.2f}\n    {z[1].strip()}\n    all: {[round(v,2) for v in m]} {[round(v,2) for v in q]}",flush=True)
    finally: open(F,"w").write(src)
