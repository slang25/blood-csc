#!/usr/bin/env python3
"""Checks taking over a build where the new checkout is not like the old one, and where something goes wrong.

    accel/verify_shelf.py FOLDER CLONE WORK [build arguments | test ... | run ...]

FOLDER holds the stand-in (accel/build.sh). WORK is made if need be. One worktree of CLONE is built with the stand-in,
which puts the build on the shelf. For each scenario another worktree is changed in some way and built twice at the
same path, by the real `dotnet` and by the stand-in: files, permissions, text and exit code have to be the same,
whether or not anything was taken over, and `dotnet` has to find nothing to do afterwards. Then builds on the shelf are
damaged, take-overs are killed, and several are made at once. Web projects are compared as in verify_adopt.py, with the
same keys and without the times in the SDK's lists. SOURCE=file is the source to edit, or else the longest one of a
project that others refer to;
ONLY=name,name limits the scenarios, and WORKERS (3) says how many run at the same time.
"""
import concurrent.futures, glob, os, random, re, shutil, subprocess, sys, time

here = os.path.dirname(os.path.abspath(__file__))
exec(open(here + "/verify_adopt.py").read().split('if not os.environ.get("KEEP_DONOR"):')[0].split('"""', 2)[2])

only = [x for x in os.environ.get("ONLY", "").split(",") if x]
workers = int(os.environ.get("WORKERS", "3"))
tracked = subprocess.run(["git", "-C", clone, "ls-files"], capture_output=True, text=True).stdout.splitlines()


def in_project(f):
    """The project file nearest above `f`."""
    d = os.path.dirname(f)
    while True:
        for p in tracked:
            if os.path.dirname(p) == d and p.endswith(".csproj"):
                return p
        if not d:
            return None
        d = os.path.dirname(d)


def pick():
    if s := os.environ.get("SOURCE"):
        return s
    referred = {}
    for p in tracked:
        if p.endswith(".csproj"):
            for r in re.findall(r'ProjectReference\s+Include="([^"]+)"', open(f"{clone}/{p}", encoding="utf-8-sig").read()):
                q = os.path.normpath(os.path.join(os.path.dirname(p), r.replace("\\", "/")))
                referred[q] = referred.get(q, 0) + 1
    best = max(referred, key=lambda q: (referred[q], q)) if referred else None
    found = [f for f in tracked if f.endswith(".cs") and (best is None or f.startswith(os.path.dirname(best) + "/"))]
    return max(found or [f for f in tracked if f.endswith(".cs")], key=lambda f: os.path.getsize(f"{clone}/{f}"))


source = pick()
project = in_project(source)
folder = os.path.dirname(project)
print(f"editing {source} of {project}")


def append(f, text):
    def change(w):
        with open(f"{w}/{f}", "a", encoding="utf-8") as o:
            o.write(text)
    return change


def write(f, text):
    def change(w):
        os.makedirs(os.path.dirname(f"{w}/{f}") or w, exist_ok=True)
        with open(f"{w}/{f}", "w", encoding="utf-8") as o:
            o.write(text)
    return change


def replace(f, old, new):
    def change(w):
        t = open(f"{w}/{f}", encoding="utf-8", newline="").read()
        assert old in t, f"{old} is not in {f}"
        with open(f"{w}/{f}", "w", encoding="utf-8", newline="") as o:
            o.write(t.replace(old, new, 1))
    return change


def crlf(w):
    b = open(f"{w}/{source}", "rb").read()
    open(f"{w}/{source}", "wb").write(b.replace(b"\n", b"\r\n") if b"\r\n" not in b else b.replace(b"\r\n", b"\n"))


def rename(w):
    os.rename(f"{w}/{source}", f"{w}/{source[:-3]}Renamed.cs")


def props(text):
    """In the project itself, so that it holds whatever is imported."""
    return replace(project, "</Project>", f"<PropertyGroup>{text}</PropertyGroup></Project>")


def commit(w):
    git(w, "add", "-A")
    git(w, "-c", "user.name=Someone", "-c", "user.email=someone@example.com", "commit", "-q", "--allow-empty", "-m", "More")


