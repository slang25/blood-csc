"""Builds the same edits with the stand-in and with `dotnet`, and compares all that they leave.

    accel/verify.py SHIM_FOLDER REPOSITORY FILE.cs|FILE.fs|FILE.proto|FILE.css|FILE.md [build arguments | run ... | test ...]

For every step the edit is made, and both build from exactly the same tree at the same path: first
`dotnet`, then, with the tree put back as it was, the stand-in. The next step goes on from the tree
that the stand-in left, so that a mistake of it would be built upon. Compared are all files outside
.git, without the times in packages, what is printed, and the exit code. When a file differs `dotnet` builds the step once more, and
if its own two results differ in that file too, it does not count. REPOSITORY is changed: give it a clone. FILE is a source file
in it that others depend on.
"""
import atexit, filecmp, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from verify_zip import contents, linked

shim, repo, file, args = os.path.abspath(sys.argv[1]), os.path.realpath(sys.argv[2]), sys.argv[3], sys.argv[4:]
if not os.path.exists(shim + "/dotnet") or not any(f.startswith("Recorder.") for f in os.listdir(shim)): sys.exit(f"there is no stand-in in {shim}")
only = [s for s in os.environ.get("STEPS", "").split(",") if s]
temp = tempfile.mkdtemp(prefix="verify", dir=os.environ.get("WORK"))
kept, cache = temp + "/tree/", temp + "/cache"
file = os.path.join(repo, file)
where = os.path.dirname(file)
while not [f for f in os.listdir(where) if f.endswith("proj")]: where = os.path.dirname(where)
project = os.path.join(where, [f for f in os.listdir(where) if f.endswith("proj")][0])
is_git = os.path.exists(repo + "/.git")
environment = {k: v for k, v in os.environ.items() if k not in ("BLOOD_DOTNET", "STEPS")}


def names(at):
    """Of the files below `at` that have several names: for each what those are there, and the number of those that have
    one elsewhere."""
    found = {}
    for d, ds, fs in os.walk(at):
        if d == at and ".git" in ds: ds.remove(".git")
        for f in fs:
            s = os.lstat(os.path.join(d, f))
            if s.st_nlink > 1: found.setdefault((s.st_ino, s.st_nlink), set()).add(os.path.relpath(os.path.join(d, f), at))
    return {p: same for same in found.values() if len(same) > 1 for p in same}, {p: n for (n, count), same in found.items() if count > len(same) for p in same}


elsewhere, anchors = {}, []


def anchor(number):
    """Where we keep a name of our own for the file with this number, which is elsewhere and has a link in the repository, so
    that it can be linked to again wherever it is. It has to be on the same file system, and where nobody looks: in .git, or
    beside a repository that has no such folder."""
    if not anchors:
        anchors.append(tempfile.mkdtemp(prefix="verify", dir=repo + "/.git" if os.path.isdir(repo + "/.git") else os.path.dirname(repo)))
        atexit.register(shutil.rmtree, anchors[0], ignore_errors=True)
    return f"{anchors[0]}/{number}"


def sync(a, b):
    """Makes the folder `b` like `a`. One of them is the repository; for the other we note what is linked to files elsewhere."""
    within, beyond = names(a)
    to_repo = b == repo + "/"
    if to_repo:
        beyond = elsewhere[a]
        for p, number in beyond.items():
            # it is not ours to put back
            was, now = os.stat(os.path.join(a, p)), os.stat(anchor(number))
            if was.st_mtime_ns != now.st_mtime_ns or not filecmp.cmp(os.path.join(a, p), anchor(number), shallow=False):
                sys.exit(f"a build wrote to a file outside of the repository, through its link {p}: what was there cannot be put back")
    else:
        elsewhere[b] = beyond
        for p, number in beyond.items():
            if not os.path.exists(anchor(number)): os.link(os.path.join(a, p), anchor(number))
    # rsync makes links, but leaves those that are there and should not be
    was_within, was_beyond = names(b)
    for p in was_within.keys() | was_beyond.keys():
        if was_within.get(p) != within.get(p) or was_beyond.get(p) != beyond.get(p): os.remove(os.path.join(b, p))
    subprocess.run(["rsync", "-aH", "--modify-window=-1", "--delete", "--exclude=/.git", a, b], check=True)
    if not to_repo: return
    there = names(b)[1]
    for p, number in beyond.items():
        if there.get(p) != number:
            os.remove(os.path.join(b, p))
            os.link(anchor(number), os.path.join(b, p))


def tree():
    r = {}
    for d, ds, fs in os.walk(repo):
        if d == repo and ".git" in ds: ds.remove(".git")
        for f in fs:
            # these hold the times of files, and so are never the same twice
            if f.endswith((".dswa.cache.json", ".AssemblyReference.cache", ".GenerateResource.cache")): continue
            p = os.path.join(d, f)
            r[p[len(repo) + 1:]] = os.readlink(p) if os.path.islink(p) else hashlib.sha1(contents(p)).hexdigest()
    return linked(repo, r)


