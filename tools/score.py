#!/usr/bin/env python3
"""Compares what `csc diagnose` says about snippets with Roslyn (tools/oracle/Diagnostics).
Usage: score.py DIR CSC PACK [-n COUNT] [-s STAGES] [-c CODE,..] [-i INDEX,..] [--nullable] [-v KIND [-k N]]
DIR has refs.txt and roslyn.txt. -n: an even sample of that many (default 6000; 0 all). -c: only snippets where Roslyn says one of these.
-v: show examples of these kinds, with -w only those for these codes: crash, false (we say what Roslyn does not), missed, moved, text, accepted, refused."""
import sys,argparse,collections,subprocess,concurrent.futures,os,re,tempfile
a=argparse.ArgumentParser();a.add_argument('dir');a.add_argument('csc');a.add_argument('pack');a.add_argument('-n',type=int,default=6000);a.add_argument('-s',default='BD');a.add_argument('-c');a.add_argument('-i');a.add_argument('--nullable',action='store_true');a.add_argument('-v');a.add_argument('-k',type=int,default=5);a.add_argument('-j',type=int,default=12);a.add_argument('-w',help='code to look at');a.add_argument('--codes',type=int,default=25);a=a.parse_args()
def read(lines):
    r={};cur=None
    for l in lines:
        if re.match(r'#\d',l): p=l.split();cur=(p[1],[]);r[int(p[0][1:])]=cur
        elif l[:1]=='@' or not l.strip(): cur=None
        elif cur is not None and re.match(r'(CS|SYSLIB|[A-Z]+)\d+ [EWIH] ',l): p=l.rstrip('\n').split(' ',5);cur[1].append((p[0],p[1],int(p[2]),int(p[3]),int(p[4]),p[5] if len(p)>5 else ''))
    return r
gold=read(open(a.dir+('/roslyn-nullable.txt' if a.nullable else '/roslyn.txt'),encoding='utf-8',newline='\n'))
pick=[i for i in sorted(gold) if gold[i][0] in a.s]
if a.c: want=set(a.c.split(','));pick=[i for i in pick if any(x[0] in want for x in gold[i][1])]
if a.i: pick=[int(x) for x in a.i.split(',')]
elif a.n and len(pick)>a.n: k=len(pick)/a.n;pick=[pick[int(j*k)] for j in range(a.n)]
out={};crash={}
def run(part):
    text=[];bad={}
    while part:
        with tempfile.NamedTemporaryFile('w',suffix='.lst') as f:
            f.write('\n'.join(map(str,part))+'\n');f.flush()
            try: p=subprocess.run([a.csc,'diagnose',a.pack,a.dir+'/refs.txt',f.name,'nullable' if a.nullable else '-'],capture_output=True,timeout=6+len(part)/20);o,e=p.stdout,p.stderr
            except subprocess.TimeoutExpired as x: o,e=x.stdout or b'',b'timeout'
        o=o.decode(errors='replace').split('\n');text+=o
        begun=[int(l[1:]) for l in o if l[:1]=='@'];done={int(l[1:].split()[0]) for l in o if re.match(r'#\d',l)}
        if not begun: bad[part[0]]='nothing: '+e.decode(errors='replace')[:200];part=part[1:];continue
        last=begun[-1]
        if last not in done: bad[last]=e.decode(errors='replace')
        part=part[part.index(last)+1:]
    return text,bad
