#!/usr/bin/env python3
"""Checks that a checkout which takes over the build of another ends up as `dotnet build` would leave it.

    accel/verify_adopt.py FOLDER CLONE WORK [build arguments | test ... | run ...]

FOLDER holds the stand-in (accel/build.sh). WORK is made if need be, and holds two worktrees of CLONE,
`one` and `other`, and a cache of their own. `one` is built with the stand-in, which puts the build on the
shelf. `other` is built with the stand-in, and then once more with the real `dotnet`, which should find nothing to compile,
and change nothing. Then `other` is cleaned, and built with the real `dotnet` alone, and every file, the text printed and
the exit code are compared. Of web projects with SDK 11 the keys that the stand-in made are put back before that, as the SDK
uses those that are there if they are good; and the times of files, which the lists of static web assets have in them, are
not compared. If there were generators that had not been seen in two checkouts, the
same is done in a third, where what they made is moved. Set KEEP_TRUTH=1 to use the real build of `other` of an
earlier run, if the keys that it was made with are still there, and OTHER=path to have it somewhere else. With EDIT=file, `other`
is one commit further than `one`, and that commit adds a line to the file, or changes nothing if the
file is `-`. An assembly of a project that says
`<Deterministic>false` is another every time, and is left out.
"""
import glob, hashlib, json, os, re, subprocess, sys, time
from verify_zip import contents, linked

# they hold the times of files; MSBuild makes them again when it next runs
LEFT_OUT = (".AssemblyReference.cache", ".dswa.cache.json", ".GenerateResource.cache")

tool, clone, work, *args = sys.argv[1:]
verb = args.pop(0) if args and args[0] in ("test", "run") else "build"
tool, clone, work = map(os.path.abspath, (tool, clone, work))
a, b = work + "/one", os.environ.get("OTHER", work + "/other")
os.makedirs(work, exist_ok=True)
env = dict(os.environ, PATH=tool + ":" + os.environ["PATH"], XDG_CACHE_HOME=work + "/cache", BLOOD_DOTNET="explain")
env.setdefault("NuGetAudit", "false")
recorder = next(tool + "/" + f for f in os.listdir(tool) if f.startswith("Recorder"))


def git(at, *what):
    # the same commit every time
    dated = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    subprocess.run(["git", "-C", at, *what], check=True, stdout=subprocess.DEVNULL, env=dated)


def build(at, mode, *more):
    t = time.time()
    r = subprocess.run(["dotnet", verb, *args, *more], cwd=at, env=dict(env, BLOOD_DOTNET=mode), text=True, capture_output=True, stdin=subprocess.DEVNULL)
    notes = [l for l in r.stderr.splitlines() if l.startswith("accel: ")]
    return r.returncode, r.stdout, notes, time.time() - t


def compiled_again(at, facts):
    """Has the real `dotnet` do it once more: its exit code, how long that took, and how many projects it compiled."""
    if verb == "build":
        c, _, _, t = build(at, "off", f"-logger:Recorder,{recorder};{facts}")
        return c, t, len([l for l in open(facts, encoding="utf-8") if l.startswith("command\t") and l.split("\t")[2] in ("Csc", "Fsc")])
    # these take no logger of ours, but what is compiled is written anew
    stamps = lambda: {p: os.stat(p).st_mtime_ns for p in glob.glob(glob.escape(at) + "/**/obj/**/*.dll", recursive=True) if "/ref/" not in p and "/refint/" not in p}
    before = stamps()
    c, _, _, t = build(at, "off")
    after = stamps()
    return c, t, sum(before.get(p) != after[p] for p in after)


def keys(at):
    """The files with the keys of web projects."""
    return {os.path.relpath(p, at): open(p, "rb").read() for p in glob.glob(glob.escape(at) + "/**/obj/**/browser-tools-key.*.json", recursive=True)}


def ids(files):
    """What tells these keys from others, and gives none of them away."""
    return {p: hashlib.sha256(data).hexdigest() for p, data in files.items()}


def private(made):
    """What is private in the keys `made`, by file, as it is and as the SDK writes it."""
    found = {}
    for p, data in made.items():
        numbers = json.loads(data).get("parameters", {})
        for n in filter(None, (numbers.get(x) for x in "dpq")):
            found.setdefault(p, set()).update((n, n.replace("+", "\\u002B")))
    return found


def plant(at, files):
    for p, data in files.items():
        os.makedirs(os.path.dirname(f"{at}/{p}"), exist_ok=True)
        open(f"{at}/{p}", "wb").write(data)


def timeless(path):
    """What is in a file, without the times of other files."""
    data = contents(path)
    name = os.path.basename(path)
    if "/staticwebassets" not in path and ".staticwebassets." not in name: return data
    if name == "staticwebassets.build.json.cache":
        return b"right" if json.load(open(path[:-6]))["Hash"].encode() == data else data
    return re.sub(rb'("LastWriteTime":"|<LastWriteTime>|"Name":"Last-Modified","Value":"|^{"Version":1,"Hash":")[^"<]*', rb"\1", data)


