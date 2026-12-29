#!/usr/bin/env python3
"""Compares the stand-in's `dotnet test` with the real one.

    accel/verify_test.py <folder with the stand-in> [SDK version ...] [--only vstest|mtp|pipe|terminal] [-v]

Makes small solutions under ~/.cache/blood-verify-test, each twice, makes the same edits to both, and
tests one with the real `dotnet` and the other with the stand-in: with VSTest and with
Microsoft.Testing.Platform, on a pipe and on a terminal. Compared are what is printed (without times,
and in no order, as projects are tested at the same time), the exit code, what a test sees of its
arguments, folder and environment, and the files that are left.
Says how often the stand-in did the build itself (`own`), or left it all to the real command (`real`).
"""
import collections, concurrent.futures as cf, fcntl, hashlib, json, os, pty, re, shutil, struct, subprocess, sys, termios

args = [a for a in sys.argv[1:] if not a.startswith("-")]
only = None
if "--only" in sys.argv: only = sys.argv[sys.argv.index("--only") + 1]; args.remove(only)
shim = os.path.abspath(args[0]); versions = args[1:] or ["11.0.101", "10.0.405"]
real = next(p for p in (os.path.realpath(os.path.join(d, "dotnet")) for d in os.environ["PATH"].split(":")) if os.path.exists(os.path.join(os.path.dirname(p), "host")))
base = os.path.expanduser("~/.cache/blood-verify-test")

SEE = '''static class Seen { public static void Write(string who) { if (System.Environment.GetEnvironmentVariable("SEEN") is not { } to) return;
    System.IO.File.WriteAllLines(to + "." + who + "." + System.Environment.Version.Major, new[] { "folder " + System.Environment.CurrentDirectory, "arguments " + string.Join("|", System.Environment.GetCommandLineArgs()) }
        .Concat(System.Environment.GetEnvironmentVariables().Cast<System.Collections.DictionaryEntry>().Select(e => e.Key + "=" + e.Value).OrderBy(x => x, System.StringComparer.Ordinal))); } }
'''
FAIL = 'System.Environment.GetEnvironmentVariable("FAIL")'
XUNIT = 'using Xunit; USING namespace T;\npublic class Tests(ITestOutputHelper o) { [Fact] public void Adds() { Seen.Write("a"); o.WriteLine("said"); Assert.Equal(3, new Lib.Calc().Add(1, 2)); }\n [Theory][InlineData(1)][InlineData(2)] public void Many(int x) => Assert.True(x > 0);\n [Fact(Skip = "not now")] public void Skipped() { }\n [Fact] public void MayFail() => Assert.Null(' + FAIL + '); }\n' + SEE
MSTEST = 'using Microsoft.VisualStudio.TestTools.UnitTesting; namespace T;\n[TestClass] public class Tests { [TestMethod] public void Adds() { Seen.Write("b"); Assert.AreEqual(3, new Lib.Calc().Add(1, 2)); }\n [TestMethod] public void MayFail() => Assert.IsNull(' + FAIL + '); }\n' + SEE
CALC = "namespace Lib; public class Calc { public int Add(int a, int b) => a + b; }\n"


def proj(frameworks, packages, extra=""):
    many = "s" if ";" in frameworks else ""
    return f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework{many}>{frameworks}</TargetFramework{many}><Nullable>enable</Nullable><ImplicitUsings>enable</ImplicitUsings><NuGetAudit>false</NuGetAudit>{extra}</PropertyGroup><ItemGroup>' \
        + "".join(f'<PackageReference Include="{n}" Version="{v}" />' for n, v in packages) + ('<ProjectReference Include="../lib/Lib.csproj" />' if packages else "") + "</ItemGroup></Project>\n"


