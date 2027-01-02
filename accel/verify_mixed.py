#!/usr/bin/env python3
"""Compares the stand-in with the real `dotnet` where `build`, `test` and `run` take turns in one checkout.

    accel/verify_mixed.py FOLDER WORK [mtp|vstest] [NAME ...]

FOLDER holds the stand-in (accel/build.sh). WORK holds a small repository: a library, two projects with
tests, and a program. In one worktree of it every command is recorded, which puts its build on the shelf. Then each
sequence of commands and changes below is gone through in a worktree of its own, first with the real `dotnet` and then with
the stand-in at the same path. After every command the files, the text and the exit code have to be the same, and the
stand-in has to have done it in the way that the sequence says. SDK chooses the version (11.0.101), and WORKERS (4) how
many sequences run at the same time. What the real one did is kept in WORK for the next time, as long as nothing that it
depends on has changed: the sequence, the projects, the runner and the SDK. The rest of WORK is made anew.
"""
import collections, concurrent.futures, glob, hashlib, json, os, pickle, re, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
tool, work = map(os.path.abspath, sys.argv[1:3])
names = sys.argv[3:]
runner = names.pop(0) if names and names[0] in ("mtp", "vstest") else "mtp"
sdk = os.environ.get("SDK", "11.0.101")
# the projects are those of verify_test.py
source = open(here + "/verify_test.py").read()
source = source[source.index("SEE = "):source.index("TALK = ")] + source[source.index("CALC = "):source.index("def screen")]
exec(source)
LEFT_OUT = (".AssemblyReference.cache", ".dswa.cache.json", ".GenerateResource.cache")
env = dict(os.environ, PATH=tool + ":" + os.environ["PATH"], XDG_CACHE_HOME=work + "/cache", NuGetAudit="false")
for v in ("CI", "TF_BUILD", "GITHUB_ACTIONS", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "AI_AGENT"):
    env.pop(v, None)

repo = work + "/repo"
new = f"net{sdk.split('.')[0]}.0"
both = "net8.0;net10.0" if sdk.startswith("10") else "net10.0;net11.0"
APP = 'System.Console.WriteLine("sum " + new Lib.Calc().Add(1, 2) + " " + string.Join("|", args));\nSystem.IO.File.AppendAllText(System.AppContext.BaseDirectory + "/wrote.log", "x");\n'


def put(at, path, text):
    os.makedirs(os.path.dirname(f"{at}/{path}") or at, exist_ok=True)
    with open(f"{at}/{path}", "w") as f:
        f.write(text)


def git(at, *what):
    dated = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    subprocess.run(["git", "-C", at, "-c", "user.name=Someone", "-c", "user.email=someone@example.com", *what], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dated)


def make():
    for d in ("repo", "one", "s", "cache"):
        shutil.rmtree(f"{work}/{d}", ignore_errors=True)
    versions = {"sdk": {"version": sdk, "rollForward": "disable"}}
    if runner == "mtp":
        versions["test"] = {"runner": "Microsoft.Testing.Platform"}
        put(repo, "a/A.csproj", proj(new, [("xunit.v3", "4.0.4")], "<OutputType>Exe</OutputType>"))
        put(repo, "b/B.csproj", proj(both, [("MSTest", "4.5.3")], "<OutputType>Exe</OutputType><EnableMSTestRunner>true</EnableMSTestRunner>"))
    else:
        kit = ("Microsoft.NET.Test.Sdk", "18.13.0")
        put(repo, "a/A.csproj", proj(new, [kit, ("xunit", "2.9.3"), ("xunit.runner.visualstudio", "3.1.5"), ("coverlet.collector", "10.1.1")]))
        put(repo, "b/B.csproj", proj(both, [kit, ("MSTest.TestAdapter", "4.5.3"), ("MSTest.TestFramework", "4.5.3")]))
    put(repo, "global.json", json.dumps(versions))
    put(repo, ".gitignore", "bin/\nobj/\n")
    put(repo, "lib/Lib.csproj", proj("netstandard2.0", [], "<LangVersion>latest</LangVersion><ImplicitUsings>disable</ImplicitUsings>"))
    put(repo, "lib/Calc.cs", CALC)
    put(repo, "a/T.cs", XUNIT.replace("USING", "using Xunit.Abstractions;" if runner == "vstest" else ""))
    put(repo, "b/T.cs", MSTEST)
    put(repo, "app/App.csproj", proj(new, [], "<OutputType>Exe</OutputType>").replace("</ItemGroup>", '<ProjectReference Include="../lib/Lib.csproj" /></ItemGroup>'))
    put(repo, "app/Program.cs", APP)
    put(repo, "All.slnx", "<Solution>" + "".join(f'<Project Path="{p}" />' for p in ("a/A.csproj", "app/App.csproj", "b/B.csproj", "lib/Lib.csproj")) + "</Solution>")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "One")