size=max(1,min(150,len(pick)//a.j+1))
with concurrent.futures.ThreadPoolExecutor(a.j) as ex:
    for t,b in ex.map(run,[pick[i:i+size] for i in range(0,len(pick),size)]): out.update(read(t));crash.update(b)
src=open(a.pack,'rb').read();at=[];p=0
while p<len(src): n=int.from_bytes(src[p:p+4],'little');at.append((p+4,n));p+=4+n
text=lambda i:src[at[i][0]:at[i][0]+at[i][1]]
kinds=collections.defaultdict(list);same=collections.Counter();codes=collections.defaultdict(collections.Counter);tot=collections.Counter()
for i in pick:
    st,g=gold[i];tot[st]+=1
    if i in crash: kinds['crash'].append((i,crash[i]));continue
    ms,m=out.get(i,('?',[]))
    # We stop at the first thing that cannot be read.
    if st=='P':
        m=[x for x in m if x[1]=='E'][:1];g=sorted((x for x in g if x[1]=='E'),key=lambda x:(x[3],x[4]))
        g=[x for x in g if x[3:5]==g[0][3:5]];g=[x for x in g if m and x[0]==m[0][0] and x[5]==m[0][5]][:1] or g[:1]
    gk=collections.Counter(x[:5] for x in g);mk=collections.Counter(x[:5] for x in m)
    ge=any(x[1]=='E' for x in g);me=any(x[1]=='E' for x in m)
    if gk==mk:
        same[st]+=1
        if sorted(g)==sorted(m): same[st+'text']+=1
        else: kinds['text'].append((i,'\n'.join('  roslyn %s\n  ours   %s'%(x[5],y[5]) for x,y in zip(sorted(g),sorted(m)) if x!=y)))
    if ge and not me: kinds['accepted'].append((i,''))
    if me and not ge: kinds['refused'].append((i,'; '.join(x[0]+' '+x[5] for x in m if x[1]=='E')))
    if not ge and not me: same[st+'fine']+=1
    if ge and me: same[st+'fine']+=1
    for x in (gk&mk).elements(): codes[x[0]]['same']+=1
    gl=list((gk-mk).elements());ml=list((mk-gk).elements())
    for x in list(gl):
        y=next((y for y in ml if y[0]==x[0]),None)
        if y: gl.remove(x);ml.remove(y);codes[x[0]]['moved']+=1;kinds['moved'].append((i,'%s roslyn %d..%d ours %d..%d'%(x[0],x[3],x[4],y[3],y[4]),x[0]))
    for x in gl: codes[x[0]]['missed']+=1;kinds['missed'].append((i,'%s at %d..%d: %s'%(x[0],x[3],x[4],next(z[5] for z in g if z[:5]==x)),x[0]))
    for x in ml: codes[x[0]]['false']+=1;kinds['false'].append((i,'%s at %d..%d: %s'%(x[0],x[3],x[4],next(z[5] for z in m if z[:5]==x)),x[0]))
for st in 'DBP':
    if tot[st]: print(f"stage {st}: {tot[st]} snippets; all diagnostics the same {same[st]} ({100*same[st]/tot[st]:.1f}%), with the same text {same[st+'text']}; accepted or rejected as Roslyn does {same[st+'fine']} ({100*same[st+'fine']/tot[st]:.1f}%)")
print('crashed',len(kinds['crash']),' accepted what Roslyn rejects',len(kinds['accepted']),' refused what it accepts',len(kinds['refused']))
if not a.v:
    print('code      same  moved missed false')
    for c,v in sorted(codes.items(),key=lambda x:-(x[1]['missed']+x[1]['false']+x[1]['moved']))[:a.codes]: print(f"{c:8} {v['same']:5} {v['moved']:6} {v['missed']:6} {v['false']:5}")
else:
    for v in a.v.split(','):
      for w in (a.w or '').split(','):
        if a.w or ',' in a.v: print('=====',v,w)
        l=[x for x in kinds[v] if not w or w in (x[2] if len(x)>2 else x[1])];l.sort(key=lambda x:at[x[0]][1])
        if v in('refused','crash'):
            short=lambda t:re.sub(r"\d+","N",t)[:110]
            def frames(t):
                m=re.search(r'trap: [^\n]*',t);return short((m.group(0)[6:] if m else 'no trap')[:75])+' | '+' < '.join([re.sub(r'^csc_','',n) for n in re.findall(r'([\w.]+) \(0x',t) if not n.startswith('std')][:3])
            c=collections.Counter(frames(x[1]) if v=='crash' else short(x[1]) for x in l)
            for k,n in c.most_common(30): print(n,k)
        for x in l[:a.k]: print('-----',x[0],frames(x[1]) if v=='crash' else x[1]);print(text(x[0])[:700].decode(errors='replace'))