def build(ours):
    e = dict(environment, **({"PATH": shim + ":" + environment["PATH"], "XDG_CACHE_HOME": cache, "BLOOD_DOTNET": "explain"} if ours else {}))
    t = time.time()
    p = subprocess.run(["dotnet", *(args if args[:1] in (["run"], ["test"]) else ["build", *args])], cwd=repo, env=e, capture_output=True, text=True)
    return time.time() - t, p.returncode, p.stdout, p.stderr


def told(s):
    """What was printed, less times, and in no order: projects are built at the same time."""
    s = re.sub(r"Time Elapsed [\d:.]+", "Time Elapsed", s)
    s = re.sub(r"\(in [\d.,]+ (ms|sec|min)\)", "", s)
    if args[:1] == ["test"]: s = re.sub(r"\d+(\.\d+)?m?s( \d+ms)?\b|< 1 ms|\d+ ms|\d+ s\b|\d\d:\d\d:\d\d\.\d+", "TIME", s)
    return sorted(s.split("\n"))


def git(*a): subprocess.run(["git", "-C", repo, "-c", "user.name=v", "-c", "user.email=v@localhost", *a], check=True, capture_output=True)


source = open(file, encoding="utf-8-sig").read()
bom = open(file, "rb").read(3) == b"\xef\xbb\xbf"
ending = os.path.splitext(file)[1]
extra = os.path.join(where, "BloodProbeExtra" + ending)

# of each language: code that others cannot see, code that they can, a mistake, and a new file before and after an edit
BODY, PUBLIC, ERROR, NEW, NEWER = {
    ".cs": ("internal static class BloodProbe { internal static int P() => %d; }\n",
            "/// <summary>P</summary>\npublic static class BloodProbe2 {\n/// <summary>P</summary>\npublic static int P%d() => 42; }\n",
            "class BloodProbe { int P() => nothing; }\n", "internal static class BloodProbeExtra { }\n", "internal static class BloodProbeExtra { internal const int A = 1; }\n"),
    ".fs": ("module internal BloodProbe =\n    let p () = %d\n", "module BloodProbe2 =\n    /// P\n    let p%d () = 42\n",
            "module BloodProbe =\n    let p () : int = nothing\n", "module BloodProbeExtra\n", "module BloodProbeExtra\nlet a = 1\n"),
    ".proto": ("// %d\n", "message BloodProbe { int32 p%d = 1; }\n", "message BloodProbe { Nothing p = 1; }\n",
               'syntax = "proto3";\n', 'syntax = "proto3";\nmessage BloodProbeExtra { int32 a = 1; }\n'),
    # texts that are served or packed, in which nothing is a mistake
    ".css": ("/* %d */\n", ".probe%d { margin: 0; }\n", "nothing\n", "p { margin: 0; }\n", "p { margin: 1px; }\n"),
    ".md": ("%d\n", "# %d\n", "nothing\n", "new\n", "newer\n"),
}[ending]


def write(text, to=file, encoding="utf-8-sig" if bom else "utf-8"):
    with open(to, "w", encoding=encoding, newline="") as f: f.write(text)


def body(n): return source + "\n" + BODY % n
def public(n): return source + "\n" + PUBLIC % n


def drop_output():
    """Loses one assembly that was copied to where a program can find it."""
    name = os.path.splitext(os.path.basename(project))[0] + ".dll"
    found = [os.path.join(d, f) for d, _, fs in os.walk(repo) for f in fs if f == name and "/ref" not in d and "/obj/" not in d]
    if found: os.remove(sorted(found)[-1])


def edit_project():
    s = open(project, encoding="utf-8-sig").read()
    open(project, "w").write(s.replace("</Project>", "  <PropertyGroup><Product>Probe</Product></PropertyGroup>\n</Project>"))


def settings():
    for d, ds, fs in os.walk(repo):
        ds[:] = [x for x in ds if x not in (".git", "obj", "bin", "artifacts")]
        if "appsettings.json" in fs:
            open(d + "/appsettings.json", "a").write("\n")
            return


def commit(): git("commit", "-qam", "probe", "--allow-empty")
def branch(): git("checkout", "-q", "-b", "probe-%d" % time.time()); write(body(9)); git("commit", "-qam", "on a branch")


def listed():
    """The times of the file that the SDK's lists of static web assets have, if it is in any. Those of other files are of each build."""
    times = []
    for p in sorted(glob.glob(glob.escape(os.path.dirname(project)) + "/obj/**/staticwebassets.build.json", recursive=True)):
        times += [(a["Identity"], a["LastWriteTime"]) for a in json.load(open(p))["Assets"] if a["Identity"] == file]
    return times


