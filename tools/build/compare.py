"""compare.py A B : which files of the tree A are missing or different in B, by kind."""
import os,sys,collections
a,b=sys.argv[1:]; c=collections.Counter(); ex={}; n=0
for d,ds,fs in os.walk(a):
    if d==a and ".git" in ds: ds.remove(".git")
    for f in fs:
        if f==".git": continue
        p=os.path.join(d,f); q=b+p[len(a):]; n+=1
        s="missing" if not os.path.exists(q) else "" if open(p,"rb").read()==open(q,"rb").read() else "differs"
        if s: k=(s,".".join(f.split(".")[-2:]) if f.endswith("cache") else f.split(".")[-1]); c[k]+=1; ex[k]=p[len(a):]
print("compared with truth:",n,"files,",n-sum(c.values()),"identical"); [print("  ",v,k,ex[k]) for k,v in c.most_common(12)]