probe = folder + "/BloodProbe.cs"
probe_class = "namespace BloodProbe { internal static class Added { internal static int One() => 1; } }\n"
nothing = lambda w: None
# name: what is different before the first build, and what is changed after it, if anything; more changes, with a build
# after each, make a list
scenarios = {
    "same": (nothing, None),
    "comment": (append(source, "\n// one more line\n"), None),
    "added": (write(probe, probe_class), None),
    "new folder": (write(folder + "/BloodProbe/Deep/BloodProbe.cs", probe_class), None),
    "new empty folder": (lambda w: os.makedirs(f"{w}/{folder}/BloodProbe/Deep"), None),
    "commit a new folder": (lambda w: (write(folder + "/BloodProbe/Deep/BloodProbe.cs", probe_class)(w), commit(w)), None),
    "public": (write(probe, probe_class.replace("internal static class", "public static class").replace("internal static int", "public static int")), None),
    "warning": (write(probe, probe_class.replace("=> 1;", "{ int unused; return 1; }")), None),
    "error": (write(probe, probe_class.replace("=> 1;", "=> nowhere;")), None),
    "deleted": (lambda w: os.remove(f"{w}/{source}"), None),
    "renamed": (rename, None),
    "line ends": (crlf, None),
    "byte order mark": (lambda w: open(f"{w}/{source}", "r+b").write(b"\xef\xbb\xbf" + open(f"{w}/{source}", "rb").read().removeprefix(b"\xef\xbb\xbf")), None),
    "older": (lambda w: os.utime(f"{w}/{source}", (1e9, 1e9)), None),
    "executable": (lambda w: os.chmod(f"{w}/{source}", 0o755), None),
    "version": (props("<Version>9.8.7</Version>"), None),
    "constant": (props("<DefineConstants>$(DefineConstants);BLOOD_PROBE</DefineConstants>"), None),
    "editorconfig": (write(folder + "/.globalconfig", "is_global = true\ndotnet_diagnostic.CS0168.severity = none\n"), None),
    "resources": (write(folder + "/BloodProbe.resx", '<?xml version="1.0" encoding="utf-8"?><root><resheader name="resmimetype"><value>text/microsoft-resx</value></resheader><resheader name="version"><value>2.0</value></resheader><resheader name="reader"><value>System.Resources.ResXResourceReader, System.Windows.Forms</value></resheader><resheader name="writer"><value>System.Resources.ResXResourceWriter, System.Windows.Forms</value></resheader><data name="Hi"><value>Hello</value></data></root>'), None),
    "props above": (write(folder + "/Directory.Build.props", "<Project><PropertyGroup><Product>Probe</Product></PropertyGroup></Project>"), None),
    "note": (write("BLOOD-PROBE.md", "nothing\n"), None),
    "committed edit": (lambda w: (append(source, "\n// one more line\n")(w), commit(w)), None),
    "branch": (lambda w: git(w, "checkout", "-q", "-B", "blood-probe-" + os.path.basename(w)), None),
    "restored": (lambda w: subprocess.run(["dotnet", "restore", *[a for a in args if not a.startswith("-")]], cwd=w, env=dict(env, BLOOD_DOTNET="off"), capture_output=True), None),
    "error then fixed": (append(source, "\nnowhere\n"), lambda w: git(w, "checkout", "-q", source)),
    # after taking over
    "then nothing": (nothing, nothing),
    "then comment": (nothing, append(source, "\n// one more line\n")),
    "then public": (nothing, write(probe, probe_class.replace("internal", "public"))),
    "then error": (nothing, append(source, "\nnowhere\n")),
    "then deleted": (nothing, rename),
    "then version": (nothing, props("<Version>9.8.7</Version>")),
    "then commit": (nothing, commit),
    "then commit an edit": (nothing, lambda w: (append(source, "\n// one more line\n")(w), commit(w))),
    "then edit and commit": (nothing, [append(source, "\n// one more line\n"), commit]),
    "then commits": (nothing, [commit, append(source, "\n// one more line\n"), commit, commit]),
    "then commit an error": (nothing, [lambda w: (append(source, "\nnowhere\n")(w), commit(w)), lambda w: (git(w, "checkout", "-q", "HEAD~", source), commit(w))]),
    "then commit a new file": (nothing, lambda w: (write(probe, probe_class)(w), commit(w))),
    "then new file and commit": (nothing, [write(probe, probe_class), commit]),
    "then rename and commit": (nothing, [rename, commit]),
    "then project and commit": (nothing, [props("<Version>9.8.7</Version>"), commit]),
    "then branches": (nothing, [write(probe, probe_class), lambda w: (commit(w), git(w, "checkout", "-qf", "--detach", head)), lambda w: git(w, "checkout", "-qf", "--detach", "HEAD@{1}")]),
    "then commit a rename": (nothing, lambda w: (rename(w), commit(w))),
    "then commit the project": (nothing, lambda w: (props("<Version>9.8.7</Version>")(w), commit(w))),
    "then commit and back": (nothing, [lambda w: (append(source, "\n// one more line\n")(w), commit(w)), lambda w: git(w, "checkout", "-qf", "--detach", head)]),
    "then project and back": (nothing, [props("<Version>9.8.7</Version>"), lambda w: git(w, "checkout", "-q", project)]),
    "then commit with less": (nothing, [lambda w: shutil.rmtree(f"{w}/{folder}/obj", ignore_errors=True), commit]),
    "then lost": (nothing, lambda w: [shutil.rmtree(d) for d in glob.glob(f"{glob.escape(w)}/{glob.escape(folder)}/bin")]),
}


