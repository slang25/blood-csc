#!/usr/bin/env python3
"""all.py A B [NAME...]: compiles what record.sh kept with two compilers and says which outputs differ.

A compiler is `ours` (~/.cache/blood-csc-real/csc/csc, or what CSC says), `sdk` (the Roslyn of the SDK that the build used), or
the version of a microsoft.net.compilers.toolset in the NuGet cache. Both write to the same place, one after the other, as paths
of outputs are in them. What Roslyn makes is kept, for the next time.

PLAIN=1: without debug information, whose size and id depend on the version of the compiler. DROP=/doc,/refout: without these
options. Where outputs differ, Roslyn goes again on its own, twice at most: "random" if it differs from itself, as it does with a
source generator that puts its files in the order of a hash. ONLY=text: only outputs with that in their path. JOBS=6 at a time. KEEP=1: keep our files too, in `o/`.
"says": the files are the same, but not the warnings.
"""
import collections, glob, hashlib, json, os, re, shlex, shutil, subprocess, sys
from multiprocessing.pool import ThreadPool

HOME = os.path.expanduser("~")
H = HOME + "/.cache/blood-csc-real"
SDKS = HOME + "/.local/share/dotnetup/dotnet"
OUTPUTS = ("/out", "/refout", "/doc", "/pdb")
plain, drop = os.environ.get("PLAIN"), [x for x in os.environ.get("DROP", "").split(",") if x]


def key(a):
    return a.split(":", 1)[0].lower()


def unescaped(s):
    return s.replace("\\t", "\t").replace("\\n", "\n").replace("\\\\", "\\")


def commands(name):
    folder = {}
    for l in open(f"{H}/said/{name}", encoding="utf-8", errors="replace"):
        f = l.rstrip("\n").split("\t")
        if f[0] == "project":
            folder[f[1]] = os.path.dirname(unescaped(f[2]))
        elif f[0] == "command" and f[2] == "Csc":
            words = shlex.split(unescaped(f[3]).replace("\\", "\\\\"))
            i = next(i for i, w in enumerate(words) if w.startswith("/"  ) and not os.path.exists(w))
            yield name, folder[f[1]], words[i - 1], words[i:]


def adjusted(args, to):
    r = []
    for a in args:
        k = key(a)
        if k in drop or k in ("/generatedfilesout",) or plain and k.startswith("/debug") or plain and k in ("/embed", "/sourcelink", "/pdb"):
            continue
        if k in OUTPUTS:
            # a reference assembly and a program may have the same name
            a = f"{k}:{to}/{'ref/' if k == '/refout' else ''}{os.path.basename(a.split(':', 1)[1])}"
        r.append(a)
    return r


def quoted(a):
    """As a response file has it: Roslyn takes the commas in a source's path for the ends of paths unless it is in quotes."""
    if a.startswith("/") and ":" in a and not os.path.exists(a):
        k, v = a.split(":", 1)
        return f'{k}:"{v}"' if " " in v or k.lower() == "/embed" and ";" not in v else a
    return f'"{a}"'


def roslyn(which, csc):
    if which != "sdk":
        return f"{HOME}/.nuget/packages/microsoft.net.compilers.toolset/{which}/tasks/netcore/bincore/csc.dll"
    return os.path.dirname(csc) + "/csc.dll"


def files(to):
    return {os.path.relpath(p, to): open(p, "rb").read() for p in glob.glob(to + "/**/*", recursive=True) if os.path.isfile(p)}


def run(which, like, cwd, csc, args, to, kept, again=False):
    """`ours` has to do what `like` does: it takes that one's version, .NET and manifest. `again`: in a process of its own."""
    env = dict(os.environ, DOTNET_ROLL_FORWARD="LatestMajor", DOTNET_ROOT=SDKS, BLOOD_DOTNET="off")
    if like == "sdk" or which == "sdk":
        del env["DOTNET_ROLL_FORWARD"]
    if which == "ours":
        argv, place = [os.environ.get("CSC", H + "/csc/csc"), "/roslyn:" + os.path.dirname(roslyn(like, csc)), "@" + to + ".rsp", "/skipanalyzers+"], None
    else:
        dll = roslyn(which, csc)
        place = f"{kept}/{hashlib.sha256(json.dumps([dll, cwd, args]).encode()).hexdigest()[:20]}"
        if os.path.exists(place + "/done") and not again:
            return open(place + "/done").read(), files(place + "/f")
        place = None if again else place
        argv = [SDKS + "/dotnet", dll, *([] if again else ["/shared:blood-real-" + hashlib.sha256(dll.encode()).hexdigest()[:8], "/keepalive:60"]), "@" + to + ".rsp", "/skipanalyzers+"]
    shutil.rmtree(to, ignore_errors=True)
    os.makedirs(to + "/ref")
    open(to + ".rsp", "w", encoding="utf-8").write("\n".join(map(quoted, args)))
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
        said = f"exit {p.returncode}\n{p.stdout}{p.stderr}"
    except subprocess.TimeoutExpired:
        said = "exit 99\ntook too long"
    if place:
        shutil.rmtree(place, ignore_errors=True)
        shutil.copytree(to, place + "/f")
        open(place + "/done", "w").write(said)
    return said, files(to)


