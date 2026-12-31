"""Adds, renames and removes sources in small projects where that means more than one more file to compile.

    accel/verify_sources.py FOLDER WORK [NAME ...]

FOLDER holds the stand-in (accel/build.sh). In WORK a repository is made for each case. It is built and changed twice from
the same start, once by the real `dotnet` and once by the stand-in, at the same path. All files have to be the same after
every build, but for three of MSBuild's caches that hold the times of files, and so have the exit code and the errors.
Then the real `dotnet` must find nothing to compile. `replays` says whether the stand-in should manage without a recording:
when it does although it should not, that is a fault even if the files are the same.

With TAKEN=1 another checkout is built first, by the stand-in, and the one that is compared is a worktree of it which has
the first change from the start: then the build has to be taken over. SDK, TFM and WORKERS can be set as well.
"""
import concurrent.futures, glob, hashlib, os, re, shutil, subprocess, sys, time

tool, work, only = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
LEFT_OUT = (".AssemblyReference.cache", ".dswa.cache.json", ".GenerateResource.cache")
# static web assets hold the times of the files that the build itself compresses
DATES = re.compile(rb'\w{3}, \d\d \w{3} \d{4} \d\d:\d\d:\d\d GMT|"LastWriteTime": ?"[^"]*"')
TAKEN = os.environ.get("TAKEN")
SDK = os.environ.get("SDK", "10.0.405")
TFM = os.environ.get("TFM", "net10.0")
base = {k: v for k, v in os.environ.items() if k != "BLOOD_DOTNET"} | {"NuGetAudit": "false"}


def project(body="", sdk="Microsoft.NET.Sdk", extra=""):
    return f'<Project Sdk="{sdk}">\n  <PropertyGroup><TargetFramework>{TFM}</TargetFramework>{extra}</PropertyGroup>\n  {body}\n</Project>\n'


def code(name, body=""): return "public class %s { %s }\n" % (name, body)