def place(name):
    return f"{work}/s/{name.replace(' ', '-')}"


# the keys that were first made in each place for its web projects. They are random, so both have to build with the same
first_keys = {}


def fresh(w):
    if os.path.exists(w):
        if not first_keys.get(w):
            first_keys[w] = keys(w)
        git(w, "reset", "-q", "--hard")
        git(w, "clean", "-xdfq")
        git(w, "checkout", "-qf", "--detach", head)
        plant(w, first_keys[w])
    # what the stand-in knows of this place
    for d in glob.glob(work + "/cache/blood-dotnet/*/plan"):
        try:
            mine = (w + "/").encode() in open(d, "rb").read()
        except FileNotFoundError:
            continue  # another case is at work in it, so it is not of this place
        if mine:
            shutil.rmtree(os.path.dirname(d))


def go_on(step, w):
    """Makes the next change. If the keys go with it, they come back, or the two builds would each make others."""
    had = keys(w)
    step(w)
    plant(w, {p: data for p, data in had.items() if not os.path.exists(f"{w}/{p}")})


def again(w):
    """What the real `dotnet` still does after our build."""
    now = tree(w)
    facts = place("facts") + os.path.basename(w)
    _, _, ran = compiled_again(w, facts)
    later = tree(w)
    bad = [f"dotnet compiled {ran} projects again"] if ran else []
    return bad + ["dotnet then changed " + p for p in sorted(now.keys() | later.keys()) if now.get(p) != later.get(p) and not p.endswith(LEFT_OUT)]


def compare(truth, mine):
    """What is different between two builds: exit code, text and files."""
    bad = []
    (code, text, files), (c, said, got) = truth, mine
    if c != code:
        bad.append(f"exit {code} and {c}")
    x, y = lines(text), lines(said)
    if verb == "test" and code:
        # with VSTest the real one does it again after an error, and finds everything restored
        x, y = ([l for l in z if not re.search(r"^  Restored |projects are up-to-date for restore", l)] for z in (x, y))
    # restoring says how long it took, and what was restored before is not restored again
    if x != y:
        bad += ["text: - " + l for l in x if l not in y][:3] + ["text: + " + l for l in y if l not in x][:3] or ["text: other counts"]
    random = never_the_same()
    for p in sorted(files.keys() | got.keys()):
        if os.path.splitext(os.path.basename(p))[0] in random:
            continue
        # after an error MSBuild does not get to the projects that depend on it, and we have their files already
        if code and (p not in files or p.endswith(".FileListAbsolute.txt")) or p.endswith("/") and any(f.startswith(p) for f in got):
            continue
        if files.get(p) != got.get(p) and not p.endswith(LEFT_OUT):
            bad.append(("only dotnet: " if p not in got else "only ours: " if p not in files else "different: ") + p)
    return bad


def file_lists(at):
    """The lines of the files where MSBuild lists what it wrote, in no order."""
    return {os.path.relpath(p, at): sorted(open(p).read().splitlines()) for p in glob.glob(at + "/**/obj/**/*.FileListAbsolute.txt", recursive=True)}


