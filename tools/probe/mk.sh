#!/bin/bash
# mk.sh NAME REPO PROJECT [TFM]: clone a repo, build one project for its compiler arguments, write NAME/NAME.rsp
P=~/.cache/blood-csc/probe; cd $P; n=$1; mkdir -p $n
[ -d $n/src ] || git clone -q --depth 1 $2 $n/src || exit 1
cd $n/src; rm -f $P/$n/args.txt*
dotnet build $3 -c Release -f ${4:-net10.0} --nologo -p:ProvideCommandLineArgs=true -p:CustomAfterMicrosoftCommonTargets=$P/args.targets -p:ProbeOut=$P/$n/args.txt -p:EmitCompilerGeneratedFiles=true -p:CompilerGeneratedFilesOutputPath=$P/$n/gen -p:UseSharedCompilation=false -p:TreatWarningsAsErrors=false -p:RunAnalyzers=false > $P/$n/build.log 2>&1 || { tail -5 $P/$n/build.log | cut -c1-300; }
b=$(basename $3 .csproj); [ -f "$P/$n/args.txt.$b" ] && cp "$P/$n/args.txt.$b" $P/$n/args.txt
[ -f $P/$n/args.txt ] || { echo "no arguments"; exit 1; }
cd $P; python3 - $n "$(dirname $n/src/$3)" <<'Y'
import sys,os,glob
n,d=sys.argv[1:]; P=os.path.expanduser('~/.cache/blood-csc/probe'); base=os.path.join(P,d)
drop='analyzer a additionalfile analyzerconfig sourcelink embed doc debug debug+ debug- pdb resource res linkresource refout ruleset pathmap errorlog win32res win32icon win32manifest nowin32manifest appconfig generatedfilesout keyfile publicsign publicsign+ publicsign- delaysign delaysign+ delaysign- out warnaserror warnaserror+ optimize optimize+ optimize- langversion moduleassemblyname reportanalyzer skipanalyzers skipanalyzers+ codepage highentropyva highentropyva+ highentropyva- errorendlocation preferreduilang instrument'.split()
o=['/optimize+','/debug-','/highentropyva+','/langversion:preview','/features:strict']; out='x.dll'
for l in open(f'{P}/{n}/args.txt'):
    l=l.strip()
    if not l: continue
    for a in [l]:
        if a[0]=='/' and (':' in a[:20] or not a.endswith('.cs')):
            k,_,v=a[1:].partition(':'); k=k.lower()
            if k=='out': out=os.path.basename(v.strip('"'))
            if k in drop: continue
            if k=='target' and v!='library': a='/target:library'
            if k in('reference','r') and not v.strip('"').startswith('/'): a=f'/reference:"{os.path.join(base,v.strip(chr(34)))}"'
            o.append(a)
        else:
            f=a.strip('"'); o.append('"'+(f if f[0]=='/' else os.path.join(base,f))+'"')
have=set(x.strip('"') for x in o)
for f in sorted(glob.glob(f'{P}/{n}/gen/**/*.cs',recursive=True)):
    if f not in have: o.append('"'+f+'"')
open(f'{P}/{n}/{n}.rsp','w').write('\n'.join(o)+'\n'); open(f'{P}/{n}/dll','w').write(out)
print(n,out,sum(x.endswith('.cs"') for x in o),'files')
Y
