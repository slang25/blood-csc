"""A throwaway MSBuild evaluator: properties, imports and items, nothing executed. Scored against MSBuild's own binlog."""
import os,re,sys,json,time,collections,fnmatch,platform
import xml.etree.ElementTree as ET
class Unsupported(Exception): pass
XML={}
def load(p):
    if p not in XML: XML[p]=ET.parse(p).getroot()
    return XML[p]
def tag(e): return e.tag.split('}')[-1] if isinstance(e.tag,str) else '#'
def esc(s): return re.sub(r"[%*?@$();']",lambda m:"%%%02x"%ord(m[0]),s)
def unesc(s): return re.sub(r"%([0-9a-fA-F]{2})",lambda m:chr(int(m[1],16)),s) if "%" in s else s
class Ver:
    def __init__(s,t):
        if isinstance(t,Ver): s.p=t.p; return
        t=str(t); 
        if not re.fullmatch(r"\d+(\.\d+){1,3}",t): raise ValueError("version "+t)
        s.p=[int(x) for x in t.split(".")]
    def __str__(s): return ".".join(map(str,s.p))
def vparse(t):
    t=str(t).strip().lstrip("vV"); t=re.split(r"[-+]",t)[0]; p=[int(x) for x in t.split(".")]; return p+[0]*(4-len(p))
def norm(p): p=p.replace("\\","/"); return p
def full(p,cwd):
    r=os.path.normpath(os.path.join(cwd,norm(p))); r=r.replace("//","/") 
    return r+("/" if norm(p).endswith("/") and r!="/" else "")
def tostr(v):
    if v is None: return ""
    if v is True: return "True"
    if v is False: return "False"
    if isinstance(v,list): return ";".join(map(tostr,v))
    if isinstance(v,float) and v==int(v): return str(int(v))
    return str(v)
def tfi(t):
    t=t.split("-")[0].lower()
    if t.startswith("netstandard"): return ".NETStandard",t[11:]
    if t.startswith("netcoreapp"): return ".NETCoreApp",t[10:]
    m=re.fullmatch(r"net(\d+)\.(\d+)",t)
    if m: return (".NETCoreApp" if int(m[1])>=5 else ".NETFramework"),t[3:]
    m=re.fullmatch(r"net(\d+)",t)
    if m: d=m[1]; return (".NETFramework",".".join(d)) if d[0] in"1234" else (".NETCoreApp",d+".0")
    return "Unsupported","0.0"
def compatible(a,b):
    (i,v),(j,w)=tfi(a),tfi(b); V=lambda x:[int(q) for q in x.split(".")]
    pa,pb=(a.split("-")+[""])[1],(b.split("-")+[""])[1]
    if pb and re.sub(r"[\d.]","",pa)!=re.sub(r"[\d.]","",pb): return False
    if i==j: return V(v)>=V(w)
    if j==".NETStandard": return i==".NETCoreApp" and (V(v)>=[2,0] or V(w)<=[1,6]) and (V(w)<=[2,0] or V(v)>=[3,0]) or i==".NETFramework" and V(w)<=[2,0] and V(v)>=[4,6,1]
    return False