def add(path, text):
    def change(at):
        with open(f"{at}/{path}", "a") as f:
            f.write(text)
    return change


def commit(at):
    git(at, "add", "-A")
    git(at, "commit", "-q", "--allow-empty", "-m", "More")


def away(*paths):
    return lambda at: [shutil.rmtree(f"{at}/{p}", ignore_errors=True) for p in paths]


def spoil(path):
    """Something else in a file that was built, and later."""
    def change(at):
        for f in glob.glob(f"{glob.escape(at)}/{path}"):
            with open(f, "ab") as o:
                o.write(b"spoilt")
    return change


solution, project = (["--solution", "All.slnx"], ["--project", "a/A.csproj"]) if runner == "mtp" else (["All.slnx"], ["a/A.csproj"])
B, T, R = ["build", "All.slnx"], ["test", *solution], ["run", "--project", "app", "--", "x"]
BA, BL, TA = ["build", "a/A.csproj"], ["build", "lib/Lib.csproj"], ["test", *project]
BC, TC = [*B, "-c", "Release"], [*T, "-c", "Release"]
RESTORE = ["restore", "All.slnx"]
BE, V = [*B, "-clp:ErrorsOnly", "-nodeReuse:false"], "-p:Version=9.8.6"
ALONE = [*B, "-p:UseSharedCompilation=false", "-nodeReuse:false"]
# tests of what is there, for which VSTest is always left to the real one
N, NA = [*T, "--no-build"], [*TA, "--no-build"]
edit, comment = add("lib/Calc.cs", "public class More { }\n"), add("a/T.cs", "// more\n")
fresh = lambda at: put(at, "lib/New.cs", "namespace Lib; public class New { }\n")
warn, wrong, mend = add("lib/Calc.cs", "#warning oh\n"), add("lib/Calc.cs", "nowhere\n"), lambda at: (git(at, "checkout", "-q", "lib/Calc.cs"), comment_lib(at))
comment_lib = add("lib/Calc.cs", "// mended\n")
back = lambda at: git(at, "checkout", "-q", "lib/Calc.cs")
setting = lambda at: put(at, "Directory.Build.props", "<Project><PropertyGroup><Product>Other</Product></PropertyGroup></Project>")