def screen(b):
    """What stays on a terminal of what was written to it."""
    lines = [""]; r = c = i = 0; s = b.decode("utf8", "replace")
    code = re.compile(r"\x1b\[([?\d;]*)([A-Za-z])|\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b[=>]")
    while i < len(s):
        m = code.match(s, i)
        if m:
            i = m.end(); k = m.group(2)
            if not k: continue
            n = int(m.group(1)) if m.group(1).isdigit() else 0 if k in "JK" else 1
            if k in "AF": r = max(0, r - n)
            if k in "BE": r += n
            if k in "EF": c = 0
            if k == "C": c += n
            if k == "D": c = max(0, c - n)
            if k == "G": c = n - 1
            while len(lines) <= r: lines.append("")
            if k == "K": lines[r] = lines[r][:c] if n == 0 else ""
            if k == "J": lines[r] = lines[r][:c]; del lines[r + 1:]
            continue
        ch = s[i]; i += 1
        if ch == "\r": c = 0
        elif ch == "\n":
            r += 1; c = 0
            if len(lines) <= r: lines.append("")
        elif ch >= " " or ch == "\t": l = lines[r].ljust(c); lines[r] = l[:c] + ch + l[c + 1:]; c += 1
    return "\n".join(l.rstrip() for l in lines)