RESX = '<?xml version="1.0" encoding="utf-8"?><root><resheader name="resmimetype"><value>text/microsoft-resx</value></resheader><resheader name="version"><value>2.0</value></resheader><resheader name="reader"><value>System.Resources.ResXResourceReader, System.Windows.Forms</value></resheader><resheader name="writer"><value>System.Resources.ResXResourceWriter, System.Windows.Forms</value></resheader><data name="Hi"><value>Hello</value></data></root>'
UNUSED = "[*.cs]\ndotnet_diagnostic.CS0169.severity = error\n"
plain = {"P/P.csproj": project(), "P/A.cs": code("A"), "P/m/B.cs": code("B")}
# name: (whether each change can be replayed, the files at the start, the changes); a change is a list of files to write, or
# with None to remove, or with a text after "<" to move
cases = {
    "new": (True, plain, [{"P/N.cs": code("N")}]),
    "first in the list": (True, plain, [{"P/0.cs": code("N")}]),
    "several": (True, plain, [{"P/N.cs": code("N"), "P/m/a.cs": code("O"), "P/m/C_.cs": code("Q"), "P/m/Ca.cs": code("R"), "P/m-1/x.cs": code("S"), "P/m.x/x.cs": code("T")}]),
    "deep folder": (True, plain, [{"P/x/y/z/N.cs": code("N")}, {"P/x/y/z/N.cs": code("N", "int i;")}, {"P/x/y/z/N.cs": None}, {"P/x/y/z/N.cs": code("N")}]),
    "removed": (True, plain, [{"P/m/B.cs": None}]),
    "all removed": (False, dict(plain, **{"P/P.csproj": project(extra="<ImplicitUsings>disable</ImplicitUsings>")}), [{"P/A.cs": None, "P/m/B.cs": None}, {"P/A.cs": code("A")}]),
    "renamed": (True, plain, [{"P/m/B.cs": "<P/m/C.cs"}, {"P/m/C.cs": "<P/other/B.cs"}, {"P/other/B.cs": "<P/m/B.cs"}]),
    "with an edit": (True, plain, [{"P/N.cs": code("N"), "P/A.cs": code("A", "N n;")}, {"P/N.cs": None, "P/A.cs": code("A")}]),
    "an error": (True, plain, [{"P/N.cs": "public class N { nowhere x; }\n"}, {"P/N.cs": code("N")}]),
    "missing": (True, plain, [{"P/A.cs": code("A", "B b;")}, {"P/m/B.cs": None}, {"P/m/B.cs": code("B")}]),
    "empty": (True, plain, [{"P/N.cs": ""}]),
    "another class of the name": (True, plain, [{"P/m/A.cs": code("A")}, {"P/m/A.cs": None}]),
    "note": (True, plain, [{"P/N.txt": "x", "P/N.cs": code("N")}]),
    "resources too": (False, plain, [{"P/N.resx": RESX, "P/N.cs": code("N")}]),
    "beside resources": (False, dict(plain, **{"P/N.resx": RESX}), [{"P/N.cs": "namespace Q;\n" + code("N")}]),
    "taken from resources": (False, dict(plain, **{"P/N.resx": RESX, "P/N.cs": "namespace Q;\n" + code("N")}), [{"P/N.cs": None}]),
    "removed pattern": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="T/**" /></ItemGroup>')}), [{"P/T/N.cs": "nonsense"}]),
    "beside a removed pattern": (True, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="T/**" /></ItemGroup>')}), [{"P/U/N.cs": code("N")}]),
    "removed by name": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="n.cs" /></ItemGroup>')}), [{"P/n.cs": "nonsense"}]),
    "removed by a property": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="$(Where)/**" /></ItemGroup>', extra="<Where>T</Where>")}), [{"P/T/N.cs": "nonsense"}]),
    "removed above": (False, dict(plain, **{"Directory.Build.targets": '<Project><ItemGroup><Compile Remove="**/*.skip.cs" /></ItemGroup></Project>'}), [{"P/N.skip.cs": "nonsense"}]),
    "left out": (False, dict(plain, **{"Directory.Build.props": "<Project><PropertyGroup><DefaultItemExcludes>$(DefaultItemExcludes);T/**</DefaultItemExcludes></PropertyGroup></Project>"}), [{"P/T/N.cs": "nonsense"}]),
    "embedded pattern": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><EmbeddedResource Include="T/**" /></ItemGroup>')}), [{"P/T/N.cs": code("N")}]),
    "copied pattern": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Update="T/**" CopyToOutputDirectory="Always" /></ItemGroup>')}), [{"P/T/N.cs": code("N")}]),
    "another project's pattern": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><ProjectReference Include="../Q/Q.csproj" /></ItemGroup>'), "Q/Q.csproj": project('<ItemGroup><Compile Include="../P/m/*.cs" LinkBase="x" /></ItemGroup>'), "Q/Z.cs": code("Z")}), [{"P/m/N.cs": code("N")}]),
    "not theirs": (True, dict(plain, **{"P/P.csproj": project('<ItemGroup><ProjectReference Include="../Q/Q.csproj" /></ItemGroup>'), "Q/Q.csproj": project('<ItemGroup><Compile Include="../S/*.cs" /></ItemGroup>'), "Q/Z.cs": code("Z"), "S/S.cs": code("S")}), [{"P/m/N.cs": code("N")}, {"Q/N.cs": code("M")}]),
    "shared folder": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Include="../S/*.cs" /></ItemGroup>'), "S/S.cs": code("S")}), [{"S/N.cs": code("N")}, {"S/S.cs": None}]),
    "one by one": (False, {"P/P.csproj": project('<ItemGroup><Compile Include="A.cs;m/B.cs" /></ItemGroup>', extra="<EnableDefaultCompileItems>false</EnableDefaultCompileItems>"), "P/A.cs": code("A"), "P/m/B.cs": code("B")}, [{"P/N.cs": "nonsense"}]),
    "own pattern": (False, {"P/P.csproj": project('<ItemGroup><Compile Include="**/*.cs" Exclude="obj/**;bin/**;T/**" /></ItemGroup>', extra="<EnableDefaultCompileItems>false</EnableDefaultCompileItems>"), "P/A.cs": code("A"), "P/m/B.cs": code("B")}, [{"P/T/N.cs": "nonsense"}]),
    "no defaults above": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Include="$(Mine)" /></ItemGroup>'), "Directory.Build.props": "<Project><PropertyGroup><EnableDefaultItems>false</EnableDefaultItems><Mine>A.cs;m/B.cs</Mine></PropertyGroup></Project>"}), [{"P/N.cs": "nonsense"}]),
    "settings in the folder": (False, dict(plain, **{"P/T/.editorconfig": UNUSED}), [{"P/T/N.cs": code("N", "private int unused;")}]),
    "settings come too": (False, plain, [{"P/T/.editorconfig": UNUSED, "P/T/N.cs": code("N", "private int unused;")}]),
    "settings not used any more": (False, dict(plain, **{"P/T/.editorconfig": UNUSED, "P/T/N.cs": code("N")}), [{"P/T/N.cs": None}]),
    "settings further up": (True, dict(plain, **{"P/.editorconfig": UNUSED}), [{"P/T/N.cs": code("N", "private int unused;")}, {"P/T/N.cs": code("N")}]),
    "ignored by git": (False, dict(plain, **{".gitignore": "bin/\nobj/\n*.g.cs\n", "P/P.csproj": project(extra="<EmbedUntrackedSources>true</EmbedUntrackedSources><DebugType>embedded</DebugType>")}), [{"P/N.g.cs": code("N")}]),
    "ignored settings come": (False, dict(plain, **{"P/P.csproj": project(extra="<EmbedUntrackedSources>true</EmbedUntrackedSources>")}), [{"P/T/.gitignore": "*.cs\n", "P/T/N.cs": code("N")}]),
    "hidden folder": (True, plain, [{"P/.h/N.cs": "nonsense"}, {"P/N.cs": code("N")}]),
    "web root": (False, {"P/P.csproj": project(sdk="Microsoft.NET.Sdk.Web"), "P/A.cs": "System.Console.WriteLine(1);\n", "P/wwwroot/a.txt": "a"}, [{"P/wwwroot/N.cs": "nonsense"}]),
    "web": (True, {"P/P.csproj": project(sdk="Microsoft.NET.Sdk.Web"), "P/A.cs": "System.Console.WriteLine(1);\n", "P/wwwroot/a.txt": "a"}, [{"P/m/N.cs": code("N")}, {"P/m/N.cs": None}]),
    "publish folder": (False, plain, [{"P/publish/N.cs": code("N")}]),
    "nested output": (False, dict(plain, **{"P/P.csproj": project(extra="<OutputPath>out/</OutputPath>")}), [{"P/out/N.cs": "nonsense"}]),
    "nested output, not ignored": (False, dict(plain, **{".gitignore": "bin/\nobj/\n", "P/P.csproj": project(extra="<OutputPath>out/</OutputPath>")}), [{"P/out/N.cs": "nonsense"}]),
    # since SDK 10
    "to be published to": (SDK.startswith("9."), dict(plain, **{"P/P.csproj": project(extra="<PublishDir>ready/</PublishDir>")}), [{"P/ready/N.cs": "nonsense"}]),
    "left out by an option": (False, dict(plain, **{"Directory.Build.rsp": "-p:DefaultItemExcludes=T/**\n"}), [{"P/T/N.cs": "nonsense"}]),
    # then nothing leaves out `obj` either
    "beside what an option leaves out": (False, dict(plain, **{"Directory.Build.rsp": "-p:DefaultItemExcludes=T/**\n"}), [{"P/U/N.cs": code("N")}]),
    "generated files": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="$(CompilerGeneratedFilesOutputPath)/**/*.cs" /></ItemGroup>', extra="<EmitCompilerGeneratedFiles>true</EmitCompilerGeneratedFiles><CompilerGeneratedFilesOutputPath>Gen</CompilerGeneratedFilesOutputPath>")}), [{"P/Gen/N.cs": "nonsense"}]),
    "output of its own": (True, dict(plain, **{"P/P.csproj": project(extra="<OutputPath>out/</OutputPath>")}), [{"P/N.cs": code("N")}]),
    "a project inside": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><Compile Remove="In/**" /><ProjectReference Include="In/In.csproj" /></ItemGroup>'), "P/In/In.csproj": project(), "P/In/Z.cs": code("Z")}), [{"P/In/N.cs": code("N")}]),
    "two frameworks": (True, dict(plain, **{"P/P.csproj": project().replace(f"<TargetFramework>{TFM}</TargetFramework>", f"<TargetFrameworks>{TFM};netstandard2.0</TargetFrameworks>")}), [{"P/N.cs": code("N")}, {"P/A.cs": None}]),
    "one framework only": (False, dict(plain, **{"P/P.csproj": project("<ItemGroup Condition=\"'$(TargetFramework)' == 'netstandard2.0'\"><Compile Remove=\"**/*.net.cs\" /></ItemGroup>").replace(f"<TargetFramework>{TFM}</TargetFramework>", f"<TargetFrameworks>{TFM};netstandard2.0</TargetFrameworks>")}), [{"P/N.net.cs": code("N", "System.Index i;")}]),
    "strange name": (False, plain, [{"P/N;1.cs": code("N")}]),
    "space": (False, plain, [{"P/N 1.cs": code("N")}]),
    "percent": (False, plain, [{"P/N%41.cs": code("N")}]),
    "capital ending": (False, plain, [{"P/N.CS": code("N")}]),
    "same but for capitals": (False, plain, [{"P/a.cs": code("N")}]),
    "a reference comes": (True, dict(plain, **{"P/P.csproj": project('<ItemGroup><ProjectReference Include="../Q/Q.csproj" /></ItemGroup>'), "Q/Q.csproj": project(), "Q/Z.cs": code("Z")}), [{"P/N.cs": code("N", "int i;")}]),
    "first use of a reference": (False, dict(plain, **{"P/P.csproj": project('<ItemGroup><ProjectReference Include="../Q/Q.csproj" /></ItemGroup>'), "Q/Q.csproj": project(), "Q/Z.cs": code("Z")}), [{"P/N.cs": code("N", "public Z z;")}]),
    "new project": (False, plain, [{"P/N/N.csproj": project(), "P/N/N.cs": code("N")}]),
    "used by others": (True, dict(plain, **{"P/P.csproj": project('<ItemGroup><ProjectReference Include="../Q/Q.csproj" /></ItemGroup>'), "P/A.cs": code("A", "Z z;"), "Q/Q.csproj": project(), "Q/Z.cs": code("Z")}), [{"Q/N.cs": code("N"), "P/A.cs": code("A", "Z z; N n;")}, {"Q/N.cs": None, "P/A.cs": code("A", "Z z;")}]),
    **{f"killed after {ms} ms": (True, plain, [{"kill": ms, "P/N.cs": code("N"), "P/m/B.cs": None}]) for ms in (2, 4, 7, 10, 13, 16, 19, 22, 26, 30, 45, 60, 80, 120)},
    "a target of its own": (False, dict(plain, **{"P/P.csproj": project('<Target Name="Mine" BeforeTargets="CoreCompile"><ItemGroup><Names Include="@(Compile)" /></ItemGroup><WriteLinesToFile File="$(IntermediateOutputPath)names.txt" Lines="@(Names)" Overwrite="true" /></Target>')}), [{"P/N.cs": code("N")}]),
}


def write(w, files):
    for f, text in files.items():
        if f == "kill": continue
        p = f"{w}/{f}"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if text is None or text.startswith("<P/") or text.startswith("<Q/"):
            if text is None: os.remove(p)
            else:
                os.makedirs(os.path.dirname(f"{w}/{text[1:]}"), exist_ok=True)
                os.rename(p, f"{w}/{text[1:]}")
            if not os.listdir(os.path.dirname(p)): os.rmdir(os.path.dirname(p))
        else: open(p, "w").write(text)


def tree(w):
    r = {}
    for d, ds, fs in os.walk(w):
        if ".git" in ds: ds.remove(".git")
        for f in fs:
            if f.endswith(LEFT_OUT): continue
            p = f"{d}/{f}"
            b = open(p, "rb").read()
            if "staticwebassets" in f: b = DATES.sub(b"", b)
            # its order depends on whether there was an error before
            if f.endswith(".FileListAbsolute.txt"): b = b"\n".join(sorted(b.splitlines()))
            r[p[len(w) + 1:]] = hashlib.sha1(b).hexdigest() + oct(os.stat(p).st_mode)
    return r


def build(w, ours, cache, *more, wait=0):
    e = dict(base, **({"PATH": tool + ":" + base["PATH"], "XDG_CACHE_HOME": cache, "BLOOD_DOTNET": "explain"} if ours else {}))
    p = subprocess.run(["dotnet", "build", "P/P.csproj", *more], cwd=w, env=e, capture_output=True, text=True)
    time.sleep(wait)
    return p.returncode, sorted({re.sub(r" \[.*", "", l.strip()) for l in p.stdout.splitlines() if ": error" in l or ": warning" in l}), tree(w), [l[7:].replace(w, "") for l in p.stderr.splitlines() if l.startswith("accel: ")]


def run(name):
    replays, files, changes = cases[name]
    # static web assets are not taken over
    if TAKEN and name == "web": replays = False
    w = f"{work}/{re.sub('[^a-z0-9]+', '-', name)}"
    cache = w + ".cache"
    results = []
    # the real one twice for the web, where it does not agree with itself about everything
    for ours in (False, False, True) if "Sdk.Web" in str(files) else (False, True):
        shutil.rmtree(w, ignore_errors=True)
        start = w + ".from" if TAKEN else w
        shutil.rmtree(start, ignore_errors=True)
        write(start, dict({".gitignore": "bin/\nobj/\nout/\n", "global.json": '{"sdk":{"version":"%s"}}' % SDK}, **files))
        for f in glob.glob(start + "/**", recursive=True): os.utime(f, (1.76e9, 1.76e9))
        for a in (["init", "-q"], ["add", "."], ["-c", "user.name=v", "-c", "user.email=v@localhost", "-c", "commit.gpgsign=false", "commit", "-qm", "one", "--date=2026-01-01T00:00:00Z"]):
            subprocess.run(["git", *a], cwd=start, check=True, env=dict(base, GIT_COMMITTER_DATE="2026-01-01T00:00:00Z"))
        mine = []
        if TAKEN:
            if ours: build(start, ours, cache)
            subprocess.run(["git", "worktree", "add", "-q", "--detach", w], cwd=start, check=True)
        else: mine.append(build(w, ours, cache))
        for c in changes:
            write(w, c)
            if ours and "kill" in c:
                q = subprocess.Popen(["dotnet", "build", "P/P.csproj"], cwd=w, env=dict(base, PATH=tool + ":" + base["PATH"], XDG_CACHE_HOME=cache), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(c["kill"] / 1000)
                q.kill()
                q.wait()
            # the compiler server may still be writing what the killed one had asked for
            mine.append(build(w, ours, cache, wait=1 if "kill" in c else 0))
        results.append(mine)
    bad, how = [], []
    differs = {p for a, b in zip(results[0], results[-2]) for p in a[2].keys() & b[2].keys() if a[2][p] != b[2][p]}
    # SDK 11 makes a key for each build, which ends up in the names of files
    named = [len(a[2].keys() - b[2].keys()) for a, b in zip(results[0], results[-2])] if len(results) == 3 else []
    results = results[-2:]
    for n, a, b in zip(named, *results):
        only_a, only_b = a[2].keys() - b[2].keys(), b[2].keys() - a[2].keys()
        if n and len(only_a) == len(only_b) == n:
            for p in only_a: del a[2][p]
            for p in only_b: del b[2][p]
    for r in results:
        for b in r: b[2].update({p: "" for p in differs & b[2].keys()})
    for k, (a, b) in enumerate(zip(*results)):
        # what was taken over is there although an error stopped MSBuild before it
        if TAKEN and a[0]: b[2].update({p: a[2].get(p) for p in b[2] if p not in a[2] or p.endswith(".FileListAbsolute.txt")}) or [b[2].pop(p) for p in [p for p in b[2] if b[2][p] is None]]
        if a[0] != b[0]: bad.append(f"build {k}: exit {a[0]} and {b[0]}")
        # MSBuild tells the warnings of a project that it compiles again, and so do we; only the errors have to be the same
        if [l for l in a[1] if ": error" in l] != [l for l in b[1] if ": error" in l]: bad.append(f"build {k}: other errors: {a[1][:2]} and {b[1][:2]}")
        bad += [f"build {k}: {p}" for p in sorted(a[2].keys() | b[2].keys()) if a[2].get(p) != b[2].get(p)][:4]
        note = next((n for n in b[3] if n.startswith(("replayed", "recording", "took over"))), "?")
        how.append(re.sub(r" in \d+ us.*", "", note)[:150])
        # after it was killed it may be recorded
        if (k or TAKEN) and replays and not note.startswith(("replayed", "took over")) and "kill" not in changes[k - (not TAKEN)]: bad.append(f"build {k}: could have been replayed: {note[:200]}")
    if not TAKEN: how = how[1:]
    if not replays and all(h.startswith(("replayed", "took over")) for h in how): bad.append("should have been recorded")
    code, _, after, _ = build(w, False, cache, "-v:d")
    after.update({p: "" for p in differs & after.keys()})
    left = results[1][-1][2]
    if any(named): after, left = ({p: h for p, h in r.items() if "/compressed/" not in p} for r in (after, left))
    if code == 0 and not how[-1].startswith("recording") and results[1][-1][0] == 0:
        bad += [f"dotnet then changed {p}" for p in sorted(after.keys() | left.keys()) if after.get(p) != left.get(p)][:4]
    if differs: how.append(f"(not compared: {', '.join(sorted(os.path.basename(p) for p in differs))})")
    return name, bad, how


names = [n for n in cases if not only or n in only]
shutil.rmtree(work, ignore_errors=True) if os.path.exists(work + "/.made-by-verify-sources") else None
os.makedirs(work)
open(work + "/.made-by-verify-sources", "w").close()
wrong = 0
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("WORKERS", "8"))) as pool:
    for name, bad, how in pool.map(run, names):
        wrong += bool(bad)
        print(f"  {'WRONG' if bad else 'RIGHT'} {name}: {'; '.join(how)}", *[f"\n      {b}" for b in bad], flush=True)
print("RIGHT" if not wrong else f"WRONG: {wrong}", "of", len(names))
sys.exit(bool(wrong))