# Commands and changes in turn. After each command comes how the stand-in has to do it: it took over a build, it replayed
# one, it recorded one; or anything at all.
took, again, noted, any_way = "took over", "replayed", "recorded", ""
there = again if runner == "mtp" else any_way
sequences = {
    "build, test, run": [B, took, T, took, R, took, B, again, T, again, R, again],
    "test, build": [T, took, B, took, T, again],
    "run, test, build": [R, took, T, took if runner == "mtp" else any_way, B, any_way],
    "edit between": [B, took, edit, T, took, B, again],
    "edit before both": [edit, B, took, T, took, R, took],
    "edits": [B, took, edit, B, again, T, took, comment, T, again, B, again, T, again],
    "new source": [B, took, fresh, B, again, T, took, R, took],
    "new source between": [B, took, fresh, T, took, B, again],
    "new source, started before": [T, took, fresh, T, again, R, took, comment, R, again],
    "commit": [B, took, commit, B, took, T, took, R, took],
    "commit between": [B, took, commit, T, any_way, B, any_way],
    "commit after all": [B, took, T, took, R, took, commit, B, took, T, took, R, took, T, again],
    "commit an edit": [T, took, edit, T, again, commit, T, took, B, took],
    "commits": [B, took, T, took, commit, B, took, commit, T, took, comment, commit, B, took, T, took],
    "error": [wrong, B, took, T, any_way, mend, T, any_way, B, any_way],
    "error between": [B, took, wrong, T, any_way, mend, T, any_way, B, any_way],
    "error in a part": [B, took, spoil("app/bin/Debug/*/Lib.dll"), wrong, B, again, back, B, again, R, took],
    "error and back": [B, took, edit, T, took, wrong, B, again, back, comment_lib, B, again, T, again],
    "source gone between": [B, took, fresh, T, took, B, again, lambda at: os.remove(at + "/lib/New.cs"), B, again, T, again],
    "warning": [B, took, warn, B, again, T, took, T, again, R, took],
    "warning between": [B, took, warn, T, took, B, again],
    "one project first": [BA, any_way, T, any_way, TA, any_way, B, any_way],
    "a library first": [BL, any_way, T, any_way, R, any_way, B, any_way],
    "release": [BC, any_way, T, any_way, TC, any_way, B, any_way],
    "restored": [RESTORE, any_way, T, took, B, took],
    "restored, run": [RESTORE, any_way, R, took, B, took],
    "no output": [B, took, away("a/bin", "lib/bin", "app/bin"), T, any_way, R, any_way, B, any_way],
    "nothing left": [B, took, away("lib/obj", "lib/bin"), T, any_way, B, any_way],
    "spoilt copy": [B, took, spoil("a/bin/Debug/*/Lib.dll"), T, took, B, any_way],
    "spoilt assembly": [B, took, spoil("lib/obj/Debug/*/Lib.dll"), T, any_way, B, any_way],
    "another setting": [B, took, setting, B, noted, T, any_way, R, any_way],
    "other properties": [[*B, "-p:Version=9.8.7"], noted, T, any_way, B, any_way],
    "one framework": [B, took, [*TA, "-f", new], any_way, T, took],
    "how it is done": [B, took, [*B, "-nodeReuse:false", "-m:2"], again, [*B, "-v", "q", "-clp:NoSummary"], again, edit, [*B, "-nr:false", "-tl:off", "-m"], again, [*B, "--verbosity", "quiet", "--nologo"], again],
    "only errors": [B, took, BE, again, warn, BE, again, BE, again, wrong, BE, again, B, again],
    "quiet, then not": [[*B, V, "-v", "q"], noted, [*B, V], again, warn, [*B, V, "-clp:ErrorsOnly"], again, [*B, V], again],
    "no server": [ALONE, noted, ALONE, again, edit, ALONE, again, warn, ALONE, again, wrong, ALONE, again, mend, B, took, ALONE, any_way],
    "not built": [B, took, N, there, edit, N, there, NA, there, T, took, N, there, fresh, N, there],
    "one project, not built": [BA, any_way, NA, there, [*NA, "-f", new], there, ["build", "a", "-c", "Release", "-v", "q"], any_way, [*NA, "-c", "Release"], there],
    "not built, and not there": [B, took, away("a/bin"), NA, any_way, setting, N, any_way],
    "how tests are built": [B, took, [*T, "-nodeReuse:false", "-m:2"] if runner == "vstest" else T, took, edit, [*T, "-nodeReuse:false", "-m:2"] if runner == "vstest" else T, again],
    "not restored again": [B, took, [*T, "--no-restore"], any_way, T, took],
}