def plain(s, root):
    """Without what is never the same twice."""
    s = s.replace(root, "ROOT")
    s = re.sub(r"\d+(\.\d+)?m?s( \d+ms)?\b|< 1 ms|\d+ ms|\d+(\.\d+)? s\b|\d\d:\d\d:\d\d(\.\d+)?", "TIME", s)
    s = re.sub(r"\d{4}-\d\d-\d\d[T_ ]?[\d_.:+-]*", "DATE", s)
    s = re.sub(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", "NEW", s)
    # two projects at once
    s = s.replace("pattern.A total", "pattern.\nA total")
    out = []
    for l in s.split("\n"):
        # said by version 11 when the computer is busy, whoever asks
        if l.startswith("MSBuild server unavailable") or not l.strip(): continue
        out.append(l.rstrip())
    return sorted(out)


def seen(path):
    r = []
    for l in open(path).read().split("\n"):
        k = l.split("=")[0]
        # new for each run; and one that version 11 leaves in about half of all runs
        if k in ("DOTNET_CLI_TELEMETRY_SESSIONID", "TRACEPARENT", "VSTEST_ARTIFACTS_DIRECTORY", "TESTINGPLATFORM_APPINSIGHTS_SESSIONID", "TESTINGPLATFORM_DOTNETTEST_EXECUTIONID", "SEEN", "PATH", "XDG_CACHE_HOME", "PWD", "BLOOD_DOTNET"): continue
        # version 11 has it when MSBuild's server was busy and it did without
        if k == "MSBUILDUSESERVER": continue
        if k == "_MSBUILDTLENABLED" and "/11." in path: continue
        r.append(re.sub(r"--port\|\d+|127\.0\.0\.1:\d+|--parentprocessid\|\d+|/tmp/[0-9a-f]{32}", "NEW", l))
    return r


class Pair:
    def __init__(s, version, runner, terminal):
        s.version, s.runner, s.terminal = version, runner, terminal; s.pool = cf.ThreadPoolExecutor(1)
        s.root = f"{base}/{version}/{runner}-{'terminal' if terminal else 'pipe'}"; s.lines = []; s.bad = s.count = 0; s.ways = collections.Counter()
        shutil.rmtree(s.root, ignore_errors=True)
        new = f"net{version.split('.')[0]}.0"; g = {"sdk": {"version": version, "rollForward": "disable"}}
        old = "net8.0;net10.0" if version.startswith("10") else "net10.0;net11.0"
        if runner == "mtp": g["test"] = {"runner": "Microsoft.Testing.Platform"}
        s.put("global.json", json.dumps(g)); s.put("lib/Lib.csproj", proj("netstandard2.0", [], "<LangVersion>latest</LangVersion><ImplicitUsings>disable</ImplicitUsings>")); s.put("lib/Calc.cs", CALC)
        if runner == "vstest":
            sdk = ("Microsoft.NET.Test.Sdk", "18.13.0")
            s.put("a/A.csproj", proj(new, [sdk, ("xunit", "2.9.3"), ("xunit.runner.visualstudio", "3.1.5"), ("coverlet.collector", "10.1.1")]))
            s.put("b/B.csproj", proj(old, [sdk, ("MSTest.TestAdapter", "4.5.3"), ("MSTest.TestFramework", "4.5.3")]))
        else:
            s.put("a/A.csproj", proj(new, [("xunit.v3", "4.0.4")], "<OutputType>Exe</OutputType>"))
            s.put("b/B.csproj", proj(old, [("MSTest", "4.5.3")], "<OutputType>Exe</OutputType><EnableMSTestRunner>true</EnableMSTestRunner>"))
        s.xunit = XUNIT.replace("USING", "using Xunit.Abstractions;" if runner == "vstest" else "")
        s.put("a/T.cs", s.xunit); s.put("b/T.cs", MSTEST)
        s.put("All.slnx", '<Solution><Project Path="a/A.csproj" /><Project Path="b/B.csproj" /><Project Path="lib/Lib.csproj" /></Solution>')

    def put(s, path, text):
        for side in ("real", "ours"):
            f = f"{s.root}/{side}/{path}"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(text)

    def one(s, side, given, env):
        root = f"{s.root}/{side}"; to = f"{s.root}/seen-{side}"
        for f in os.listdir(s.root):
            if f.startswith(f"seen-{side}."): os.remove(f"{s.root}/{f}")
        e = dict(os.environ, SEEN=to, TERM="xterm-256color", **env); e.pop("BLOOD_DOTNET", None)
        if side == "ours": e.update(PATH=f"{shim}:{e['PATH']}", XDG_CACHE_HOME=f"{s.root}/cache", BLOOD_DOTNET="explain")
        err = open(f"{s.root}/err-{side}", "w+b")
        cmd = [real if side == "real" else shim + "/dotnet", "test", *given]
        if not s.terminal:
            p = subprocess.run(cmd, cwd=root, env=e, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err); code, out = p.returncode, p.stdout.decode("utf8", "replace")
        else:
            m, t = pty.openpty(); fcntl.ioctl(t, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0))
            p = subprocess.Popen(cmd, cwd=root, env=e, stdin=t, stdout=t, stderr=err, start_new_session=True); os.close(t); b = b""
            while True:
                try: x = os.read(m, 65536)
                except OSError: break
                if not x: break
                b += x
            os.close(m); code, out = p.wait(), screen(b)
        err.seek(0); said = err.read().decode("utf8", "replace").split("\n")
        how = [l for l in said if l.startswith("accel: ")]
        files = {}
        for d, ds, fs in os.walk(root):
            for f in fs:
                if "/bin/" in d or "/obj/" in d:
                    if f.endswith((".cache", ".AssemblyReference.cache", ".trx")) or f.startswith("coverage"): files[os.path.join(d, f)[len(root):]] = ""
                    else: files[os.path.join(d, f)[len(root):]] = hashlib.sha1(open(os.path.join(d, f), "rb").read().replace(root.encode(), b"ROOT")).hexdigest()
        return dict(code=code, out=plain(out, root), err=plain("\n".join(l for l in said if not l.startswith("accel: ")), root), files=files,
                    seen={f[len(f"seen-{side}"):]: [l.replace(root, "ROOT") for l in seen(f"{s.root}/{f}")] for f in sorted(os.listdir(s.root)) if f.startswith(f"seen-{side}.")}), how

    def test(s, name, *given, want=None, **env):
        theirs = s.pool.submit(s.one, "real", given, env); b, how = s.one("ours", given, env); a, _ = theirs.result(); s.count += 1
        own = any("handing over" in l for l in how); s.ways["own" if own else "real"] += 1
        differ = []
        # Compiled files hold their path, which differs here; accel/verify.py compares those at one path
        a["files"] = sorted(a["files"]); b["files"] = sorted(b["files"])
        for k in a:
            # projects tested at once break each other's lines
            if k == "out" and sorted(" ".join(a[k]).split()) == sorted(" ".join(b[k]).split()): continue
            if a[k] != b[k]:
                if k == "seen": A, B = [f"{f} {l}" for f in a[k] for l in a[k][f]], [f"{f} {l}" for f in b[k] for l in b[k][f]]
                elif k == "code": A, B = [str(a[k])], [str(b[k])]
                else: A, B = a[k], b[k]
                x, y = collections.Counter(A), collections.Counter(B)
                differ.append(f"    {k}:" + "".join(f"\n      - {l[:220]}" for l in list((x - y).elements())[:6]) + "".join(f"\n      + {l[:220]}" for l in list((y - x).elements())[:6]))
        if want and want != ("own" if own else "real"): differ.append(f"    done by {'us' if own else 'the real one'}, not as expected")
        s.bad += bool(differ)
        if differ or "-v" in sys.argv: s.lines.append(f"  {name}: {'DIFFERENT' if differ else 'same'}, exit {a['code']}; {' / '.join(l[7:] for l in how)[:300]}"); s.lines += differ

    def all(s):
        solution = [] if s.runner == "vstest" else ["--solution"]; project = [] if s.runner == "vstest" else ["--project"]
        A = [*project, "a/A.csproj"]; S = [*solution, "All.slnx"]
        warns = 'real' if s.runner == "vstest" and s.terminal else "own"
        s.test("first", *A); s.test("nothing", *A, want="own")
        s.put("a/T.cs", s.xunit + "// edit\n"); s.test("edit", *A, want="own")
        s.put("lib/Calc.cs", CALC.replace("a + b", "b + a")); s.test("edit of a library", *A, want="own")
        s.test("a test fails", *A, want="own", FAIL="1")
        s.put("a/T.cs", s.xunit + "#warning oh\n"); s.test("a warning", *A, want=warns); s.test("nothing after a warning", *A, want="own")
        s.put("a/T.cs", s.xunit + "class X { int P() => nothing; }\n"); s.test("an error", *A); s.test("the error again", *A)
        s.put("a/T.cs", s.xunit); s.test("mended", *A, want="own")
        s.test("solution, first", *S); s.test("solution, nothing", *S, want="own")
        s.put("b/T.cs", MSTEST + "// edit\n"); s.test("solution, edit", *S, want="own")
        s.put("new/x.txt", ""); s.put("lib/Calc.cs", CALC); s.test("a new folder beside it", *A, want="own")
        s.put("b/T.cs", MSTEST + "class X { int P() => nothing; }\n"); s.test("solution, an error in one", *S)
        s.put("b/T.cs", MSTEST); s.test("solution, a test fails", *S, FAIL="1")
        s.test("one framework", *[x.replace("a/A", "b/B") for x in A], "-f", "net10.0"); s.test("one framework again", *[x.replace("a/A", "b/B") for x in A], "-f", "net10.0", want="own")
        s.test("release", *A, "-c", "Release"); s.test("release again", *A, "-c", "Release", want="own")
        s.test("list", *A, "--list-tests", want="own"); s.test("not built", *A, "--no-build", want="real"); s.test("not restored", *A, "--no-restore")
        s.test("nothing to test", *([] if s.runner == "vstest" else ["--project"]), "lib/Lib.csproj"); s.test("no such file", *A[:-1], "a/None.csproj", want="real")
        if s.runner == "vstest":
            s.test("filter", *A, "--filter", "Name~Many", "--logger", "console;verbosity=normal", want="own"); s.test("settings", *A, "--", "RunConfiguration.TreatNoTestsAsError=true", want="own")
            s.test("coverage", *A, "--collect", "XPlat Code Coverage", "--results-directory", "results", want="own")
        else:
            s.test("filter", *A, "--filter-method", "*Many", want="own"); s.test("arguments", *A, "--no-progress", "--", "--filter-method", "*Adds", want="own"); s.test("none", *A, "--filter-method", "none", want="own")
            s.test("variable", *A, "-e", "FAIL=yes")
            s.put("a/Properties/launchSettings.json", json.dumps({"profiles": {"x": {"commandName": "Project", "commandLineArgs": "--filter-method *Adds", "environmentVariables": {"FROM_PROFILE": "1"}}}})); s.test("launch settings", *A)
        return s


jobs = [(v, r, t) for v in versions for r in ("vstest", "mtp") for t in (False, True) if only in (None, r, "terminal" if t else "pipe")]
# another language, or a computer that builds for others, prints other things
for v in ("CI", "TF_BUILD", "GITHUB_ACTIONS", "DOTNET_CLI_UI_LANGUAGE", "MSBUILDTERMINALLOGGER"): os.environ.pop(v, None)
bad = count = 0; ways = collections.Counter()
with cf.ThreadPoolExecutor(8) as pool:
    for f in cf.as_completed([pool.submit(lambda j: Pair(*j).all(), j) for j in jobs]):
        s = f.result(); print(f"== {s.root}: {s.count} runs, {s.bad} different, {dict(s.ways)}", *s.lines, sep="\n", flush=True); bad += s.bad; count += s.count; ways += s.ways
print(f"{count} runs compared, {bad} different; built by: {dict(ways)}")
sys.exit(bad > 0)