steps = [
    ("first build", lambda: None), ("nothing", lambda: None), ("body", lambda: write(body(1))), ("body again", lambda: write(body(2))),
    ("public", lambda: write(public(1))), ("touch", lambda: os.utime(file)), ("error", lambda: write(source + "\n" + ERROR)),
    ("error again", lambda: None), ("mended", lambda: write(body(3))), ("lost output", drop_output), ("new file", lambda: write(NEW, extra, "utf-8")),
    ("edit new file", lambda: write(NEWER, extra, "utf-8")), ("file gone", lambda: os.remove(extra)),
    ("settings", settings), ("project", edit_project), ("after project", lambda: write(body(4))),
    ("environment", lambda: environment.update(Product="Other")), ("body in environment", lambda: write(body(6))), ("body again there", lambda: write(body(7))), ("lost output there", drop_output), ("environment back", lambda: environment.pop("Product")),
    *([("commit", commit), ("body after commit", lambda: write(body(5))), ("branch", branch), ("switch back", lambda: git("checkout", "-q", "-"))] if is_git else []),
    ("as it was", lambda: write(source)),
]
wrong = 0
unsteady = set()
times = []
print(f"{repo} {' '.join(args)}\n{'step':18} {'dotnet':>8} {'ours':>8}  how", flush=True)
for name, do in steps:
    do()
    if only and name not in only and name != "first build": continue
    sync(repo + "/", kept)
    t0, c0, o0, _ = build(False)
    a, x = tree(), listed()
    sync(kept, repo + "/")
    t1, c1, o1, said = build(True)
    b, y = tree(), listed()
    how = "; ".join(l[7:] for l in said.split("\n") if l.startswith("accel: ")).replace(repo, "")
    how = re.sub(r"/\S*/(?=[^/\s]+\.(dll|props|targets))", "", how)
    differ = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k) and k not in unsteady)
    print(f"{name:18} {t0:7.2f}s {t1:7.3f}s  {how[:300]}", flush=True)
    times.append((name, t0, t1, how))
    if x != y:
        wrong += 1
        print(f"  the lists of static web assets have another time: {x} and {y}")
    if differ:
        # is it us, or does `dotnet` not make the same twice either?
        sync(repo + "/", temp + "/ours/")
        for _ in range(4):
            sync(kept, repo + "/"); build(False); again = tree()
            unsteady |= {k for k in differ if a.get(k) != again.get(k)}
            # some are even named after what is random in them
            renamed = {os.path.dirname(k) for k in a.keys() ^ again.keys()}
            unsteady |= {k for k in differ if k not in a and k not in again and os.path.dirname(k) in renamed}
            if unsteady >= set(differ): break
        sync(temp + "/ours/", repo + "/")
        differ = [k for k in differ if k not in unsteady]
    if differ: print(f"    {len(differ)} of {len(a)} files differ: {differ[:5]}")
    for k in differ[:5]:
        x, y = ((t.get(k) or "not there").partition(" is ") for t in (a, b))
        if x[0] == y[0]: print(f"      {k} is the same file as {x[2] or 'no other'} with dotnet, and as {y[2] or 'no other'} with ours")
    if c0 != c1: print(f"    exit codes differ: {c0}, {c1}")
    x, y = told(o0), told(o1); lines_x, lines_y = set(x), set(y)
    lost = [l for l in x if l not in lines_y]; more = [l for l in y if l not in lines_x]
    # nor pack again what is in no way new
    if name == "touch" and lost and not more and all("Successfully created package" in l for l in lost): o1 = o0
    # what was taken over and did not do is cleared away, and restored once more
    if "no saved build fits" in how and more and all("up-to-date for restore" in l for l in lost) and all(l.strip().startswith("Restored ") for l in more): o1 = o0
    # expected: when a file is touched but the same, we do not compile it again and so do not repeat its
    # warnings; and when we see a build for the first time, or have to
    # see all of it again, we compile everything, also what `dotnet` finds up to date
    if name == "touch" and all("Warning(s)" in l for l in more) or (name == "first build" or how.startswith("recording")) and all("Warning(s)" in l for l in lost) and all("warning" in l.lower() for l in more): o1 = o0
    # when a project fails, MSBuild leaves out others that name it only to be built after it; we do not
    if c0 and c1 and not lost and all(" -> " in l for l in more): o1 = o0
    if told(o0) != told(o1): print("    printed differently:", *[f"\n      - {l[:300]}" for l in lost[:6]], *[f"\n      + {l[:300]}" for l in more[:6]], "" if lost or more else "(a line more or less often)")
    wrong += bool(differ) + (c0 != c1) + (told(o0) != told(o1))
    if name == "first build" and c0: sys.exit("does not build:\n" + o0[-2000:])
if unsteady: print("never the same twice, with `dotnet` alone:", *sorted(unsteady))
if "TIMES" in os.environ: json.dump(times, open(os.environ["TIMES"], "w"))
print("the same" if not wrong else f"{wrong} differences", "in", temp)
if not wrong: subprocess.run(["rm", "-rf", temp])
sys.exit(bool(wrong))