def told(said):
    # CS2023 is about our own response file
    return sorted(l for l in said.splitlines() if (": warning " in l or l.startswith("warning ")) and "CS2023" not in l)


def one(job):
    a, b, name, cwd, csc, args = job
    out = next(x[5:] for x in args if x.startswith("/out:"))
    label = f"{name} {out.split('/w/' + name + '/')[-1] if out.startswith('/') else os.path.relpath(cwd, f'{H}/w/{name}') + '/' + out}"
    to = f"{H}/x/{hashlib.sha256((cwd + out).encode()).hexdigest()[:16]}"
    args = adjusted(args, to)
    (sa, fa), (sb, fb) = run(a, b, cwd, csc, args, to, H + "/kept"), run(b, a, cwd, csc, args, to, H + "/kept")
    if os.environ.get("KEEP"):
        for w, f in ((a, fa), (b, fb)):
            for n, d in f.items():
                p = f"{H}/o/{w}/{label.replace('/', '_').replace(' ', '/')}/{n}"
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(d)
    wrong = []
    for w, s in ((a, sa), (b, sb)):
        if not s.startswith("exit 0"):
            lines = [l for l in s.splitlines()[1:] if re.search(r"error|not supported|cannot|panic|fault", l)] or s.splitlines()[1:][:1] or [s]
            wrong.append((w, [re.sub(r"^\S*?\): ", "", l)[:220] for l in lines]))
    if wrong:
        return label, "FAILED", wrong
    differ = [n for n in sorted({*fa, *fb}) if fa.get(n) != fb.get(n)]
    if differ and b != "ours":
        for _ in range(2):
            if run(b, a, cwd, csc, args, to, H + "/kept", True)[1] != fb:
                return label, "random", [(n, len(fa.get(n, b"")), len(fb.get(n, b""))) for n in differ]
    if not differ and told(sa) != told(sb):
        x, y = collections.Counter(told(sa)), collections.Counter(told(sb))
        return label, "says", [f"only {a}: {l}" for l in (x - y).elements()] + [f"only {b}: {l}" for l in (y - x).elements()]
    return label, "differ" if differ else "same", [(n, len(fa.get(n, b"")), len(fb.get(n, b""))) for n in differ]


if __name__ == "__main__":
    a, b, *names = sys.argv[1:]
    only = os.environ.get("ONLY", "")
    jobs = [(a, b, *c) for n in names or sorted(os.listdir(H + "/said")) for c in commands(n) if only in c[1] + " ".join(x for x in c[3] if x.startswith("/out:"))]
    with ThreadPool(int(os.environ.get("JOBS", "6"))) as pool:
        results = list(pool.imap(one, jobs))
    why = collections.Counter()
    for label, how, more in results:
        if how == "FAILED":
            for w, lines in more:
                for l in {re.sub(r"'[^']*'", "'_'", l) for l in lines}:
                    why[(w, l[:160])] += 1
        if how != "same" and not os.environ.get("QUIET"):
            print(f"{label}: {how} {more if how != 'FAILED' else more[0][0] + ': ' + more[0][1][0]}"[:330])
    for (w, l), n in why.most_common(40):
        print(f"{n:4} {w}: {l}")
    c = collections.Counter((r[0].split()[0], r[1]) for r in results)
    print("; ".join(f"{n}: " + ", ".join(f"{c[(n, h)]} {h}" for h in ("same", "random", "says", "differ", "FAILED") if c[(n, h)]) for n in dict.fromkeys(r[0].split()[0] for r in results)))
