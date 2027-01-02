#!/usr/bin/env python3
"""Compares the stand-in's `dotnet test` with the real one.

    accel/verify_test.py <folder with the stand-in> [SDK version ...] [--only vstest|mtp|talk|pipe|terminal] [--no-terminal] [--no-pipe] [--signals] [-v]

Makes small solutions under ~/.cache/blood-verify-test, each twice, makes the same edits to both, and
tests one with the real `dotnet` and the other with the stand-in: with VSTest and with
Microsoft.Testing.Platform, on a pipe and on a terminal. Compared are what is printed (without times,
and in no order, as projects are tested at the same time), the exit code, what a test sees of its
arguments, folder and environment, and the files that are left.
Says how often the stand-in did the build itself (`own`), or left it all to the real command (`real`),
and how often it ran the tests itself as well (`played`). With Microsoft.Testing.Platform a program that
says odd things on purpose (verify_talk.cs) is compared too.
"""
import collections, concurrent.futures as cf, fcntl, hashlib, json, os, pty, re, shlex, shutil, signal, struct, subprocess, sys, tempfile, termios, threading, time

args = [a for a in sys.argv[1:] if not a.startswith("-")]
only = None
if "--only" in sys.argv: only = sys.argv[sys.argv.index("--only") + 1]; args.remove(only)
shim = os.path.abspath(args[0]); versions = args[1:] or ["11.0.101", "10.0.405"]
real = next(p for p in (os.path.realpath(os.path.join(d, "dotnet")) for d in os.environ["PATH"].split(":")) if os.path.exists(os.path.join(os.path.dirname(p), "host")))
base = os.path.expanduser(os.environ.get("WORK", "~/.cache/blood-verify-test"))

