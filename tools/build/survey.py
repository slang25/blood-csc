import os,re,sys,collections
import xml.etree.ElementTree as ET
R=os.path.expanduser("~/repos"); skip={"runtime","aws-sdk-net","TUnit-worktrees","TUnit-evidence","MSBuildStructuredLog"}
C=collections.Counter; sdk=C();tfm=C();el=C();tgt=C();tasks=C();cond=C();fn=C();props=C();items=C();n=0;repo=collections.defaultdict(lambda:[0,0,0])
hard=C()
for r in sorted(os.listdir(R)):
    if r in skip: continue
    for d,ds,fs in os.walk(f"{R}/{r}"):
        ds[:]=[x for x in ds if x not in("bin","obj",".git","node_modules",".worktrees","worktrees","artifacts")]
        for f in fs:
            if not f.endswith((".csproj",".props",".targets")): continue
            try: root=ET.parse(f"{d}/{f}").getroot()
            except Exception: continue
            t=lambda e:e.tag.split('}')[-1]
            isp=f.endswith(".csproj"); why=set()
            if isp: sdk[root.get("Sdk") or "(none)"]+=1; n+=1
            for e in root.iter():
                k=t(e) if isinstance(e.tag,str) else None
                if not k: continue
                if k=="Target": tgt["csproj" if isp else "imported"]+=1; why.add("custom target")
                if k=="UsingTask": why.add("custom task")
                if k=="Import": why.add("import")
                c=e.get("Condition")
                if c: cond[re.sub(r"'[^'$]*'","'x'",c)]+=1
                for s in list(e.attrib.values())+[e.text or ""]:
                    for m in re.findall(r"\$\(\[[\w.]+\]::\w+|\$\(\w+\.\w+\(|@\([^)]*->|%\(",s): fn[m if '->' not in m else '@(->)']+=1
            for g in root:
                if t(g)=="PropertyGroup":
                    for p in g:
                        if isinstance(p.tag,str): props[t(p)]+=1
                        if t(p) in("TargetFramework","TargetFrameworks") and isp: tfm[(p.text or "")[:60]]+=1
                if t(g)=="ItemGroup":
                    for p in g:
                        if isinstance(p.tag,str): items[t(p)]+=1
            if isp:
                q=repo[r]; q[0]+=1
                if why: q[1]+=1; [hard.update([w]) for w in why]
                if root.get("Sdk") not in("Microsoft.NET.Sdk","Microsoft.NET.Sdk.Web"): q[2]+=1
print("csproj",n); 
for nm,c,k in(("sdk",sdk,12),("csproj with",hard,9),("targets",tgt,3),("functions",fn,30),("properties",props,60),("items",items,40),("tfm",tfm,30),("conditions",cond,25)):
    print("\n#",nm,len(c)); print("; ".join(f"{a} {b}" for a,b in c.most_common(k)))
print("\n# repo: projects / with target,task or import / other sdk"); print("; ".join(f"{a} {'/'.join(map(str,b))}" for a,b in repo.items()))