REOPT=lambda a:re.I if len(a) and "IgnoreCase" in str(a[0]) else 0
def netre(p): return re.sub(r"\(\?<(\w+)>",r"(?P<\1>",p)
def netsub(r): return re.sub(r"\$\{(\w+)\}",r"\\g<\1>",re.sub(r"\$(\d)",r"\\g<\1>",r))
class Eval:
    def __init__(s,project,globals_,env,seed,sdkroot,workload):
        s.cwd=os.path.dirname(globals_.get("SolutionPath",project)); s.proj=project; s.dir=os.path.dirname(project); s.P={}; s.G={k.lower() for k in globals_}; s.sdkroot=sdkroot; s.workload=workload
        s.names={}; s.imports=[]; s.groups=[]; s.defs=collections.defaultdict(dict); s.I=collections.defaultdict(list); s.stack=[]; s.bad=collections.Counter()
        for k,v in env.items(): s.set(k,v)
        s.envkeys=set(s.P)
        for k,v in seed.items(): s.set(k,v)
        d,f=os.path.split(project); n,x=os.path.splitext(f)
        for k,v in dict(MSBuildProjectFullPath=project,MSBuildProjectDirectory=d,MSBuildProjectFile=f,MSBuildProjectName=n,MSBuildProjectExtension=x,MSBuildProjectDirectoryNoRoot=d.lstrip("/"),MSBuildStartupDirectory=d).items(): s.set(k,v)
        for k,v in globals_.items(): s.set(k,v)
    def set(s,k,v): s.P[k.lower()]=v; s.names[k.lower()]=k
    def get(s,k):
        k=k.lower()
        if k.startswith("msbuildthisfile") and s.stack:
            f=s.stack[-1]; d,b=os.path.split(f)
            return {"msbuildthisfile":b,"msbuildthisfilefullpath":f,"msbuildthisfiledirectory":d+"/","msbuildthisfilename":os.path.splitext(b)[0],"msbuildthisfileextension":os.path.splitext(b)[1],"msbuildthisfiledirectorynoroot":d.lstrip("/")+"/"}[k]
        return s.P.get(k,"")
    # ---- $( )
    def close(s,t,i):
        d=1;q=None
        while i<len(t):
            c=t[i]
            if q: q=None if c==q else q
            elif c in"'`\"" : q=c
            elif c=="(": d+=1
            elif c==")":
                d-=1
                if d==0: return i
            i+=1
        # an odd quote inside: without quotes
        i=t.find(")"); return i
    def x(s,t,items=True):
        if t is None: return ""
        if "$(" in t:
            o="";i=0
            while True:
                j=t.find("$(",i)
                if j<0: o+=s.adj(t[i:]); break
                e=s.close(t,j+2); o+=s.adj(t[i:j])+tostr(s.body(t[j+2:e])); i=e+1
            t=o
        else: t=s.adj(t)
        return t
    def adj(s,t):
        """Backslashes become slashes where that gives something that looks like a Unix path."""
        if "\\" not in t or t.startswith("\\\\"): return t
        n=t.replace("\\","/")
        if n[0]=="/": return n
        a=n.split("/")[0]; return n if a and os.path.isdir(os.path.join(s.cwd,a)) else t
    def args(s,t):
        o=[];d=0;q=None;w=""
        for c in t:
            if q: 
                w+=c
                if c==q: q=None
                continue
            if c in"'`\"": q=c
            elif c=="(": d+=1
            elif c==")": d-=1
            if c=="," and d==0: o.append(w); w=""; continue
            w+=c
        if w.strip() or o: o.append(w)
        r=[]
        for a in o:
            a=a.strip()
            if len(a)>1 and a[0]==a[-1] and a[0] in"'`\"": r.append(unesc(s.x(a[1:-1])))
            elif a.lower()=="null": r.append(None)
            elif a.startswith("$(") and s.close(a,2)==len(a)-1: v=s.body(a[2:-1]); r.append(v)
            else: r.append(unesc(s.x(a)))
        return r
    def body(s,b):
        b=b.strip()
        if re.fullmatch(r"[\w-]+",b): return s.get(b)
        m=re.match(r"\[([\w.]+)\]::(\w+)",b)
        if m:
            i=m.end(); a=None
            if i<len(b) and b[i]=="(": e=s.close(b,i+1); a=s.args(b[i+1:e]); i=e+1
            v=s.static(m[1],m[2],a)
        elif b.lower().startswith("registry:"): return ""
        else:
            m=re.match(r"[\w-]+",b)
            if not m: raise Unsupported("$("+b)
            v=s.get(m[0]); i=m.end()
        while i<len(b):
            if b[i]=="[":
                e=b.index("]",i); v=v[int(s.x(b[i+1:e]))]; i=e+1; continue
            if b[i].isspace(): i+=1; continue
            m=re.match(r"\.(\w+)",b[i:])
            if not m: raise Unsupported("$("+b)
            i+=m.end(); a=None
            if i<len(b) and b[i]=="(": e=s.close(b,i+1); a=s.args(b[i+1:e]); i=e+1
            v=s.member(v,m[1],a)
        return v
    def member(s,v,n,a):
        l=n.lower()
        if isinstance(v,Ver):
            if l in("major","minor","build","revision"): k=("major","minor","build","revision").index(l); return v.p[k] if k<len(v.p) else -1
            if l=="tostring": return ".".join(map(str,v.p[:int(a[0])])) if a else str(v)
        if isinstance(v,re.Match) or v is None and l in("success","groups","value"):
            if l=="success": return v is not None
            if l=="value": return v[0] if v else ""
            if l=="groups": return [v[0]]+list(v.groups()) if v else [""]*9
        if isinstance(v,list) and l in("length","count"): return len(v)
        if isinstance(v,list) and l=="get_item": return v[int(a[0])]
        if isinstance(v,time.struct_time):
            if l=="year": return v.tm_year
            if l=="tostring": return time.strftime({"yyyy":"%Y"}.get(a[0],"%Y-%m-%d"),v) if a else ""
        v=tostr(v); A=[tostr(q) for q in a or []]; ci=len(A)>1 and "IgnoreCase" in A[-1]
        f=(lambda q:q.lower()) if ci else (lambda q:q)
        if l=="length": return len(v)
        if l in("tolower","tolowerinvariant"): return v.lower()
        if l in("toupper","toupperinvariant"): return v.upper()
        if l=="trim": return v.strip(A[0] if A else None)
        if l=="trimstart": return v.lstrip("".join(A) if A else None)
        if l=="trimend": return v.rstrip("".join(A) if A else None)
        if l=="startswith": return f(v).startswith(f(A[0]))
        if l=="endswith": return f(v).endswith(f(A[0]))
        if l=="contains": return f(A[0]) in f(v)
        if l=="replace": return v.replace(A[0],A[1])
        if l=="split": return re.split("["+re.escape("".join(A[0] if len(A)==1 else A))+"]",v)
        if l=="substring": k=int(A[0]); return v[k:k+int(A[1])] if len(A)>1 else v[k:]
        if l=="indexof": return v.find(A[0])
        if l=="lastindexof": return v.rfind(A[0])
        if l=="equals": return f(v)==f(A[0])
        if l=="compareto": return (v>A[0])-(v<A[0])
        if l=="tostring": return v
        if l=="padleft": return v.rjust(int(A[0]),(A+[" "])[1])
        if l=="remove": return v[:int(A[0])] if len(A)<2 else v[:int(A[0])]+v[int(A[0])+int(A[1]):]
        if l=="insert": return v[:int(A[0])]+A[1]+v[int(A[0]):]
        raise Unsupported("."+n)
    def static(s,t,n,a):
        k=(t.split(".")[-1]+"."+n).lower(); A=[tostr(q) for q in a or []]; P=os.path
        if t=="MSBuild":
            if n.lower().startswith("version"):
                x,y=vparse(A[0]),vparse(A[1]); return {"versiongreaterthanorequals":x>=y,"versiongreaterthan":x>y,"versionlessthan":x<y,"versionlessthanorequals":x<=y,"versionequals":x==y,"versionnotequals":x!=y}[n.lower()]
            n=n.lower()
            if n=="isosplatform": return A[0].lower()==platform.system().lower()
            if n in("isosunixlike",): return True
            if n=="ensuretrailingslash": return A[0] if not A[0] or A[0][-1] in"/\\" else A[0]+"/"
            if n=="valueordefault": return A[0] or A[1]
            if n=="normalizepath": return full(P.join(*[norm(q) for q in A]),s.dir)
            if n=="normalizedirectory": return full(P.join(*[norm(q) for q in A]),s.dir).rstrip("/")+"/"
            if n in("getdirectorynameoffileabove","getpathoffileabove"):
                d,f=(A[0],A[1]) if n[3]=="d" else ((A+[P.dirname(s.stack[-1])])[1],A[0]); d=full(d,s.dir).rstrip("/")
                while True:
                    if P.exists(P.join(d or "/",f)): return d if n[3]=="d" else P.join(d,f)
                    if d in("","/"): return ""
                    d=P.dirname(d)
            if n=="istargetframeworkcompatible": return compatible(A[0],A[1])
            if n=="gettargetframeworkidentifier": return tfi(A[0])[0]
            if n=="gettargetframeworkversion":
                v=tfi(A[0])[1]; c=int(A[1]) if len(A)>1 else 2; q=v.split("."); return ".".join((q+["0"]*c)[:max(c,len(q))])
            if n=="gettargetplatformidentifier": m=re.match(r"[^-]+-([a-zA-Z]+)",A[0]); return m[1] if m else ""
            if n=="gettargetplatformversion": m=re.match(r"[^-]+-[a-zA-Z]+([\d.]+)",A[0]); return m[1] if m else "0.0"
            if n=="filtertargetframeworks": return ";".join(q for q in A[0].split(";") if any(tfi(q)==tfi(w) for w in A[1].split(";")))
            if n=="makerelative": r=P.relpath(norm(A[1]),norm(A[0])); return r+("/" if A[1].endswith(("/","\\")) else "")
            if n=="escape": return esc(A[0])
            if n=="unescape": return unesc(A[0])
            if n in("add","subtract","multiply","divide"): x,y=float(A[0]),float(A[1]); return {"add":x+y,"subtract":x-y,"multiply":x*y,"divide":x/y}[n]
            if n=="isrunningfromvisualstudio": return False
            if n=="gettoolsdirectory32" or n=="gettoolsdirectory64" or n=="getmsbuildextensionspath": return s.sdkroot
            if n=="getmsbuildsdkspath": return s.sdkroot+"/Sdks"
            if n=="doestaskhostexist": return A[0].lower() in("currentruntime","net") 
            if n in("getregistryvalue","getregistryvaluefromview"): return ""
            if n=="areFeaturesEnabled".lower(): return True
            if n=="bitwiseor": return int(A[0])|int(A[1])
            if n=="bitwiseand": return int(A[0])&int(A[1])
            if n=="stablestringhash": return 0
            if n=="substringbyasciichars": return A[0][int(A[1]):int(A[1])+int(A[2])]
            if n=="getcurrenttoolsdirectory" : return s.sdkroot
        if k=="path.combine": return P.join(*[norm(q) for q in A])
        if k=="path.getfullpath": return full(A[0],A[1] if len(A)>1 else s.dir)
        if k=="path.getdirectoryname": return P.dirname(norm(A[0]))
        if k=="path.getfilename": return P.basename(norm(A[0]))
        if k=="path.getfilenamewithoutextension": return P.splitext(P.basename(norm(A[0])))[0]
        if k=="path.getextension": return P.splitext(A[0])[1]
        if k=="path.ispathrooted": return norm(A[0]).startswith("/")
        if k=="path.directoryseparatorchar" or k=="path.altdirectoryseparatorchar": return "/"
        if k=="path.pathseparator": return ":"
        if k=="path.gettemppath": return "/tmp/"
        if k=="path.getrandomfilename": return "random.xyz"
        if k=="path.getpathroot": return "/"
        if k=="path.changeextension": return P.splitext(A[0])[0]+A[1]
        if k=="file.exists": return P.isfile(full(A[0],s.dir))
        if k=="directory.exists": return P.isdir(full(A[0],s.dir))
        if k=="file.readalltext": return open(full(A[0],s.dir),encoding="utf-8-sig").read()
        if k=="directory.getfiles": d=full(A[0],s.dir); return [P.join(d,f) for f in sorted(os.listdir(d)) if fnmatch.fnmatch(f,(A+["*"])[1])]
        if k=="directory.getparent": return P.dirname(A[0].rstrip("/"))
        if k in("version.parse","version.new"): return Ver(A[0])
        if k in("string.copy","string.new"): return A[0]
        if k=="string.isnullorempty": return not A[0]
        if k=="string.isnullorwhitespace": return not A[0].strip()
        if k=="string.join": return A[0].join(A[1:])
        if k=="string.concat": return "".join(A)
        if k=="string.format": return re.sub(r"\{(\d)\}",lambda m:A[1+int(m[1])],A[0])
        if k=="string.equals" : return A[0].lower()==A[1].lower() if len(A)>2 and "IgnoreCase" in A[2] else A[0]==A[1]
        if k=="string.compare": return (A[0]>A[1])-(A[0]<A[1])
        if k=="regex.replace": return re.sub(netre(A[1]),netsub(A[2]),A[0],flags=REOPT(A[3:]))
        if k=="regex.ismatch": return re.search(netre(A[1]),A[0],REOPT(A[2:])) is not None
        if k=="regex.match": return re.search(netre(A[1]),A[0],REOPT(A[2:]))
        if k=="regex.split": return re.split(netre(A[1]),A[0])
        if k=="environment.getenvironmentvariable": return os.environ.get(A[0],"")
        if k=="environment.machinename": return platform.node()
        if k=="environment.newline": return "\n"
        if k=="environment.getfolderpath": return {"UserProfile":os.path.expanduser("~"),"LocalApplicationData":os.path.expanduser("~/.local/share"),"ApplicationData":os.path.expanduser("~/.config")}.get(A[0].split(".")[-1],"")
        if k=="runtimeinformation.osarchitecture" or k=="runtimeinformation.processarchitecture": return "X64"
        if k=="runtimeinformation.isosplatform": return "linux" in A[0].lower()
        if k in("datetime.now","datetime.utcnow"): return time.gmtime()
        if k=="guid.newguid": return "guid"
        if k=="cultureinfo.currentuiculture": return ""
        if k=="convert.toint32": return int(A[0])
        if t.endswith("ToolLocationHelper"): return ""
        if k.startswith("operatingsystem.is"): return k.endswith("linux")
        raise Unsupported(f"[{t}]::{n}")
    # ---- conditions
    def cond(s,c,item=None):
        if c is None or not c.strip(): return True
        t=re.findall(r"\s+",""); i=0;tok=[]
        while i<len(c):
            ch=c[i]
            if ch.isspace(): i+=1
            elif ch=="'":
                j=i+1
                while c[j]!="'":
                    j=s.close(c,j+2)+1 if c[j:j+2] in("$(","@(","%(") else j+1
                tok.append(("s",c[i+1:j])); i=j+1
            elif c[i:i+2] in("$(","@(","%("): j=s.close(c,i+2); tok.append(("s",c[i:j+1])); i=j+1
            elif c[i:i+2] in("==","!=","<=",">="): tok.append(("o",c[i:i+2])); i+=2
            elif ch in"<>()!,": tok.append(("o",ch)); i+=1
            else: m=re.match(r"[\w.\-+]+",c[i:]); 
            if not(ch.isspace() or ch in"'$@%<>()!,=" ):
                if not m: raise Unsupported("condition "+c)
                w=m[0]; tok.append(("o",w.lower()) if w.lower() in("and","or") else ("w",w)); i+=len(w)
        s.k=0
        def pk(): return tok[s.k] if s.k<len(tok) else ("e","")
        def nx(): r=pk(); s.k+=1; return r
        def val(t): return unesc(s.items_in(s.x(t[1]),item,";"))
        def tb(v):
            l=v.strip().lower()
            if l in("true","on","yes","!false","!off","!no"): return True
            if l in("false","off","no","!true","!on","!yes"): return False
            raise Unsupported(f"not a boolean: '{v}' in {c}")
        def num(v):
            try: return int(v,16) if v.lower().startswith("0x") else float(v)
            except ValueError: return None
        def fac(ev):
            t=nx()
            if t==("o","!"): return not fac(ev) if ev else fac(ev)
            if t==("o","("): r=orr(ev); assert nx()==("o",")"),c; return r
            if t[0]=="w" and pk()==("o","("):
                nx(); a=nx(); assert nx()==("o",")"),c
                if not ev: return False
                v=val(a)
                if t[1].lower()=="exists": return any(os.path.exists(full(q,os.path.dirname(s.stack[-1]) if 0 else s.dir)) for q in [v] if q.strip())
                if t[1].lower()=="hastrailingslash": return v[-1:] in("/","\\")
                raise Unsupported(t[1])
            if pk()[0]=="o" and pk()[1] in("==","!=","<",">","<=",">="):
                o=nx()[1]; u=nx()
                if not ev: return False
                x,y=val(t),val(u); nxx,ny=num(x),num(y)
                if o in("==","!="):
                    if nxx is not None and ny is not None: r=nxx==ny
                    else:
                        try: r=tb(x)==tb(y)
                        except Unsupported: r=x.lower()==y.lower()
                    return r if o=="==" else not r
                if nxx is None or ny is None: nxx,ny=vparse(x),vparse(y)
                return {"<":nxx<ny,">":nxx>ny,"<=":nxx<=ny,">=":nxx>=ny}[o]
            return tb(val(t)) if ev else False
        def an(ev):
            r=fac(ev)
            while pk()==("o","and"): nx(); q=fac(ev and r); r=r and q
            return r
        def orr(ev):
            r=an(ev)
            while pk()==("o","or"): nx(); q=an(ev and not r); r=r or q
            return r
        r=orr(True)
        if s.k!=len(tok): raise Unsupported("condition "+c)
        return r
    # ---- pass 1
    def sdkpath(s,sdk,file):
        n,_,v=sdk.partition("/"); 
        if n.lower().startswith("microsoft.net.sdk.workload"): return s.workload if "Manifest" in n else []
        for d in(f"{s.sdkroot}/Sdks/{n}/Sdk",os.path.expanduser(f"~/.nuget/packages/{n.lower()}/{v}/Sdk")):
            if os.path.isdir(d): return [d+"/"+file]
        raise Unsupported("SDK "+sdk)
    def imp(s,paths,frm):
        for p in paths:
            s.imports.append(p); s.file(p)
    def file(s,p):
        r=load(p); s.stack.append(p); sdk=r.get("Sdk")
        if sdk:
            for q in sdk.split(";"): s.imp(s.sdkpath(q.strip(),"Sdk.props"),p)
        s.nodes(r)
        if sdk:
            for q in sdk.split(";"): s.imp(s.sdkpath(q.strip(),"Sdk.targets"),p)
        s.stack.pop()
    def nodes(s,r):
        for e in r:
            t=tag(e)
            if t=="PropertyGroup":
                if s.cond(e.get("Condition")):
                    for q in e:
                        n=tag(q)
                        if n=="#" or n.lower() in s.G: continue
                        if s.cond(q.get("Condition")):
                            v=q.text or "" if not len(q) else (q.text or "")+"".join(ET.tostring(z,encoding="unicode") for z in q)
                            s.set(n,s.x(v))
            elif t=="Import":
                if not s.cond(e.get("Condition")): continue
                f=s.x(e.get("Project")); 
                if e.get("Sdk"): s.imp(s.sdkpath(e.get("Sdk"),norm(f)),None); continue
                for g in f.split(";"):
                    g=norm(unesc(g.strip()))
                    if not g: continue
                    q=os.path.normpath(os.path.join(os.path.dirname(s.stack[-1]),g))
                    if "*" in q:
                        import glob; s.imp(sorted(glob.glob(q)),None)
                    elif os.path.exists(q): s.imp([q],None)
                    else: raise Unsupported("missing import "+q)
            elif t=="ImportGroup":
                if s.cond(e.get("Condition")): s.nodes(e)
            elif t in("ItemGroup","ItemDefinitionGroup"): s.groups.append((t,e,s.stack[-1]))
            elif t=="Choose":
                for w in e:
                    if tag(w)=="Otherwise" or tag(w)=="When" and s.cond(w.get("Condition")): s.nodes(w); break
            elif t=="Sdk": raise Unsupported("<Sdk>")
    # ---- items
    BUILTIN={"identity","filename","extension","fullpath","relativedir","directory","rootdir","recursivedir","modifiedtime"}
    def meta(s,it,n):
        l=n.lower(); i=it[0]
        if l in s.BUILTIN:
            p=norm(unesc(i)); b=os.path.basename(p)
            return {"identity":lambda:i,"filename":lambda:os.path.splitext(b)[0],"extension":lambda:os.path.splitext(b)[1],"fullpath":lambda:full(p,s.dir),"relativedir":lambda:(os.path.dirname(p)+"/") if "/" in p else "","directory":lambda:os.path.dirname(full(p,s.dir)).lstrip("/")+"/","rootdir":lambda:"/","recursivedir":lambda:it[2],"modifiedtime":lambda:""}[l]()
        m=it[1].get(l); return m[1] if m else ""
    def items_in(s,t,item=None,sep=";"):
        """@() and %() in a string."""
        if "@(" in t:
            o="";i=0
            while True:
                j=t.find("@(",i)
                if j<0: o+=t[i:]; break
                e=s.close(t,j+2); l,sp=s.ref(t[j+2:e]); o+=t[i:j]+(sp or sep).join(q[0] for q in l); i=e+1
            t=o
        if item is not None and "%(" in t: t=re.sub(r"%\((?:[\w-]+\.)?([\w-]+)\)",lambda m:s.meta(item,m[1]),t)
        return t
    def ref(s,b):
        """What is inside @( ): items, separator."""
        m=re.match(r"\s*([\w.]+(?:-[\w.]+)*)\s*",b); l=list(s.I[m[1].lower()]); i=m.end(); sep=None
        while i<len(b):
            r=b[i:].lstrip(); i=len(b)-len(r)
            if not r: break
            if r[0]==",": q=r[1:].strip(); sep=q[1:-1]; break
            if not r.startswith("->"): raise Unsupported("@("+b)
            r=r[2:].lstrip(); i=len(b)-len(r)
            if r[0]=="'":
                j=1
                while r[j]!="'": j=s.close(r,j+2)+1 if r[j:j+2]=="%(" else j+1
                f=r[1:j]; l=[(s.items_in(f,q),q[1],"") for q in l]; i+=j+1; continue
            m=re.match(r"(\w+)\(",r)
            if not m: raise Unsupported("@("+b)
            e=s.close(r,m.end()); a=[tostr(z) for z in s.args(r[m.end():e])]; n=m[1].lower(); i+=e+1
            if n=="withmetadatavalue": l=[q for q in l if s.meta(q,a[0]).lower()==a[1].lower()]
            elif n=="withoutmetadatavalue": l=[q for q in l if s.meta(q,a[0]).lower()!=a[1].lower()]
            elif n=="anyhavemetadatavalue": l=[(str(any(s.meta(q,a[0]).lower()==a[1].lower() for q in l)).lower(),{},"")]
            elif n=="hasmetadata": l=[q for q in l if s.meta(q,a[0])]
            elif n=="count": l=[(str(len(l)),{},"")]
            elif n=="metadata": l=[(s.meta(q,a[0]),q[1],"") for q in l if s.meta(q,a[0])]
            elif n in("distinct","distinctwithcase"): z={}; [z.setdefault(q[0].lower(),q) for q in l]; l=[(q[0],{},"") for q in z.values()]
            elif n=="reverse": l=l[::-1]
            elif n=="clearmetadata": l=[(q[0],{},q[2]) for q in l]
            elif n in("filename","extension","fullpath","directory","identity","relativedir"): l=[(s.meta(q,n),q[1],"") for q in l]
            elif n=="combine": l=[(os.path.join(q[0],norm(a[0])),q[1],"") for q in l]
            elif n=="getpathsofalldirectoriesabove":
                z=set()
                for q in l:
                    d=os.path.dirname(full(unesc(q[0]),s.dir))
                    while d not in z:
                        z.add(d); d=os.path.dirname(d)
                l=[(d,{},"") for d in sorted(z)]
            elif n=="exists": l=[q for q in l if os.path.exists(full(q[0],s.dir))]
            else:
                l=[(tostr(s.member(q[0],n,a)),q[1],"") for q in l]
        return l,sep
    TREE={}
    def rx(s,p):
        p=norm(unesc(p)) if "%" in p else norm(p); p=full(p,s.dir) if "*" not in p.split("/")[0] or not p.startswith("*") else s.dir+"/"+p
        o="";i=0
        while i<len(p):
            if p[i:i+3]=="**/": o+="(?:.*/)?"; i+=3
            elif p[i:i+2]=="**": o+=".*"; i+=2
            elif p[i]=="*": o+="[^/]*"; i+=1
            elif p[i]=="?": o+="[^/]"; i+=1
            else: o+=re.escape(p[i]); i+=1
        return o
    def matcher(s,pats):
        w=[];x=set()
        for p in pats:
            if not p: continue
            if "*" in p or "?" in p: w.append(s.rx(p))
            else: x.add(full(unesc(p),s.dir).lower())
        r=re.compile("|".join(f"(?:{q})" for q in w)+r"\Z" if len(w)==1 else "(?:"+"|".join(f"(?:{q})" for q in w)+r")\Z",re.I) if w else None
        return lambda i:(f:=full(unesc(i),s.dir)).lower() in x or bool(r and r.match(f))
    def glob(s,p,ex):
        p=norm(p); fix=p[:min(p.find(c) for c in"*?" if c in p)]; base=fix[:fix.rfind("/")+1]; d=full(base,s.dir).rstrip("/") or "/"
        if d not in s.TREE:
            l=[]
            for q,ds,fs in os.walk(d): l+=[q+"/"+f for f in fs]
            s.TREE[d]=l
        r=re.compile(s.rx(p)+r"\Z",re.I); o=[]
        for f in s.TREE[d]:
            if r.match(f):
                rel=base+f[len(d)+1:]
                if not ex(f): 
                    k=p.find("**"); rd=""
                    if k>=0: rd=os.path.dirname(f[len(d)+1:]); rd=rd+"/" if rd else ""
                    o.append((esc(rel),rd))
        return o
    def spec(s,t,ex=lambda i:False):
        """An Include: items with what they carry over."""
        o=[]; t=s.x(t); 
        for p in s.semis(t):
            m=re.fullmatch(r"@\((.*)\)",p,re.S)
            if m and s.close(p,2)==len(p)-1:
                l,sep=s.ref(m[1])
                for q in l:
                    for z in (q[0].split(";") if sep is None else [sep.join(w[0] for w in l)]):
                        if z.strip() and not ex(z): o.append([z.strip(),dict(q[1]),""])
                    if sep is not None: break
                continue
            p=s.items_in(p)
            for z in p.split(";"):
                z=z.strip()
                if not z: continue
                if "*" in z or "?" in z: o+=[[a,{},b] for a,b in s.glob(z,ex)]
                elif not ex(z): o.append([norm(z) if "/" in z or "\\" in z else z,{},""])
        return o
    def semis(s,t):
        o=[];d=0;w=""
        for i,c in enumerate(t):
            if t[i:i+2]=="@(" : d+=1
            elif c=="(" and d and t[i-1]!="@": d+=1
            elif c==")" and d: d-=1
            if c==";" and not d: o.append(w); w=""
            else: w+=c
        o.append(w); return [q.strip() for q in o if q.strip()]
    def itempass(s):
        for want in("ItemDefinitionGroup","ItemGroup"):
            for t,e,f in s.groups:
                if t!=want: continue
                s.stack=[f]
                if not s.cond(e.get("Condition")): continue
                for q in e:
                    n=tag(q)
                    if n=="#": continue
                    try: s.item(q,n,t)
                    except Unsupported as x: s.bad[str(x)[:120]]+=1
    def metas(s,q):
        r=[(k,None,v) for k,v in q.attrib.items() if k not in("Include","Exclude","Remove","Update","Condition","KeepMetadata","RemoveMetadata","KeepDuplicates","MatchOnMetadata","MatchOnMetadataOptions")]
        return r+[(tag(m),m.get("Condition"),m.text or "") for m in q if tag(m)!="#"]
    def apply(s,it,ms):
        for k,c,v in ms:
            if s.cond(c,it): it[1][k.lower()]=(k,s.items_in(s.x(v),it))
    def item(s,q,n,t):
        l=n.lower()
        if t=="ItemDefinitionGroup":
            if s.cond(q.get("Condition")):
                it=("",s.defs[l],""); s.apply(it,s.metas(q))
            return
        if not s.cond(q.get("Condition")): return
        ms=s.metas(q); s.names.setdefault("@"+l,n)
        if q.get("Include") is not None:
            ex=s.matcher([z[0] if not isinstance(z,str) else z for z in s.items_in(s.x(q.get("Exclude"))).split(";")] if 0 else [z.strip() for z in s.items_in(s.x(q.get("Exclude"))).split(";")]) if q.get("Exclude") else (lambda i:False)
            new=s.spec(q.get("Include"),ex)
            for it in new:
                it[1]={**s.defs[l],**it[1]}; s.apply(it,ms)
            s.I[l]+= [tuple(i) for i in new]
        elif q.get("Remove") is not None:
            m=s.matcher([z.strip() for z in s.items_in(s.x(q.get("Remove"))).split(";")]); s.I[l]=[i for i in s.I[l] if not m(i[0])]
        elif q.get("Update") is not None:
            m=s.matcher([z.strip() for z in s.items_in(s.x(q.get("Update"))).split(";")])
            out=[]
            for i in s.I[l]:
                if m(i[0]): i=(i[0],dict(i[1]),i[2]); s.apply(i,ms)
                out.append(i)
            s.I[l]=out
    def run(s):
        s.file(s.proj); s.itempass(); return s