def tree(at, contents=contents):
    """Every file that git does not know, and every empty folder."""
    files = {}
    known = set(subprocess.run(["git", "-C", at, "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0"))
    for d, ds, fs in os.walk(at):
        if d == at and ".git" in ds:
            ds.remove(".git")
        if not ds and not fs:
            files[os.path.relpath(d, at) + "/"] = "folder"
        for f in fs:
            p = os.path.relpath(d + "/" + f, at)
            if p in known or p == ".git" or verb == "test" and "/TestResults/" in "/" + p:
                continue
            files[p] = hashlib.sha256(contents(at + "/" + p)).hexdigest() + oct(os.stat(at + "/" + p).st_mode)
    return linked(at, files, known - {""})


def lines(text):
    text = re.sub(r"\(in [\d.]+ (ms|sec|min)\)", "(in N ms)", re.sub(r"Time Elapsed .*", "", text))
    if verb != "build":
        # two projects at once break each other's lines; how long tests take
        text = re.sub(r"(pattern\.|ms|\))(?=A total|Passed!|Failed!)", r"\1\n", text)
        text = re.sub(r"\d+(\.\d+)?m?s( \d+ms)?\b|< 1 ms|\d+(\.\d+)? (ms|s|sec|m)\b|\d\d:\d\d:\d\d(\.\d+)?", "TIME", text)
        text = "\n".join(l for l in text.splitlines() if not l.startswith("MSBuild server unavailable"))
    return sorted(l for l in text.splitlines() if l.strip())


def never_the_same():
    """Assemblies of projects that say `<Deterministic>false`."""
    random = set()
    for f in glob.glob(work + "/cache/blood-dotnet/*/shelving"):
        for l in open(f, encoding="utf-8"):
            if l.startswith("command\t") and "/deterministic- " in l:
                random.add(os.path.basename(re.search(r" /out:(\S+)", l)[1])[:-4])
    return random


def differ(x, y, what):
    bad = []
    random = never_the_same()
    for p in sorted(x.keys() | y.keys()):
        if x.get(p) != y.get(p) and not p.endswith(LEFT_OUT) and os.path.splitext(os.path.basename(p))[0] not in random:
            bad.append(("only in the first: " if p not in y else "only in the second: " if p not in x else "different: ") + p)
    print(f"  {what}: {len(x)} and {len(y)} files, {len(bad)} differences")
    for l in bad[:12]:
        print("    " + l)
    return len(bad)


def checkout(w):
    if not os.path.exists(w):
        subprocess.run(["git", "-C", clone, "worktree", "prune"])
        git(clone, "worktree", "add", "--detach", w, "HEAD")
    # not another version than the donor's
    git(w, "checkout", "-q", "--detach", subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())


def check(b):
    """Compares taking over in `b` with a real build there. How much is wrong, and what was said."""
    checkout(b)
    if edit := os.environ.get("EDIT"):
        if edit != "-":
            with open(b + "/" + edit, "a") as f:
                f.write("// one more line\n")
        git(b, "-c", "user.name=Someone", "-c", "user.email=someone@example.com", "commit", "-q", "--allow-empty", "-am", "One more line")
    print(f"  in {b}:")
    wrong = 0
    saved = work + "/truth-" + (b + (edit or "")).replace("/", "_") + ".json"
    known = json.load(open(saved)) if os.environ.get("KEEP_TRUTH") and os.path.exists(saved) else None
    before = keys(b)
    # of another form, or made with other keys
    if not isinstance(known, dict) or known["keys"] != ids(before): known = None

    git(b, "clean", "-xdfq")
    if known: plant(b, before)
    c, said, notes, t = build(b, "explain")
    print(f"  adopted: exit {c}, {t:.2f} s", *notes, sep="\n    ")
    if not any("took over" in n for n in notes):
        print("  WRONG: nothing was taken over")
        return 1, notes
    mine, left, made = tree(b, timeless), tree(b), keys(b)
    code_again, t_again, compiled = compiled_again(b, work + "/after")
    print(f"  dotnet again: exit {code_again}, {t_again:.2f} s, {compiled} compilations")
    wrong += compiled + (code_again != c)
    wrong += differ(left, tree(b), "before and after dotnet again")
    for p, forms in private(made).items():
        # nobody else has them
        others = [a, work + "/cache", *glob.glob(glob.escape(work) + "/truth-*")]
        if subprocess.run(["grep", "-rlF", "-f", "-", *others], input="\n".join(forms).encode(), capture_output=True).stdout:
            wrong += 1
            print(f"  WRONG: {p} is somewhere else too")
    if made: print(f"  {len(made) // 2} keys")

    if known:
        code, text, t_real, truth = (known[x] for x in ("code", "text", "time", "files"))
    else:
        git(b, "clean", "-xdfq")
        plant(b, made)
        code, text, _, t_real = build(b, "off")
        truth = tree(b, timeless)
        json.dump({"code": code, "text": text, "time": t_real, "files": truth, "keys": ids(made)}, open(saved, "w"))
    print(f"  dotnet: exit {code}, {t_real:.2f} s, so that this was {t_real / t:.1f} times as fast")
    wrong += differ(truth, mine, "after dotnet, and after taking over")
    if c != code:
        wrong += 1
        print("  exit codes differ")
    if lines(said) != lines(text):
        wrong += 1
        x, y = lines(text), lines(said)
        lines_x, lines_y = set(x), set(y)
        print("  text differs:", *[l for l in x if l not in lines_y][:5], "--", *[l for l in y if l not in lines_x][:5], sep="\n    ")
    print("  RIGHT" if wrong == 0 else f"  WRONG: {wrong}")
    return wrong, notes


if not os.environ.get("KEEP_DONOR"):
    subprocess.run(["rm", "-rf", work + "/cache"])
    checkout(a)
    git(a, "clean", "-xdfq")
    c, said, notes, t = build(a, "explain")
    print(f"  donor: exit {c}, {t:.2f} s", *notes, *([l for l in said.splitlines() if "error" in l][:5] if c else []), sep="\n    ")
wrong, notes = check(b)
if any("not yet seen" in n for n in notes):
    # now they have been
    more, _ = check(work + "/further/third.place")
    wrong += more
sys.exit(wrong != 0)