def tidied(text, at):
    text = re.sub(r"Time Elapsed .*", "", text.replace(at, "ROOT"))
    # two projects at once break each other's lines
    # one of them does not even end its own
    text = re.sub(r"(ms|pattern\.)(?=[A-Z])|(\))(?=Passed!|Failed!)", r"\1\2\n", text)
    text = re.sub(r"\d+(\.\d+)?m?s( \d+ms)?\b|< 1 ms|\d+(\.\d+)? (ms|s|sec|min|m)\b|\d\d:\d\d:\d\d(\.\d+)?", "TIME", text)
    return collections.Counter(w for l in text.splitlines() if not l.startswith(("MSBuild server unavailable", "accel: ")) for w in l.split())


def call(at, command, mode):
    r = subprocess.run(["dotnet", *command], cwd=at, env=dict(env, BLOOD_DOTNET=mode), text=True, capture_output=True, stdin=subprocess.DEVNULL)
    notes = [l[7:] for l in r.stderr.splitlines() if l.startswith("accel: ")]
    return r.returncode, r.stdout, r.stderr, files(at), notes


def files(at):
    all = {}
    for d, ds, fs in os.walk(at):
        if d == at:
            ds[:] = [x for x in ds if x != ".git"]
        for f in fs:
            p = os.path.relpath(f"{d}/{f}", at)
            if f != ".git" and not p.endswith(LEFT_OUT) and "TestResults" not in p:
                all[p] = hashlib.sha256(open(f"{d}/{f}", "rb").read()).hexdigest() + oct(os.stat(f"{d}/{f}").st_mode)
    return all


def go(at, steps, mode):
    git(at, "reset", "-q", "--hard", head)
    git(at, "clean", "-xdfq")
    all = []
    for s in steps:
        if isinstance(s, list):
            all.append(call(at, s, mode))
        elif callable(s):
            s(at)
    return all


def stamps(at):
    return {p: os.stat(p).st_mtime_ns for p in glob.glob(glob.escape(at) + "/**/obj/**/*.dll", recursive=True) if "/ref/" not in p and "/refint/" not in p}


def made_of(name):
    """The parts of this file that say what the real one is given, and what is kept of it."""
    own = open(__file__).read()
    return [own[own.index(a):own.index(b)] for a, b in (("LEFT_OUT =", "# Commands and" + " changes"), ("def call(", "def stamps("))] + [next(l for l in own.splitlines() if l.startswith(f'    "{name}": '))]


def real(name, at, steps):
    """What the real one does, from the last time if it is known."""
    kept = f"{work}/real/{re.sub('[^a-z]+', '-', name)}"
    of = hashlib.sha256("\0".join([at, runner, sdk, head, source, *made_of(name)]).encode()).hexdigest()
    try:
        with open(kept, "rb") as f:
            was, all = pickle.load(f)
        if was == of:
            return all
    except (OSError, EOFError, pickle.UnpicklingError):
        pass
    all = go(at, steps, "off")
    os.makedirs(os.path.dirname(kept), exist_ok=True)
    with open(kept, "wb") as f:
        pickle.dump((of, all), f)
    return all


