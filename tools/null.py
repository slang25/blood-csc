# null.py run | null.py [sum] | null.py CODE[,CODE] missed|false|text [K] [SKIP] [LEN]: nullable warnings in snippets that we take
import sys,subprocess,collections,concurrent.futures,tempfile,pickle
def read(lines):
    r={};cur=None
    for l in lines:
        if l[:1]=='#': p=l.split();cur=(p[1],[]);r[int(p[0][1:])]=cur
        elif l[:1]=='@' or not l.strip(): cur=None
        elif cur is not None: p=l.rstrip('\n').split(' ',5);cur[1].append((p[0],p[1],int(p[2]),int(p[3]),int(p[4]),p[5] if len(p)>5 else ''))
    return r
A=sys.argv[1:] or ['sum']
if A[0]=='run':
    try: gold=pickle.load(open('null.gold','rb'))
    except Exception: gold=read(open('diag/roslyn-nullable.txt',encoding='utf-8',newline='\n'));pickle.dump(gold,open('null.gold','wb'))
    pick=[i for i in sorted(gold) if gold[i][0]=='B'];out={}
    def run(part):
        text=[]
        while part:
            with tempfile.NamedTemporaryFile('w',suffix='.lst') as f:
                f.write('\n'.join(map(str,part))+'\n');f.flush()
                try: o=subprocess.run(['bin/csc','diagnose','snip/src.pack','diag/refs.txt',f.name,'nullable'],capture_output=True,timeout=30).stdout
                except subprocess.TimeoutExpired as x: o=x.stdout or b''
            o=o.decode(errors='replace').split('\n');text+=o
            begun=[int(l[1:]) for l in o if l[:1]=='@'];done={int(l[1:].split()[0]) for l in o if l[:1]=='#'}
            if not begun: part=part[1:];continue
            if begun[-1] not in done: print('crash',begun[-1])
            part=part[part.index(begun[-1])+1:]
        return text
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        for t in ex.map(run,[pick[i:i+150] for i in range(0,len(pick),150)]): out.update(read(t))
    pickle.dump(out,open('null.ours','wb'));A=['sum']
gold=pickle.load(open('null.gold','rb'));ours=pickle.load(open('null.ours','rb'))
def isn(c):
    n=int(c[2:]) if c[2:].isdigit() else 0
    return 8597<=n<=8670 or n in(8714,8762,8763,8764,8765,8766,8767,8768,8769,8770,8774,8775,8776,8777,8819,8824,8825,9404,9264) or 8500<=n<=0
src=None
def text(i):
    global src,at
    if src is None:
        src=open('snip/src.pack','rb').read();at=[];p=0
        while p<len(src): n=int.from_bytes(src[p:p+4],'little');at.append((p+4,n));p+=4+n
    return src[at[i][0]:at[i][0]+at[i][1]]
c=collections.defaultdict(collections.Counter);L=collections.defaultdict(list);whole=[0,0,0,0]
for i,(st,m) in ours.items():
    g=gold[i][1]
    ge={x[0] for x in g if x[1]=='E'};me={x[0] for x in m if x[1]=='E'}
    if me or ge: continue
    a=collections.Counter((x[0],x[3],x[4]) for x in g if isn(x[0]));b=collections.Counter((x[0],x[3],x[4]) for x in m if isn(x[0]))
    whole[0]+=a==b;whole[1]+=1;whole[2]+=bool(a) and a==b;whole[3]+=bool(a)
    T={(x[0],x[3],x[4]):x[5] for x in g};U={(x[0],x[3],x[4]):x[5] for x in m}
    for x in (a&b).elements():
        c[x[0]]['same']+=1
        if T[x]!=U[x]: c[x[0]]['text']+=1;L[x[0],'text'].append((i,x,T[x]+'\n   ours: '+U[x]))
    for x in (a-b).elements(): c[x[0]]['missed']+=1;L[x[0],'missed'].append((i,x,T[x]))
    for x in (b-a).elements(): c[x[0]]['false']+=1;L[x[0],'false'].append((i,x,U[x]))
if A[0]=='sum':
    print('snippets with all the same: %d of %d; of those where Roslyn warns: %d of %d'%tuple(whole))
    t=collections.Counter()
    for k,v in sorted(c.items(),key=lambda x:-(x[1]['missed']+x[1]['false'])): 
        t.update(v)
        if v['missed']+v['false']+v['text']>2: print(k,v['same'],'missed',v['missed'],'false',v['false'],'text',v['text'])
    print(dict(t))
else:
    K=int(A[2]) if len(A)>2 else 8;S=int(A[3]) if len(A)>3 else 0;N=int(A[4]) if len(A)>4 else 700
    for code in A[0].split(','):
        l=sorted(L[code,A[1]],key=lambda x:(len(text(x[0])),x[0],x[1]));print('=====',code,A[1],len(l));last=None;n=0
        seen=set()
        for i,x,t in l:
            if i in seen: continue
            seen.add(i);n+=1
            if n<=S: continue
            if n>S+K: break
            s=text(i).decode(errors='replace')
            ps=sorted((y[1],y[2]) for j,y,_ in l if j==i)
            r='';p=0
            for q,e in ps:
                if q<p: continue
                r+=s[p:q]+'«'+s[q:e]+'»';p=e
            r+=s[p:]
            f=max(0,ps[0][0]-N//2)
            import re
            print('--',i,t);print(re.sub(r'\n\s*\n','\n',r[f:f+N]))
