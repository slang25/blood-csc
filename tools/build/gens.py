import sys,os,re,json,collections,shutil
S=sys.argv[1]
for x in ("sln","fc","js"):
    sys.argv=["r",f"{S}/logs/{x}.json",f"{S}/logs/{x}.json.state","--record"]
    src=open(S+"/scripts/replay.py").read().split("T1=time.time()")[0]
    ns={}; exec(src,ns)
    from concurrent.futures import ThreadPoolExecutor
    def one(i_n):
        i,n=i_n; o=f"{S}/gen/{x}/{i}"; shutil.rmtree(o,ignore_errors=True); os.makedirs(o+"/g")
        a=[]
        for q in n["args"]:
            if q.startswith("/out:"): q=f"/out:{o}/{os.path.basename(q)}"
            if q.startswith(("/refout:","/pdb:","/doc:","/generatedfilesout","/errorlog")): continue
            a.append(q)
        m=dict(n); m["args"]=a+[f"/generatedfilesout:{o}/g"]
        rc,out=ns["compile_"](m)
        g=collections.Counter()
        for d,_,fs in os.walk(o+"/g"):
            for f in fs: g[os.path.relpath(d,o+"/g").split("/")[0]]+=1
        return n,rc,g
    with ThreadPoolExecutor(4) as ex: res=list(ex.map(one,enumerate(ns["nodes"])))
    c=collections.Counter(); g=collections.Counter()
    for n,rc,gg in res:
        A=n["args"]; f=lambda p:any(q.startswith(p) for q in A)
        c["total"]+=1; c["fail"]+=rc!=0; c["generators produced source"]+=bool(gg)
        for k in gg: g[k]+=1
        c["/target:exe"]+=f("/target:exe"); c["debug (unoptimised)"]+=f("/optimize-"); c["pdb"]+=f("/debug"); c["refout"]+=f("/refout"); c["keyfile, not publicsign"]+=f("/keyfile") and f("/publicsign-"); c["resources"]+=f("/resource"); c["embed"]+=f("/embed"); c["sourcelink"]+=f("/sourcelink"); c["warnaserror"]+=f("/warnaserror+"); c["analyzers passed"]+=f("/analyzer"); c["doc"]+=f("/doc")
    print(x,dict(c)); print("   by generator:",dict(g),flush=True)