def check(name):
    steps = sequences[name]
    at = f"{work}/s/{re.sub('[^a-z]+', '-', name)}"
    git(repo, "worktree", "add", "--detach", at, head)
    truth, mine = real(name, at, steps), go(at, steps, "explain")
    ways = [s for s in steps if isinstance(s, str)]
    commands = [s for s in steps if isinstance(s, list)]
    out, bad, failed, others, asked = [], 0, False, False, []
    for k, (command, way, a, b) in enumerate(zip(commands, ways, truth, mine)):
        differ = []
        failed = failed or bool(a[0]) and command[0] != "run"
        # everything has been built again by then
        ends = k + 1 == len(commands) and command == B and not a[0]
        if a[0] != b[0]:
            differ.append(f"exit {a[0]} and {b[0]}")
        for what, x, y in (("text", a[1], b[1]), ("errors", a[2], b[2])):
            x, y = tidied(x, at), tidied(y, at)
            if x != y:
                differ.append(f"{what}: - {' '.join((x - y).elements())[:300]} + {' '.join((y - x).elements())[:300]}")
        for p in sorted(a[3].keys() | b[3].keys()):
            # after an error MSBuild does not get to the projects that depend on it, and the order of what it lists is that of history
            if failed and (p not in a[3] and not ends or p.endswith(".FileListAbsolute.txt")):
                continue
            # the real one goes by times, and keeps an assembly that something else wrote into; we make it again
            if name == "spoilt assembly" and k and p.endswith("/Lib.dll") and b[3].get(p) == truth[0][3].get(p):
                continue
            if a[3].get(p) != b[3].get(p):
                differ.append(("only dotnet: " if p not in b[3] else "only ours: " if p not in a[3] else "different: ") + p)
        how = next((w for n in b[4] for w, m in ((took, "took over"), (again, "replayed"), (noted, "recording")) if n.startswith(m)), "left")
        if way and how != way:
            differ.append(f"done in another way: {how}")
        # How programs are started is known from the other worktree, except by the runner that we do not know. Another
        # sequence may have put a build on the shelf that fits as well, and not have started anything yet
        others = others or any(n.startswith("took over the build in ") and not n.startswith(f"took over the build in {donor} ") for n in b[4])
        # A plan of `build` has not started tests before, so the first time without a build we look on
        first = "--no-build" in command and command not in asked
        asked.append(command)
        if way in (took, again) and not others and not (first and any(n.startswith("looking on") for n in b[4])) and (command[0] == "run" or command[0] == "test" and runner == "mtp") and not any(n.startswith(("starting ", "running the tests")) for n in b[4]):
            differ.append("the real one was asked how to start it")
        bad += bool(differ)
        said = next((n for n in b[4] if n.startswith(("took over", "recording", "left", "replayed"))), "").replace(at, "ROOT").replace(work, "")
        out += [f"    {'BAD' if differ else 'ok '} {' '.join(command)}: {how}; {said[:300]}", *("        " + d for d in differ[:8])]
    # And the real one makes nothing else of it. Where all was replayed or taken over it finds nothing to do either. A
    # recording compiles everything, and so does whoever finds it gone: what depends on it is then older, but the same.
    # And a source that is only touched we do not compile.
    if not truth[-1][0]:
        before, had = stamps(at), files(at)
        call(at, commands[-1], "off")
        n = sum(before.get(p) != t for p, t in stamps(at).items())
        now = files(at)
        other = [p for p in had.keys() | now.keys() if had.get(p) != now.get(p) and os.path.basename(p) != "wrote.log"]
        if n and any_way not in ways and back not in steps or other:
            bad += 1
            out.append(f"    BAD dotnet compiled {n} projects again, and made {other[:5]} different")
        elif n:
            out.append(f"    ok  dotnet compiled {n} projects again, and they came out the same")
    print(f"{'WRONG' if bad else 'RIGHT'} {name}", *out, sep="\n", flush=True)
    return bad


make()
head = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
donor = work + "/one"
git(repo, "worktree", "add", "--detach", donor, head)
for command in (B, T, R, RESTORE):
    git(donor, "clean", "-xdfq")
    code, _, _, _, notes = call(donor, command, "explain")
    if code or command is not RESTORE and not any("put on the shelf" in n for n in notes):
        sys.exit(f"{command}: exit {code}, {notes}")
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("WORKERS", "4"))) as pool:
    results = list(pool.map(check, names or sequences))
print("RIGHT" if not sum(results) else f"WRONG: {sum(results)}")
sys.exit(sum(results) > 0)