SEE = '''static class Seen { public static void Write(string who) { if (System.Environment.GetEnvironmentVariable("SEEN") is not { } to) return;
    System.IO.File.WriteAllLines(to + "." + who + "." + System.Environment.Version.Major, new[] { "folder " + System.Environment.CurrentDirectory, "arguments " + string.Join("|", System.Environment.GetCommandLineArgs()) }
        .Concat(System.Environment.GetEnvironmentVariables().Cast<System.Collections.DictionaryEntry>().Select(e => e.Key + "=" + e.Value).OrderBy(x => x, System.StringComparer.Ordinal))); } }
'''
FAIL = 'System.Environment.GetEnvironmentVariable("FAIL")'
XUNIT = 'using Xunit; USING namespace T;\npublic class Tests(ITestOutputHelper o) { [Fact] public void Adds() { Seen.Write("a"); o.WriteLine("said"); Assert.Equal(3, new Lib.Calc().Add(1, 2)); }\n [Theory][InlineData(1)][InlineData(2)] public void Many(int x) => Assert.True(x > 0);\n [Fact(Skip = "not now")] public void Skipped() { }\n [Fact] public void MayFail() => Assert.Null(' + FAIL + '); }\n' + SEE
MSTEST = 'using Microsoft.VisualStudio.TestTools.UnitTesting; namespace T;\n[TestClass] public class Tests { [TestMethod] public void Adds() { Seen.Write("b"); Assert.AreEqual(3, new Lib.Calc().Add(1, 2)); }\n [TestMethod] public void MayFail() => Assert.IsNull(' + FAIL + '); }\n' + SEE
TALK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_talk.cs")).read()
# what a test program can say, and with which arguments it is asked to
SAYS = r"""hi start pass skip print fail fails end
hi start pass end | --output Detailed
hi start pass skip print fail fails end | --output Detailed
hi start pass skip fail end | --output Minimal
hi start pass end code=3
hi start pass
hi start pass code=2
hi start start end
hi end
hi event=5
hi start end
hi start end code=8
hi start pass end | --minimum-expected-tests 2
hi start pass skip end | --minimum-expected-tests 3
hi start skip end
hi start pass file end
hi start pass files=2 end
greet=14:trx start pass files=1 end
greet=14:trx start pass files=2 end | --no-artifact-post-processing
hi start pass busy end
hi start pass busy wait=700 fail wait=600 end
hi start pass busies=3 wait=1300 skip state=9
hi start pass busies=60 wait=700 state=9
hi start found wait=700 state=9 | --list-tests
hi start pass busy wait=700 end | --no-progress
hi devops tell start pass end
hi tell unknown start pass end
hi unknown help
hi start found end | --list-tests
hi start found end code=8 | --list-tests
hi start end | --list-tests
hi start pass found end
out=a\nb err=c
out=a\nb err=c code=5
code=7

out=early\n hi out=x\ny start pass err=z\n end out=late
out=early\n hi out=x\ny start pass err=z\n end out=late code=2
greet=4:1.0.0 out=x\n start pass end err=y
greet=4:1.0.0 out=x\n\r\nq\rz start fail end err=y code=2
hi start pass die
hi start pass kill
greet=4:9.9.9 code=0
greet=4:9.9.9 pass
greet=4:none
greet=4:
greet=7:none
greet=1: out=x code=4
greet=2:none
greet=5:none
greet=8:none
greet=10:discover
greet=10:help start pass end
greet=10:none start pass end
greet=5:TestHostController
greet=5:TestHostController code=3
greet=5:TestHostController,10:none hi start pass end
greet=5:TestHostOrchestrator,11:RetryOrchestrator,8:none try=1 start failnamed=a pass end try=2 start passnamed=a end
greet=5:TestHostOrchestrator,11:RetryOrchestrator,8:none try=1 start failnamed=a failnamed=b end try=2 start failnamed=a passnamed=b end code=2
hi start failnamed=a failnamed=b end newtry=2 start passnamed=a failnamed=b end code=2
greet=2:.NET_Framework_4.7.2 start pass end
greet=2:.NET_Core_3.1.2,1:Arm64 start pass end
greet=2:Mono_6 start pass end
hi start pass execution=other end
hi execution=other hi
hi again
hi state=0
hi state=9
hi nameless start end
pass
hi start many pass end
hi start tests end
hi start pass end child=2
hi leave start
hi start pass end | --results-directory out
hi start pass fail end | --no-ansi --no-progress
hi start pass end | -- --more "a b" c\\d
hi start pass end | --max-parallel-test-modules 1""".split("\n")
CALC = "namespace Lib; public class Calc { public int Add(int a, int b) => a + b; }\n"


def proj(frameworks, packages, extra=""):
    many = "s" if ";" in frameworks else ""
    return f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework{many}>{frameworks}</TargetFramework{many}><Nullable>enable</Nullable><ImplicitUsings>enable</ImplicitUsings><NuGetAudit>false</NuGetAudit>{extra}</PropertyGroup><ItemGroup>' \
        + "".join(f'<PackageReference Include="{n}" Version="{v}" />' for n, v in packages) + ('<ProjectReference Include="../lib/Lib.csproj" />' if packages else "") + "</ItemGroup></Project>\n"


def screen(b, colours=False):
    """What stays on a terminal of what was written to it. `colours`: with the codes for colours and links before each letter."""
    lines = [["$"], []]; r = 1; c = i = 0; s = b.decode("utf8", "replace"); before = ""
    code = re.compile(r"\x1b\[([?\d;]*)([A-Za-z])|\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b[=>]")
    while i < len(s):
        m = code.match(s, i)
        if m:
            i = m.end(); k = m.group(2)
            if colours and (k == "m" or m.group().startswith("\x1b]8")): before += m.group().replace("\x1b", "~")
            if not k: continue
            n = int(m.group(1)) if m.group(1).isdigit() else 0 if k in "JK" else 1
            if k in "AF": r = max(0, r - n)
            if k in "BE": r += n
            if k in "EF": c = 0
            if k == "C": c += n
            if k == "D": c = max(0, c - n)
            if k == "G": c = n - 1
            while len(lines) <= r: lines.append([])
            if k == "K": lines[r] = lines[r][:c] if n == 0 else []
            if k == "J": lines[r] = lines[r][:c]; del lines[r + 1:]
            continue
        ch = s[i]; i += 1
        if ch == "\r": c = 0
        elif ch == "\n":
            r += 1; c = 0
            if len(lines) <= r: lines.append([])
        elif ch >= " " or ch == "\t": l = lines[r] + [" "] * (c - len(lines[r])); l[c:c + 1] = [before + ch]; before = ""; lines[r] = l; c += 1
    return "\n".join("".join(l).rstrip() for l in lines)


