import sys,difflib
# one.py NAME TEXT: full difference of the methods whose header contains TEXT
n,t=sys.argv[1:3]
def get(f):
    out=[];on=False
    for l in open(f,errors='replace'):
        if l.startswith('M '): on=t in l
        if on: out.append(l.rstrip())
    return out
a,b=get(n+'/gold.il'),get(n+'/o.il')
import re
f=lambda x:[re.sub(r'^\s+[0-9A-F]{4} ','    ',l) for l in x]
for l in difflib.unified_diff(f(a),f(b),'gold','ours',n=int(sys.argv[3]) if len(sys.argv)>3 else 2,lineterm=''): print(l[:int(sys.argv[4]) if len(sys.argv)>4 else 230])