def run(name):
    before, after = scenarios[name]
    w = place(name)
    fresh(w)
    before(w)
    code, text, _, slow = build(w, "off")
    steps = after if isinstance(after, list) else [after] if after else []
    for step in steps:
        go_on(step, w)
        code, text, _, slow = build(w, "off")
    truth = code, text, tree(w, timeless)
    lists = file_lists(w)
    fresh(w)
    before(w)
    code, text, notes, fast = build(w, "explain")
    took = any("took over" in n for n in notes)
    for step in steps:
        go_on(step, w)
        code, text, notes, fast = build(w, "explain")
    if steps and not took:
        notes = ["accel: nothing was taken over"] + notes
    mine = tree(w, timeless)
    bad = compare(truth, (code, text, mine))
    if name == "error then fixed":
        # MSBuild puts first what it wrote before the error, and we were not there to see the order
        ours = file_lists(w)
        bad = [x for x in bad if not (x.startswith("different: ") and x[11:] in lists and lists[x[11:]] == ours.get(x[11:]))]
    if not code:
        bad += again(w)
    said = next((n for n in notes if "took over" in n), None) or (notes[0] if notes else "replayed")
    said = said.replace(work, "").replace("accel: ", "")
    return name, bad, f"{slow:.2f} s, {fast:.2f} s: {said[:230]}"


def report(name, bad, said):
    print(f"  {'RIGHT' if not bad else 'WRONG'} {name}: {said}", *bad[:8], sep="\n      ", flush=True)
    return len(bad) > 0


subprocess.run(["rm", "-rf", work + "/cache"])
subprocess.run(["git", "-C", clone, "worktree", "prune"])
head = subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
chosen = [n for n in scenarios if not only or n in only]
FAULTS = ("second hand", "damaged", "killed", "killed at a commit", "at once")
faults = [n for n in FAULTS if not only or n in only]
if unknown := [x for x in only if x not in scenarios and x not in FAULTS]:
    sys.exit(f"ONLY names no scenario of ours: {', '.join(unknown)}")
for p in [a, *map(place, chosen), *(f"{work}/s/{x}" for x in ("f1", "f2", "f3", "f4") if faults or x == "f1")]:
    if not os.path.exists(p):
        git(clone, "worktree", "add", "--detach", p, head)
git(a, "clean", "-xdfq")
git(a, "checkout", "-q", "--detach", head)
_, _, notes, _ = build(a, "explain")
print(*notes, sep="\n")
if not any("put on the shelf" in n for n in notes):
    sys.exit("nothing to take over")
# generators have to be seen first
if not only or faults or chosen:
    first = place("same") if "same" in chosen else f"{work}/s/f1"
    fresh(first)
    build(first, "explain")

# what this one records may go on the shelf, and MSBuild then lists the files in another order than after a build of its own
LAST = "error then fixed"
wrong = 0
with concurrent.futures.ThreadPoolExecutor(workers) as pool:
    for r in pool.map(run, [n for n in chosen if n != LAST]):
        wrong += report(*r)

if faults:
    w = f"{work}/s/f1"
    fresh(w)
    code, text, _, _ = build(w, "off")
    truth = code, text, tree(w, timeless)

