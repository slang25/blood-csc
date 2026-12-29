#!/bin/bash
# said.sh: warnings and errors of ours for each probe against those of Roslyn (kept in probe/NAME/roslyn.out)
cd ~/.cache/blood-csc/probe; R=~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore/csc.dll
one() { p=$1
  [ -f $p/roslyn.out ] || DOTNET_ROLL_FORWARD=LatestMajor timeout 100 dotnet $R -noconfig @$p/$p.rsp /out:/tmp/claude-1000/said-$p.dll > $p/roslyn.out 2>&1
  python3 - $p <<'P'
import sys,re,collections
p=sys.argv[1]
def read(f):
    r=collections.Counter()
    for l in open(f,encoding='utf-8',errors='replace'):
        m=re.match(r'(.*?)\((\d+),(\d+)(?:,\d+,\d+)?\): (error|warning) ?(\w*):? (.*)',l)
        if m: r[(m[1].split('/')[-1],int(m[2]),int(m[3]),m[4],m[5])]+=1
        elif l.startswith(('error','warning')): r[(l[:100],0,0,'','')]+=1
    return r
a,b=read(p+'/roslyn.out'),read(p+'/out.txt')
fa=b-a; mi=a-b
print(p,'same',sum((a&b).values()),'false',dict(collections.Counter(k[4] for k in fa.elements())),'missed',dict(collections.Counter(k[4] for k in mi.elements())))
for k in list(fa)[:4]: print('   false',k)
P
}; export -f one; export R
printf '%s\n' polly money fusion saying brighter human serilog lite mediatr csv npgsql json fluent automap | xargs -P 4 -I{} bash -c 'one {}'