def plain(s, root, exact=False):
    """Without what is never the same twice. `exact`: lines in their order, and blank ones too."""
    s = s.replace(root, "ROOT")
    s = re.sub(r"\d+(\.\d+)?m?s( \d+ms)?\b|< 1 ms|\d+ ms|\d+(\.\d+)? s(ec)?\b|\d\d:\d\d:\d\d(\.\d+)?", "TIME", s)
    s = re.sub(r"\d{4}-\d\d-\d\d[T_ ]?[\d_.:+-]*", "DATE", s)
    s = re.sub(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", "NEW", s)
    s = re.sub(r"merged-[0-9a-f]{32}", "merged-NEW", s)
    if exact: return [l for l in s.split("\n") if not l.startswith("MSBuild server unavailable")]
    # two projects at once
    s = s.replace("pattern.A total", "pattern.\nA total")
    out = []
    for l in s.split("\n"):
        # said by version 11 when the computer is busy, whoever asks
        if l.startswith("MSBuild server unavailable") or not l.strip(): continue
        # where in the SDK it broke down, which is all that we leave out
        if l.startswith(("   at Microsoft.DotNet.Cli.", "   at System.")): continue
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
        # MSTest's reports have a second process, and tell it who the first is
        l = re.sub(r"(TESTHOSTCONTROLLER_[A-Z]+)_\d+=.*", r"\1", re.sub(r"(--internal-testhostcontroller-pid)\|\d+", r"\1", l))
        r.append(re.sub(r"--port\|\d+|127\.0\.0\.1:\d+|--parentprocessid\|\d+|(/tmp|" + re.escape(tempfile.gettempdir()) + r")/[0-9a-f]{32}", "NEW", l))
    return r


def deaf():
    """As a shell without jobs does for what it starts in the background."""
    for x in (signal.SIGINT, signal.SIGQUIT): signal.signal(x, signal.SIG_IGN)


class Pair:
    def __init__(s, version, runner, terminal, part=0):
        s.version, s.runner, s.terminal, s.part = version, runner, terminal, part; s.pool = cf.ThreadPoolExecutor(1)
        s.root = f"{base}/{version}/{runner}{part or ''}-{'terminal' if terminal else 'pipe'}"; s.lines = []; s.bad = s.count = 0; s.ways = collections.Counter()
        shutil.rmtree(s.root, ignore_errors=True)
        new = f"net{version.split('.')[0]}.0"; g = {"sdk": {"version": version, "rollForward": "disable"}}
        old = "net8.0;net10.0" if version.startswith("10") else "net10.0;net11.0"
        if runner != "vstest": g["test"] = {"runner": "Microsoft.Testing.Platform"}
        s.put("global.json", json.dumps(g)); s.put("lib/Lib.csproj", proj("netstandard2.0", [], "<LangVersion>latest</LangVersion><ImplicitUsings>disable</ImplicitUsings>")); s.put("lib/Calc.cs", CALC)
        if runner == "vstest":
            sdk = ("Microsoft.NET.Test.Sdk", "18.13.0")
            s.put("a/A.csproj", proj(new, [sdk, ("xunit", "2.9.3"), ("xunit.runner.visualstudio", "3.1.5"), ("coverlet.collector", "10.1.1")]))
            s.put("b/B.csproj", proj(old, [sdk, ("MSTest.TestAdapter", "4.5.3"), ("MSTest.TestFramework", "4.5.3")]))
        else:
            s.put("a/A.csproj", proj(new, [("xunit.v3", "4.0.4")], "<OutputType>Exe</OutputType>"))
            s.put("b/B.csproj", proj(old, [("MSTest", "4.5.3")], "<OutputType>Exe</OutputType><EnableMSTestRunner>true</EnableMSTestRunner>"))
            s.put("d/D.csproj", proj(new, [], "<OutputType>Exe</OutputType><IsTestingPlatformApplication>true</IsTestingPlatformApplication>")); s.put("d/D.cs", TALK)
        s.xunit = XUNIT.replace("USING", "using Xunit.Abstractions;" if runner == "vstest" else "")
        s.put("a/T.cs", s.xunit); s.put("b/T.cs", MSTEST)
        s.put("All.slnx", '<Solution><Project Path="a/A.csproj" /><Project Path="b/B.csproj" /><Project Path="lib/Lib.csproj" /></Solution>')

    def put(s, path, text):
        for side in ("real", "ours"):
            f = f"{s.root}/{side}/{path}"; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(text)

    def poke(s, p, to, signals):
        """Sends signals once the test program is ready: to all as a terminal does, or `term` to the one that we started."""
        end = time.time() + 20
        while not os.path.exists(to + ".ready") and time.time() < end and p.poll() is None: time.sleep(0.01)
        for x in signals.removeprefix("deaf ").split():
            time.sleep(0.4)
            try: os.kill(p.pid, signal.SIGTERM) if x == "term" else os.killpg(p.pid, {"int": signal.SIGINT, "quit": signal.SIGQUIT}[x])
            except ProcessLookupError: pass

    def one(s, side, given, env, signals=""):
        root = f"{s.root}/{side}"; to = f"{s.root}/seen-{side}"
        for f in os.listdir(s.root):
            if f.startswith(f"seen-{side}."): os.remove(f"{s.root}/{f}")
        e = dict(os.environ, SEEN=to, TERM="xterm-256color", **env); e.pop("BLOOD_DOTNET", None)
        if side == "ours": e.update(PATH=f"{shim}:{e['PATH']}", XDG_CACHE_HOME=f"{s.root}/cache", BLOOD_DOTNET="explain")
        err = open(f"{s.root}/err-{side}", "w+b")
        cmd = [real if side == "real" else shim + "/dotnet", "test", *given]
        if not s.terminal:
            p = subprocess.Popen(cmd, cwd=root, env=e, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, start_new_session=True, preexec_fn=deaf if "deaf" in signals else None)
            if signals: threading.Thread(target=s.poke, args=(p, to, signals)).start()
            out = p.communicate()[0].decode("utf8", "replace"); code = p.returncode
        else:
            m, t = pty.openpty(); fcntl.ioctl(t, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0))
            p = subprocess.Popen(cmd, cwd=root, env=e, stdin=t, stdout=t, stderr=err, start_new_session=True, preexec_fn=deaf if "deaf" in signals else None); os.close(t); b = b""
            if signals: threading.Thread(target=s.poke, args=(p, to, signals)).start()
            while True:
                try: x = os.read(m, 65536)
                except OSError: break
                if not x: break
                b += x
            os.close(m); code, out = p.wait(), screen(b, s.runner == "talk")
        err.seek(0); said = err.read().decode("utf8", "replace").split("\n")
        how = [l for l in said if l.startswith("accel: ")]
        files = {}
        for d, ds, fs in os.walk(root):
            for f in fs:
                if "/bin/" in d or "/obj/" in d:
                    if f.endswith((".cache", ".AssemblyReference.cache", ".trx")) or f.startswith("coverage"): files[os.path.join(d, f)[len(root):]] = ""
                    else: files[os.path.join(d, f)[len(root):]] = hashlib.sha1(open(os.path.join(d, f), "rb").read().replace(root.encode(), b"ROOT")).hexdigest()
        return dict(code=code, out=plain(out, root, s.runner == "talk"), err=plain("\n".join(l for l in said if not l.startswith("accel: ")), root), files=files,
                    seen={f[len(f"seen-{side}"):]: [l.replace(root, "ROOT") for l in seen(f"{s.root}/{f}")] for f in sorted(os.listdir(s.root)) if f.startswith(f"seen-{side}.")}), how

    def test(s, name, *given, want=None, signals="", **env):
        theirs = s.pool.submit(s.one, "real", given, env, signals); b, how = s.one("ours", given, env, signals); a, _ = theirs.result(); s.count += 1
        own = any("handing over" in l or "running the tests" in l or "looking on" in l for l in how); played = any(l.startswith("accel: running the tests after") for l in how); s.ways["own" if own else "real"] += 1; s.ways["played"] += played
        if want == "played": want = "own"; expected = played == s.version.startswith(("10.0.4", "11.0.1"))
        else: expected = True
        differ = []
        # a file for each run
        for x in (a, b): x["files"] = [f for f in x["files"] if "/TestResults/" not in f]
        # Compiled files hold their path, which differs here; accel/verify.py compares those at one path
        a["files"] = sorted(a["files"]); b["files"] = sorted(b["files"])
        for k in a:
            # projects tested at once break each other's lines
            if k == "out" and s.runner != "talk" and sorted(" ".join(a[k]).split()) == sorted(" ".join(b[k]).split()): continue
            # version 11 ends in one of several ways when it is asked twice, of which this is the first
            if signals == "int int" and s.version[:2] == "11" and k in ("code", "out") and b["code"] in (3, a["code"]): continue
            if a[k] != b[k]:
                if k == "seen": A, B = [f"{f} {l}" for f in a[k] for l in a[k][f]], [f"{f} {l}" for f in b[k] for l in b[k][f]]
                elif k == "code": A, B = [str(a[k])], [str(b[k])]
                else: A, B = a[k], b[k]
                x, y = collections.Counter(A), collections.Counter(B)
                differ.append(f"    {k}:" + (" in another order" if x == y else "") + "".join(f"\n      - {l[:220]}" for l in list((x - y).elements())[:6]) + "".join(f"\n      + {l[:220]}" for l in list((y - x).elements())[:6]))
        if want and want != ("own" if own else "real"): differ.append(f"    done by {'us' if own else 'the real one'}, not as expected")
        if not expected: differ.append("    the tests were not run by us")
        s.bad += bool(differ)
        if differ or "-v" in sys.argv: s.lines.append(f"  {name}: {'DIFFERENT' if differ else 'same'}, exit {a['code']}; {' / '.join(l[7:] for l in how)[:300]}"); s.lines += differ

    def talk(s):
        """What programs can say. One part of it, for it goes on for long."""
        D = ["--project", "d/D.csproj"]; s.test("talk", *D, SAY="hi start pass end"); s.test("talk again", *D, SAY="hi start pass end", want="played")
        for x in ([] if "--signals" in sys.argv else SAYS[s.part - 1::PARTS]):
            x, _, more = x.partition(" | "); more = shlex.split(more)
            if more: s.test("first: " + " ".join(more), *D, *more, SAY="hi start pass end")
            # version 10 does not know this one
            s.test(f"says {x!r} {' '.join(more)}", *D, *more, want="own" if "Minimal" in more and s.version.startswith("10") else "played", SAY=x)
        x = ("GITHUB_ACTIONS", "TF_BUILD", "CLAUDECODE")[s.part % 3]
        for y in SAYS[:3] + SAYS[17:18]: s.test(f"{x}, says {y!r}", *D, want="played", SAY=y.partition(" | ")[0], **{x: "true"})
        for i, (x, y) in enumerate((a, b) for a in ("int", "int int", "term", "quit", "deaf int", "deaf quit", "deaf term") for b in ("hi start pass ready wait=2500 end", "stubborn hi start pass ready wait=2500 end", "stubborn hi start pass ready wait=2500 fail end code=2")):
            if i % PARTS == s.part - 1: s.test(f"{x}, says {y!r}", *D, want="played", signals=x, SAY=y)
        # what SIGQUIT does depends on who built: MSBuild's server or not
        for i, v in enumerate(("DOTNET_CLI_USE_MSBUILD_SERVER=0", "MSBUILDUSESERVER=0", "MSBUILDDISABLENODEREUSE=1", "DOTNET_CLI_USE_MSBUILD_SERVER=1")):
            if i % PARTS != s.part - 1: continue
            s.test(v, *D, want="own", SAY="hi start pass end", **dict([v.split("=")]))
            s.test(f"quit, {v}", *D, want="played", signals="quit", SAY="stubborn hi start pass ready wait=2500 fail end code=2", **dict([v.split("=")]))
        return s

    def all(s):
        if s.runner == "talk": return s.talk()
        if s.part == 3: return s.more()
        solution = [] if s.runner == "vstest" else ["--solution"]; project = [] if s.runner == "vstest" else ["--project"]
        A = [*project, "a/A.csproj"]; S = [*solution, "All.slnx"]
        warns = 'real' if s.runner == "vstest" and s.terminal else "own"
        if s.part == 2: return s.rest(solution, project, A, S)
        s.test("first", *A); s.test("nothing", *A, want="own")
        s.put("a/T.cs", s.xunit + "// edit\n"); s.test("edit", *A, want="own")
        s.put("lib/Calc.cs", CALC.replace("a + b", "b + a")); s.test("edit of a library", *A, want="own")
        s.put("a/New.cs", "using Xunit; namespace T; public class NewTests { [Fact] public void Fresh() { } }\n"); s.test("new tests in a new source", *A, want="own"); s.test("nothing after a new source", *A, want="own")
        s.test("a test fails", *A, want="own", FAIL="1")
        s.put("a/T.cs", s.xunit + "#warning oh\n"); s.test("a warning", *A, want=warns); s.test("nothing after a warning", *A, want="own")
        s.put("a/T.cs", s.xunit + "class X { int P() => nothing; }\n"); s.test("an error", *A); s.test("the error again", *A)
        s.put("a/T.cs", s.xunit); s.test("mended", *A, want="own")
        return s

    def rest(s, solution, project, A, S):
        s.test("a project, first", *A); s.test("solution, first", *S); s.test("solution, nothing", *S, want="own")
        s.put("b/T.cs", MSTEST + "// edit\n"); s.test("solution, edit", *S, want="own")
        s.put("new/x.txt", ""); s.put("lib/Calc.cs", CALC.replace("a + b", "b + a")); s.test("a new folder beside it", *A, want="own")
        s.put("b/T.cs", MSTEST + "class X { int P() => nothing; }\n"); s.test("solution, an error in one", *S)
        s.put("b/T.cs", MSTEST); s.test("solution, a test fails", *S, FAIL="1")
        s.test("one framework", *[x.replace("a/A", "b/B") for x in A], "-f", "net10.0"); s.test("one framework again", *[x.replace("a/A", "b/B") for x in A], "-f", "net10.0", want="own")
        s.test("release", *A, "-c", "Release"); s.test("release again", *A, "-c", "Release", want="own")
        s.test("list", *A, "--list-tests", want="own"); s.test("not built", *A, "--no-build", want="real" if s.runner == "vstest" else "own"); s.test("not restored", *A, "--no-restore")
        s.test("nothing to test", *([] if s.runner == "vstest" else ["--project"]), "lib/Lib.csproj"); s.test("no such file", *A[:-1], "a/None.csproj", want="real")
        if s.runner == "vstest":
            s.test("filter", *A, "--filter", "Name~Many", "--logger", "console;verbosity=normal", want="own"); s.test("settings", *A, "--", "RunConfiguration.TreatNoTestsAsError=true", want="own")
            s.test("coverage", *A, "--collect", "XPlat Code Coverage", "--results-directory", "results", want="own")
        else:
            s.test("filter", *A, "--filter-method", "*Many", want="own"); s.test("arguments", *A, "--no-progress", "--", "--filter-method", "*Adds", want="own"); s.test("none", *A, "--filter-method", "none", want="own")
        return s

    def more(s):
        """What else the test programs of Microsoft.Testing.Platform can be asked for."""
        A, S = ["--project", "a/A.csproj"], ["--solution", "All.slnx"]
        s.test("first", *S); s.test("a project, first", *A); s.test("variable", *A, "-e", "FAIL=yes"); s.test("variable again", *A, "-e", "FAIL=yes", want="played"); s.test("another value", *A, "-e", "FAIL=no", want="played")
        s.put("a/Properties/launchSettings.json", json.dumps({"profiles": {"x": {"commandName": "Project", "commandLineArgs": "--filter-method *Adds", "environmentVariables": {"FROM_PROFILE": "1"}}}})); s.test("launch settings", *A); s.test("launch settings again", *A, want="played"); s.test("no launch settings", *A, "--no-launch-profile"); s.test("no launch settings again", *A, "--no-launch-profile", want="played"); s.test("no arguments of launch settings", *A, "--no-launch-profile-arguments")
        B = ["--project", "b/B.csproj"]; new = s.version.startswith("11"); s.test("reports", *B, "--report-trx"); s.test("reports again", *B, "--report-trx", want="own" if new else "played")
        if new: s.test("reports as they are", *B, "--report-trx", "--no-artifact-post-processing"); s.test("reports as they are again", *B, "--report-trx", "--no-artifact-post-processing", want="played")
        s.test("one after the other", *S, "--max-parallel-test-modules", "1"); s.test("one after the other again", *S, "--max-parallel-test-modules", "1", want="played"); s.test("a folder for results", *S, "--results-directory", "out"); s.test("a folder for results again", *S, "--results-directory", "out", want="played")
        s.put("Directory.Build.props", "<Project><PropertyGroup><UseArtifactsOutput>true</UseArtifactsOutput></PropertyGroup></Project>"); s.test("artifacts output", *S); s.test("artifacts output again", *S, want="played"); s.test("artifacts output, a report", *A, "--report-xunit-trx"); s.test("artifacts output, a report again", *A, "--report-xunit-trx", want="played")
        return s


