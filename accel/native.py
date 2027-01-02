#!/usr/bin/env python3
"""Compiles the analyzers and generators of what was built with the stand-in into native libraries, for our `csc`.

    accel/native.py [PROJECT ...]

It goes by the plans that the stand-in has kept, so build first. PROJECT: only projects with this in their path. Those whose
files go together share a library. One takes up to ten minutes and 13 GB (in `job run` if there is such a thing), is some
200 MB, and has to be made again after an update of the SDK or of a package with analyzers: until then Roslyn does those
projects, as it does all that have no library.
"""
import collections, hashlib, os, re, shutil, subprocess, sys, tempfile

here = os.path.dirname(os.path.realpath(__file__))
at = os.environ.get("BLOOD_DOTNET_HOME", os.path.expanduser("~/.local/share/blood-dotnet"))


def sha(path, known={}):
    if path not in known:
        with open(path, "rb") as f: known[path] = hashlib.file_digest(f, "sha256").hexdigest()
    return known[path]


def sets(wanted):
    """What the compilations need: Roslyn, and the files by their name; with the references and how often that is so."""
    found = {}
    with tempfile.TemporaryDirectory() as to:
        subprocess.run([f"{at}/dotnet", "--blood-compilations", to], check=True)
        for f in sorted(os.listdir(to)):
            project, roslyn, *rest = open(f"{to}/{f}").read().split("\n")
            if wanted and not any(w in project for w in wanted): continue
            files = {os.path.basename(x[10:]).lower(): x[10:] for x in rest if x.startswith("/analyzer:")}
            if not files or not all(map(os.path.exists, files.values())): continue
            key = (roslyn, tuple(sorted((n, sha(p)) for n, p in files.items())))
            x = found.setdefault(key, [files, set(), set()])
            x[1].add(project[1:])
            x[2].update(r for r in rest if r.startswith("/r:"))
    return found


def libraries(found):
    """Puts together those that have no two files of one name, the most used first."""
    made = []
    for (roslyn, hashes), (files, projects, refs) in sorted(found.items(), key=lambda x: (-len(x[1][1]), x[0])):
        for l in made:
            if l["roslyn"] == roslyn and all(l["hashes"].get(n, h) == h for n, h in hashes): break
        else:
            l = {"roslyn": roslyn, "hashes": {}, "files": {}, "projects": set(), "refs": {}}
            made.append(l)
        l["hashes"].update(hashes); l["files"].update(files); l["projects"] |= projects
        for r in refs: l["refs"].setdefault(os.path.basename(r).lower(), r)
    return made


def covered(l):
    """Is there a library already that has all of it?"""
    want = set(l["hashes"].values()) | {sha(f"{at}/csc-host.dll")} | {sha(f"{l['roslyn'][8:]}/{f}") for f in ("Microsoft.CodeAnalysis.dll", "Microsoft.CodeAnalysis.CSharp.dll")}
    lists = [f for f in os.listdir(f"{at}/aot") if f.endswith(".list")] if os.path.isdir(f"{at}/aot") else []
    return any(want <= set(re.findall(r"\b[0-9a-f]{64}\b", open(f"{at}/aot/{f}").read())) for f in lists)


if not os.path.exists(f"{at}/csc"): sys.exit(f"there is no csc in {at}: run accel/install.sh first")
all_ = libraries(sets(sys.argv[1:]))
if not all_: sys.exit("no plan has such a compilation: build it with the stand-in first")
failed = 0
for i, l in enumerate(all_):
    print(f"{len(l['projects'])} compilations with {len(l['files'])} analyzers and generators: {', '.join(sorted(os.path.basename(p.split('::')[0]) for p in l['projects'])[:6])}", flush=True)
    if covered(l): print("  there is a library already"); continue
    with tempfile.NamedTemporaryFile("w", suffix=".rsp", delete=False) as f: f.write("\n".join([l["roslyn"], *("/analyzer:" + p for p in l["files"].values()), *l["refs"].values()]))
    command = ["python3", f"{here}/../host/aot/build.py", at, f.name]
    job = f"native-{os.getpid()}-{i}"
    if shutil.which("job"):
        ok = subprocess.run(["job", "run", job, "--mem", "13G", "--dir", here, "--", *command]).returncode == 0 and subprocess.run(["job", "wait", job]).returncode == 0
    else: ok = subprocess.run(command).returncode == 0
    os.remove(f.name)
    if not ok: print("  that did not work: Roslyn goes on doing these"); failed = 1
sys.exit(failed)
