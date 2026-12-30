#!/usr/bin/env python3
"""args.py NAME OUT [OPTION...]: the response file of a probe project as its own build has it, with its analyzers and
generators, but only with options that `csc` here knows. The generated files are left out: generators have to write them."""
import os, sys
name, to, more = sys.argv[1], sys.argv[2], sys.argv[3:]
P = os.path.expanduser('~/.cache/blood-csc/probe')
KEEP = 'reference r define d nullable unsafe unsafe+ unsafe- nowarn warn w warnaserror warnaserror+ warnaserror- nostdlib nostdlib+ analyzer a additionalfile analyzerconfig features checked- deterministic deterministic+'.split()
PATHS = 'reference r analyzer a additionalfile analyzerconfig'.split()
base = None
for d, _, files in os.walk(f'{P}/{name}/src'):
    if any(f.endswith('.csproj') for f in files):
        dll = open(f'{P}/{name}/dll').read().strip()
        args = [l.strip() for l in open(f'{P}/{name}/args.txt') if l.strip()]
        own = [a.strip('"') for a in args if a[0] != '/' and not os.path.isabs(a.strip('"'))]
        if all(os.path.exists(os.path.join(d, f)) for f in own): base = d; break
if not base: sys.exit(f'{name}: no folder')
full = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
out = ['/optimize+', '/debug-', '/highentropyva+', '/langversion:preview', '/target:library']
for a in args:
    if a[0] == '/' and (':' in a[:20] or not a.strip('"').endswith('.cs')):
        k, _, v = a[1:].partition(':')
        if k.lower() not in KEEP: continue
        if k.lower() in PATHS: v = '"' + full(v.strip('"')) + '"'
        out.append(f'/{k}' + (f':{v}' if v else ''))
    else: out.append('"' + full(a.strip('"')) + '"')
open(to, 'w').write('\n'.join(out + more) + '\n')
print(base)