if "second hand" in faults:
    # `f2` takes over, goes its own way and is recorded again; `f3`, at its commit, takes over from it alone
    second, third = f"{work}/s/f2", f"{work}/s/f3"
    fresh(second)
    build(second, "explain")
    write(probe, probe_class)(second)
    commit(second)
    failed, _, saved, _ = build(second, "explain")
    there = subprocess.run(["git", "-C", second, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    aside = [p for p in glob.glob(work + "/cache/blood-dotnet/shelf/*/*") if not os.path.basename(p).startswith(there)]
    for p in aside:
        os.rename(p, work + "/aside-" + os.path.basename(p))
    got = []
    for mode in ("off", "explain"):
        fresh(third)
        git(third, "checkout", "-q", "--detach", there)
        code, text, notes, _ = build(third, mode)
        got.append((code, text, tree(third, timeless)))
    wrong += report("second hand", compare(*got), "the edit does not compile here, so there was nothing to take over" if failed else (notes[0] if any("took over" in n for n in notes) else saved[-1]).replace(work, "")[7:230])
    for p in aside:
        os.rename(work + "/aside-" + os.path.basename(p), p)

if "damaged" in faults:
    random.seed(1)
    shelf = [p for p in glob.glob(work + "/cache/blood-dotnet/shelf/*/*") if os.path.basename(p) != "generators"]
    good = {p: open(p, "rb").read() for p in shelf}
    for how in ("one bit", "one bit", "one bit", "half", "zeros", "nothing"):
        for p in glob.glob(work + "/cache/blood-dotnet/shelf/*/*"):
            if p not in good:
                os.remove(p)
        for p, b in good.items():
            b = bytearray(b)
            if how == "one bit":
                b[random.randrange(len(b))] ^= 1 << random.randrange(8)
            elif how == "half":
                b = b[: len(b) // 2]
            elif how == "zeros":
                b[len(b) // 2 :] = bytes(len(b) - len(b) // 2)
            else:
                b = b""
            open(p, "wb").write(b)
        fresh(w)
        code, text, notes, t = build(w, "explain")
        bad = compare(truth, (code, text, tree(w, timeless)))
        if any("took over" in n for n in notes):
            bad.append("a damaged build was taken over")
        wrong += report(f"damaged, {how}", bad, notes[0][-120:])
    for p in glob.glob(work + "/cache/blood-dotnet/shelf/*/*"):
        os.remove(p)
    for p, b in good.items():
        open(p, "wb").write(b)

if "killed" in faults:
    for ms in (3, 8, 15, 25, 40, 60, 90, 130, 200):
        fresh(w)
        q = subprocess.Popen(["dotnet", verb, *args], cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(ms / 1000)
        ended = q.poll() is not None
        q.kill()
        q.wait()
        code, text, notes, t = build(w, "explain")
        # what was restored or compiled before it was killed is not told again
        bad = [x for x in compare(truth, (code, text, tree(w, timeless))) if not x.startswith("text")]
        # seen once, on a very busy machine: a reference assembly that differed
        for x in bad:
            if x.startswith("different: "):
                os.makedirs(work + "/kept", exist_ok=True)
                shutil.copy2(w + "/" + x[11:], f"{work}/kept/{ms}-{os.path.basename(x)}")
        wrong += report(f"killed after {ms} ms{' (it had ended)' if ended else ''}", bad, f"{t:.2f} s: {(notes or ['replayed'])[0][-120:]}")

if "killed at a commit" in faults:
    changes = lambda: (append(source, "\n// one more line\n")(w), commit(w))
    fresh(w)
    build(w, "off")
    changes()
    code, text, _, _ = build(w, "off")
    truth = code, text, tree(w, timeless)
    for ms in (3, 10, 20, 35, 50, 80, 120, 200):
        fresh(w)
        build(w, "explain")
        changes()
        q = subprocess.Popen(["dotnet", verb, *args], cwd=w, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(ms / 1000)
        ended = q.poll() is not None
        q.kill()
        q.wait()
        code, text, notes, t = build(w, "explain")
        mine = tree(w, timeless)
        bad = [x for x in compare(truth, (code, text, mine)) if not x.startswith("text")] + again(w)
        wrong += report(f"killed {ms} ms after a commit{' (it had ended)' if ended else ''}", bad, f"{t:.2f} s: {(notes or ['replayed'])[0].replace(work, '')[-150:]}")

if "at once" in faults:
    places = [f"{work}/s/{x}" for x in ("f1", "f2", "f3", "f4")]
    truths = []
    for p in places:
        fresh(p)
        c, t, _, _ = build(p, "off")
        truths.append((c, t, tree(p, timeless)))
    for p in places:
        fresh(p)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        # two in each place
        got = list(pool.map(lambda p: build(p, "explain"), places + places))
    for p, t in zip(places, truths):
        bad = [x for x in compare(t, (got[places.index(p)][0], "", tree(p, timeless))) if not x.startswith("text")]
        wrong += report("at once, " + os.path.basename(p), bad, " and ".join((got[i][2] or ["replayed"])[0][7:100] for i in (places.index(p), places.index(p) + 4)))

if LAST in chosen:
    wrong += report(*run(LAST))

print("RIGHT" if not wrong else f"WRONG: {wrong}")
sys.exit(wrong != 0)