if __name__=="__main__":
    f=sys.argv[1]; evs=json.load(open(f)); show="-v" in sys.argv; T=collections.Counter(); bp=collections.Counter(); bi=collections.Counter(); ex={}; gu=collections.Counter(); perfect=0; tm=[]
    SEED="MSBuildVersion MSBuildAssemblyVersion MSBuildFileVersion MSBuildSemanticVersion MSBuildRuntimeType MSBuildToolsPath MSBuildToolsPath32 MSBuildToolsPath64 MSBuildToolsRoot MSBuildBinPath MSBuildToolsVersion MSBuildExtensionsPath MSBuildExtensionsPath32 MSBuildExtensionsPath64 MSBuildUserExtensionsPath MSBuildSDKsPath MSBuildNodeCount MSBuildInteractive MSBuildFrameworkToolsPath MSBuildFrameworkToolsPath32 MSBuildFrameworkToolsRoot MSBuildOverrideTasksPath DefaultOverrideToolsVersion RoslynTargetsPath OS LocalAppData DOTNET_HOST_PATH MSBuildLastTaskResult MSBuildProgramFiles32 MSBuildStartupDirectory SDK40ToolsPath SDK35ToolsPath WindowsSDK80Path FrameworkSDKRoot VSToolsPath VisualStudioVersion MSBuildDisableFeaturesFromVersion NuGetRestoreTargets".split()
    evs=[e for e in evs if e["project"].endswith(".csproj") and e["imports"] and any("/Sdks/" in i for i in e["imports"])]
    for e in evs:
        sdk=next(i.split("|")[1] for i in e["imports"] if "/Sdks/" in i.split("|")[1]).split("/Sdks/")[0]
        wl=[i.split("|")[1] for i in e["imports"] if i.endswith("WorkloadManifest.targets") and "ImportWorkloads.targets" in i.split("|")[0]] or [i.split("|")[1] for i in e["imports"] if i.endswith("WorkloadManifest.targets")]
        env={k:v for k,v in os.environ.items()}; seed={k:(v.rstrip("/") if k.startswith("MSBuildExt") else v) for k,v in e["props"].items() if k in SEED or k in("MSBuildAllProjects","MSBuildProjectDefaultTargets") or re.match(r"DOTNET_|MSBUILD[A-Z]{3}|MSBuildLoadM",k)}
        t=time.time()
        try: r=Eval(e["project"],e["globals"],env,seed,sdk,wl).run()
        except (Unsupported,AssertionError,KeyError,ValueError,IndexError,TypeError) as x: T["gave up"]+=1; gu[f"{type(x).__name__}: {str(x)[:200]}"]+=1; continue
        tm.append(time.time()-t); ok=True
        oi=[i.split("|")[1] for i in e["imports"]]; T["imports"]+=len(oi); T["imports ok"]+=len(set(oi)&set(r.imports)); T["imports extra"]+=len(set(r.imports)-set(oi))
        if set(oi)!=set(r.imports): ok=False; [bi.update(["IMPORT "+os.path.basename(z)]) for z in set(oi)^set(r.imports)]
        for k,v in e["props"].items():
            T["props"]+=1; m=r.P.get(k.lower(),"")
            if unesc(m)==unesc(v): T["props ok"]+=1
            else: bp[k]+=1; ok=False; ex.setdefault(k,(v[:90],m[:90]))
        o=collections.Counter(); w=collections.Counter()
        for i in e["items"]: o[(i["type"].lower(),unesc(i["id"]),json.dumps({k.lower():unesc(v) for k,v in i["m"].items() if v},sort_keys=True))]+=1
        for k,l in r.I.items():
            for i in l: w[(k,unesc(i[0]),json.dumps({a:unesc(b[1]) for a,b in i[1].items() if b[1]},sort_keys=True))]+=1
        T["items"]+=sum(o.values()); T["items ok"]+=sum((o&w).values()); T["items extra"]+=sum((w-o).values())
        if o!=w:
            ok=False
            for z in list((o-w))[:200]: bi[z[0]]+=1; ex.setdefault("@"+z[0],("MSBUILD",z[1:],"OURS",next((q[1:] for q in w-o if q[0]==z[0] and q[1]==z[1]),None)))
            for z in list((w-o))[:200]: bi["+"+z[0]]+=1; ex.setdefault("@+"+z[0],z[1:])
        for k,v in r.bad.items(): T["bad item"]+=v; ex.setdefault("BAD "+k,"")
        perfect+=ok
    print(os.path.basename(f),f"{len(evs)} evaluations, {perfect} identical;",dict(T),f"median {sorted(tm)[len(tm)//2]*1000:.0f} ms" if tm else "")
    ex={k:v for k,v in ex.items() if k[0]=="@" or k.startswith("BAD")} if "-i" in sys.argv else ex
    print("  props:",bp.most_common(14)); print("  items:",bi.most_common(14))
    for k,v in gu.most_common(6): print("  GAVE UP",v,k)
    if show:
        for k,v in list(ex.items())[:int(sys.argv[-1])]: print("   ",k,str(v)[:330])
