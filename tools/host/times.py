#!/usr/bin/env python3
"""times.py FOLDER ROUNDS NAME...: how long `csc` takes for probe projects with their analyzers and generators, in ms, by what
runs them: .NET in this process, a library made ahead of time (`/aot+`), and a server of either. Medians, by turns, as the
machine is seldom idle. `one.sh NAME FOLDER` has to have been run before."""
import os, statistics, subprocess, sys, time
W, rounds, names = os.path.abspath(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
R = os.path.expanduser('~/.nuget/packages/microsoft.net.compilers.toolset/5.16.0-1.26618.5/tasks/netcore/bincore')
HOW = {'.NET': ['/aot-'], 'native': ['/aot+'], '.NET, server': ['/aot-', '/shared'], 'native, server': ['/aot+', '/shared']}
here = os.path.dirname(os.path.realpath(__file__))
print('| | ' + ' | '.join(list(HOW) + [h + ', no analyzers' for h in HOW]) + ' |')
for n in names:
    base = subprocess.run([sys.executable, f'{here}/args.py', n, f'{W}/{n}/times.rsp', '/fullpaths', '/debug:portable'], capture_output=True, text=True, check=True).stdout.strip()
    ways = [(h, s) for s in ([], ['/skipanalyzers+']) for h in HOW]
    took = {(h, bool(s)): [] for h, s in ways}
    for i in range(rounds + 1):
        for h, s in ways:
            t = time.perf_counter()
            p = subprocess.run([f'{W}/csc', f'@{W}/{n}/times.rsp', f'/roslyn:{R}', f'/out:{W}/{n}/times.dll', *HOW[h], *s], cwd=base, capture_output=True, text=True)
            if p.returncode: sys.exit(f'{n}, {h}: {p.stdout[-500:]}{p.stderr[-500:]}')
            # the first round is for the servers to start
            if i: took[h, bool(s)].append((time.perf_counter() - t) * 1000)
    print(f'| {n} | ' + ' | '.join(f'{statistics.median(took[h, bool(s)]):.0f}' for h, s in ways) + ' |', flush=True)
print('load', *os.getloadavg())