PARTS = 7
for x in (signal.SIGINT, signal.SIGQUIT): signal.signal(x, signal.SIG_DFL)
jobs = [(v, r, t, p) for v in versions for r in ("vstest", "mtp", "talk") for t in (False, True) if not ("--no-terminal" in sys.argv and t or "--no-pipe" in sys.argv and not t) for p in (range(1, PARTS + 1) if r == "talk" else (1, 2, 3) if r == "mtp" else (1, 2)) if only in (None, r, "terminal" if t else "pipe")]
# another language, or a computer that builds for others, prints other things
for v in ("CI", "TF_BUILD", "GITHUB_ACTIONS", "DOTNET_CLI_UI_LANGUAGE", "MSBUILDTERMINALLOGGER", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"): os.environ.pop(v, None)
bad = count = 0; ways = collections.Counter()
with cf.ThreadPoolExecutor(7) as pool:
    for f in cf.as_completed([pool.submit(lambda j: Pair(*j).all(), j) for j in jobs]):
        s = f.result(); print(f"== {s.root}: {s.count} runs, {s.bad} different, {dict(s.ways)}", *s.lines, sep="\n", flush=True); bad += s.bad; count += s.count; ways += s.ways
print(f"{count} runs compared, {bad} different; built by: {dict(ways)}")
sys.exit(bad > 0)
