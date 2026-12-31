#!/usr/bin/env python3
"""Compares the stand-in's `dotnet run` with the real one.

    accel/verify_run.py <folder with the stand-in> [SDK version ...] [--only name] [-v]

Makes small projects under ~/.cache/blood-verify-run (or WORK), each twice, and does the same things to both:
one with the real `dotnet`, one with the stand-in. Everything that can be seen has to be the same:
standard output and standard error (or the terminal), the exit code, and what the program itself
sees: arguments, folder, environment, signals and standard input. Says how the stand-in did each:
by itself (`own`), with a real `dotnet run --no-build` after its own build (`half`), or not at all (`real`).
"""
import resource, concurrent.futures as cf, fcntl, json, os, pty, re, shutil, signal, struct, subprocess, sys, termios, time

args = [a for a in sys.argv[1:] if not a.startswith("-")]
only = None
if "--only" in sys.argv: only = sys.argv[sys.argv.index("--only") + 1]; args.remove(only)
shim = os.path.abspath(args[0]); versions = args[1:] or ["11.0.101", "10.0.405"]
real = next(p for p in (os.path.realpath(os.path.join(d, "dotnet")) for d in os.environ["PATH"].split(":")) if os.path.exists(os.path.join(os.path.dirname(p), "host")))
base = os.path.expanduser(os.environ.get("WORK", "~/.cache/blood-verify-run"))
# what most logins start with; .NET raises it, for the program too
resource.setrlimit(resource.RLIMIT_NOFILE, (1024, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))

PROBE = r'''
using System; using System.IO; using System.Linq; using System.Text; using System.Threading; using System.Runtime.InteropServices;
string X(string n) => Environment.GetEnvironmentVariable(n) ?? "";
var o = new StringBuilder();
foreach (var a in Encoding.UTF8.GetString(File.ReadAllBytes("/proc/self/cmdline")).Split('\0')) o.Append("arg ").Append(a.Replace("\n", "\\n")).Append('\n');
o.Append("cwd ").Append(Directory.GetCurrentDirectory()).Append('\n').Append("exe ").Append(new FileInfo("/proc/self/exe").LinkTarget).Append('\n');
foreach (var e in Encoding.UTF8.GetString(File.ReadAllBytes("/proc/self/environ")).Split('\0').OrderBy(x => x, StringComparer.Ordinal)) if (e != "") o.Append("env ").Append(e.Replace("\n", "\\n")).Append('\n');
foreach (var l in File.ReadLines("/proc/self/status")) if (l.StartsWith("Sig") && !l.StartsWith("SigQ")) o.Append(l).Append('\n');
File.WriteAllText(X("PROBE_TO"), o.ToString());
Console.WriteLine("hello " + string.Join("|", args)); Console.Error.WriteLine("on error");
switch (X("PROBE")) {
    case "in": Console.WriteLine("read " + Console.In.ReadToEnd().Length); break;
    case "key": Console.WriteLine(Console.IsInputRedirected + " " + Console.IsOutputRedirected + " " + Console.WindowWidth); break;
    case "exit": return 77;
    case "abort": throw new Exception("oh no");
    case "kill": System.Diagnostics.Process.GetCurrentProcess().Kill(); Thread.Sleep(-1); break;
    case "term": using (PosixSignalRegistration.Create(PosixSignal.SIGTERM, c => { c.Cancel = true; Console.WriteLine("asked to end"); Environment.Exit(5); })) { Console.WriteLine("ready"); Thread.Sleep(20000); } break;
    case "int": using (PosixSignalRegistration.Create(PosixSignal.SIGINT, c => { c.Cancel = true; Console.WriteLine("interrupted"); Environment.Exit(6); })) { Console.WriteLine("ready"); Thread.Sleep(20000); } break;
    case "wait": Console.WriteLine("ready"); Thread.Sleep(20000); break;
}
return 0;
'''
def proj(tfm, extra="", many=False): return f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework{"s" if many else ""}>{tfm}</TargetFramework{"s" if many else ""}><Nullable>enable</Nullable>{extra}</PropertyGroup></Project>\n'
SETTINGS = {"profiles": {"IIS Express": {"commandName": "IISExpress"},
    "http": {"commandName": "Project", "dotnetRunMessages": True, "commandLineArgs": "from 'the profile' \"a b\" c\\\\d", "applicationUrl": "http://localhost:5123;https://localhost:5124", "environmentVariables": {"ASPNETCORE_ENVIRONMENT": "Development", "EMPTY": "", "ODD": "a=b \u00e9"}},
    "Quiet One": {"commandName": "Project", "environmentVariables": {"DOTNET_LAUNCH_PROFILE": "mine"}},
    "fill": {"commandName": "Project", "environmentVariables": {"WHERE": "%HOME%/x"}},
    "tool": {"commandName": "Executable", "executablePath": "/bin/echo", "commandLineArgs": "from a tool"}}}

class Pair:
    """A project in two copies, and what is done to both."""
    def __init__(s, name, version):
        s.name = name; s.root = f"{base}/{version}/{name}"; s.lines = []; s.bad = 0; s.ways = {"own": 0, "half": 0, "real": 0}
        shutil.rmtree(s.root, ignore_errors=True)
        for side in ("real", "ours"): os.makedirs(f"{s.root}/{side}/p")
        s.put("global.json", json.dumps({"sdk": {"version": version, "rollForward": "disable"}}))
        s.put("p/Program.cs", PROBE)
    def put(s, path, text):
        for side in ("real", "ours"):
            f = f"{s.root}/{side}/{path}"; os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w").write(text)
    def add(s, path, text):
        for side in ("real", "ours"): open(f"{s.root}/{side}/{path}", "a").write(text)
    def one(s, side, a, env, at, tty, stdin, sig):
        to = f"{s.root}/{side}/seen"
        if os.path.exists(to): os.remove(to)
        e = dict(os.environ, PATH=shim + ":" + os.environ["PATH"], XDG_CACHE_HOME=base + "/cache", BLOOD_DOTNET="explain", PROBE_TO=to, NuGetAudit="false", TERM="xterm-256color")
        for k in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "AI_AGENT", "_"): e.pop(k, None)
        for k, v in env.items(): e.pop(k, None) if v is None else e.__setitem__(k, v)
        cmd = [real if side == "real" else shim + "/dotnet", "run", *a]; cwd = f"{s.root}/{side}/{at}"
        def signalled(p, ready):
            if not sig: return
            t = time.time()
            while time.time() - t < 60 and not ready(): time.sleep(0.02)
            time.sleep(0.3)
            (os.killpg if sig[0] == "group" else os.kill)(p.pid, sig[1])
        if tty:
            m, t = pty.openpty(); fcntl.ioctl(t, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 150, 0, 0))
            p = subprocess.Popen(cmd, cwd=cwd, env=e, stdin=t, stdout=t, stderr=t, close_fds=True, start_new_session=True); os.close(t); out = b""
            while True:
                try: b = os.read(m, 65536)
                except OSError: break
                if not b: break
                out += b
            p.wait(); os.close(m); err = b""
        else:
            fo, fe = f"{s.root}/{side}/out", f"{s.root}/{side}/err"
            with open(fo, "wb") as o, open(fe, "wb") as r:
                p = subprocess.Popen(cmd, cwd=cwd, env=e, stdin=subprocess.PIPE, stdout=o, stderr=r, start_new_session=True)
                if stdin is not None: p.stdin.write(stdin)
                p.stdin.close()
                signalled(p, lambda: b"ready" in open(fo, "rb").read()); p.wait(timeout=120)
            out, err = open(fo, "rb").read(), open(fe, "rb").read()
        seen = open(to).read() if os.path.exists(to) else ""
        said = [l for l in (out + err).decode(errors="replace").split("\n") if "accel: " in l]
        def clean(b):
            b = b.decode(errors="replace").replace(f"{s.root}/{side}/", "$W/").replace(f"{s.root}/{side}", "$W")
            b = re.sub(r"accel: [^\n]*\n", "", b)
            # how often this is written depends on the timing of the real one
            if tty: b = "\x1b[?1h" * ("\x1b[?1h\x1b=" in b) + b.replace("\x1b[?1h\x1b=", "")
            # the lines that move while MSBuild works, which depend on the timing too
            b = re.sub(r"\x1b\[\?25l.*?\x1b\[\?25h", "", b, flags=re.S)
            b = re.sub(r"(\x1b\[\d+F(\r?\n)?)?\x1b\[J", "", b)
            # version 11 says this when the machine is busy
            b = re.sub(r"MSBuild[- ][sS]erver (unavailable|nicht verf)[^\n]*\n", "", b)
            return re.sub(r"\x1b\]8;;[^\x1b]*\x1b\\", "", b)
        # version 11 sets this in about half of all runs, whatever is asked
        see = "\n".join(l for l in clean(seen.encode()).split("\n") if not (l.startswith("env _MSBUILDTLENABLED=") and "/11." in s.root))
        way = "own" if any("starting" in l for l in said) else "real" if any("left to" in l or "not a " in l for l in said) or not said else "half"
        return dict(out=clean(out), err=clean(err), code=p.returncode, seen=see), way, said
    def go(s, name, a=(), env={}, at="p", tty=False, stdin=None, sig=None, want=None, times=2):
        """`want`: how the stand-in has to do it the last time."""
        with cf.ThreadPoolExecutor(2) as x:
            for i in range(times):
                r = x.submit(s.one, "real", a, env, at, tty, stdin, sig); o = x.submit(s.one, "ours", a, env, at, tty, stdin, sig)
                (r, _, _), (o, way, said) = r.result(), o.result()
                diff = [k for k in r if r[k] != o[k]]
                # version 11 loses the exit code of the program in most of these, when it is asked to end itself too
                if sig == ("group", signal.SIGTERM) and "out" in diff and set(r["out"].split("\n")) == set(o["out"].split("\n")): diff.remove("out")  # it comes twice
                if sig == ("group", signal.SIGTERM) and "/11." in s.root and r["code"] == 0: diff = [k for k in diff if k != "code"]
                s.ways[way] += 1
                wrong = bool(diff) or bool(want and i == times - 1 and way != want)
                s.bad += wrong
                s.lines.append(f"{'BAD ' if wrong else 'ok  '} {s.name}: {name} #{i + 1} ({way})" + (f" expected {want}" if want and way != want and i == times - 1 else ""))
                if diff or "-v" in sys.argv or wrong:
                    s.lines += ["      " + l for l in said]
                    for k in diff:
                        A, B = str(r[k]).split("\n"), str(o[k]).split("\n")
                        s.lines += [f"      {k} real only: {l!r}" for l in A if l not in B][:8] + [f"      {k} ours only: {l!r}" for l in B if l not in A][:8]
                        if sorted(A) == sorted(B): s.lines.append(f"      {k}: another order: {A} / {B}")

def plain(p, tfm):
    p.put("p/p.csproj", proj(tfm))
    p.go("first", times=1); p.go("nothing changed", want="own"); p.add("p/Program.cs", "//\n"); p.go("edit", want="own")
    p.put("p/New.cs", "class New { }\n"); p.go("a new source", want="own"); p.go("a new source, no build", ["--no-build"], want="own")
    p.go("arguments", ["--", "a b", "", "--x", "'q'", 'd"q', "\\", "\\\\\"", "*", "$HOME", "é", "-c", "--", "a\nb", "\t"], want="own")
    p.go("bare arguments", ["one", "two"], want="own")
    p.go("one empty argument", ["--", ""], want="own")
    p.go("no build", ["--no-build"], want="own"); p.go("quiet", ["-v", "q"], want="own"); p.go("minimal", ["-v", "m"], want="real", times=1)
    p.go("variables", ["-e", "A=b=c", "-e", " B =", "-e", "PATHX", "--environment", "A=2"], want="own")
    p.go("no such option", ["--nope"], times=1); p.go("no such profile", ["-lp", "x"], times=1)
    for kind, code in (("exit", 77), ("abort", 134), ("kill", 137)): p.go(kind, env={"PROBE": kind}, want="own", times=1)
    p.go("input", env={"PROBE": "in"}, stdin=b"x" * 300000, want="own", times=1)
    for kind, n in (("term", signal.SIGTERM), ("wait", signal.SIGTERM), ("int", signal.SIGINT), ("wait", signal.SIGINT), ("wait", signal.SIGQUIT), ("wait", signal.SIGHUP)):
        for whom in ("group", "one"):
            if whom == "one" and n in (signal.SIGINT, signal.SIGQUIT, signal.SIGHUP): continue
            p.go(f"{n.name} to {whom}, program does {kind}", env={"PROBE": kind}, sig=(whom, n), want="own", times=1)
    p.go("terminal", tty=True, want="own"); p.go("terminal, no build", ["--no-build"], tty=True, want="own"); p.go("terminal, keys", env={"PROBE": "key"}, tty=True, want="own", times=1)
    p.go("dumb terminal", env={"TERM": "dumb"}, tty=True, want="own", times=1)
    p.go("another root", env={"DOTNET_ROOT": None}); p.go("a variable for the profile", env={"ASPNETCORE_URLS": "http://x"}, want="own")
    p.go("another language", env={"LANG": "de_DE.UTF-8", "LC_ALL": None}, want="real", times=1)
    p.add("p/Program.cs", "#warning hey\n"); p.go("warning", want="own", times=1); p.go("warning again", want="own", times=1)
    p.add("p/Program.cs", "//\n"); p.go("warning on a terminal", tty=True, want="own", times=1)
    p.add("p/Program.cs", "class X { int y = nothing; }\n"); p.go("error", times=2); p.go("error on a terminal", tty=True); p.go("error, no build", ["--no-build"], want="own")
    p.put("p/Program.cs", PROBE); p.go("mended", want="own")
    p.go("release", ["-c", "Release"], want="own")
    p.go("property", ["-p:StartArguments=x y", "-p", "Version=2.0.0"], want="own")

def profiles(p, tfm):
    p.put("p/p.csproj", proj(tfm)); p.put("p/Properties/launchSettings.json", json.dumps(SETTINGS, indent=2, ensure_ascii=False))
    p.go("first", times=1); p.go("nothing changed", want="own"); p.add("p/Program.cs", "//\n"); p.go("edit", want="own")
    p.go("arguments", ["--", "mine"], want="own"); p.go("no build", ["--no-build"], want="own"); p.go("quiet", ["-v", "q"], want="own")
    p.go("by name", ["-lp", "quiet one"], want="own"); p.go("by name, long", ["--launch-profile", "http"], want="own")
    p.go("none", ["--no-launch-profile"], want="own"); p.go("no arguments of it", ["--no-launch-profile-arguments"], want="own")
    p.go("to fill in", ["-lp", "fill"], want="real", times=1); p.go("a tool", ["-lp", "tool"], want="real", times=1); p.go("not there", ["-lp", "nope"], want="real", times=1); p.go("IIS", ["-lp", "IIS Express"], want="real", times=1)
    p.go("variable over it", ["-e", "EMPTY=full", "-e", "ASPNETCORE_URLS=x"], want="own"); p.go("set before", env={"EMPTY": "x", "ASPNETCORE_ENVIRONMENT": "Development"}, want="own", times=1)
    p.go("not set any more", want="own", times=1)
    p.go("terminal", tty=True, want="own"); p.go("from elsewhere", ["--project", "p"], at=".", want="own"); p.go("by file", ["--project", "../p/p.csproj"], want="own")
    p.add("p/Program.cs", "class X { int y = nothing; }\n"); p.go("error", times=2); p.put("p/Program.cs", PROBE)
    SETTINGS2 = json.loads(json.dumps(SETTINGS)); SETTINGS2["profiles"]["http"]["environmentVariables"]["NEW"] = "1"
    p.put("p/Properties/launchSettings.json", json.dumps(SETTINGS2)); p.go("other settings", want="own")
    p.put("p/Properties/launchSettings.json", "// hm\n" + json.dumps(SETTINGS2)); p.go("with a comment", want="real", times=1)
    p.put("p/Properties/launchSettings.json", "{"); p.go("broken", want="real", times=1)
    p.put("p/Properties/launchSettings.json", '{"profiles":{}}'); p.go("empty", want="real", times=1)
    p.put("p/Properties/launchSettings.json", json.dumps(SETTINGS)); p.put("p/p.run.json", json.dumps(SETTINGS)); p.go("two files", want="real", times=1)

def shapes(p, tfm):
    p.put("p/p.csproj", proj(tfm, "<UseAppHost>false</UseAppHost><StartArguments>first &quot;se cond&quot;</StartArguments><RunWorkingDirectory>sub</RunWorkingDirectory>")); p.put("p/sub/x", "")
    p.put("p/p.slnx", '<Solution><Project Path="p.csproj" /></Solution>')
    p.go("without a host of its own", times=3, want="own"); p.go("arguments", ["--", "x"], times=3, want="own")
    p.put("p/p.csproj", proj(tfm, "<StartArguments>first &quot;se cond&quot;</StartArguments><RunWorkingDirectory>sub</RunWorkingDirectory>"))
    p.go("arguments and folder of the project", times=3, want="own"); p.go("and more", ["--", "x"], want="own")
    p.put("p/p.csproj", proj(tfm, "<StartAction>Program</StartAction><StartProgram>/bin/sh</StartProgram><StartArguments>-c &quot;ulimit -Sn; ulimit -Hn; umask; ls /proc/self/fd; grep Sig[^Q] /proc/self/status; exit 3&quot;</StartArguments>"))
    p.go("another program", times=3, want="own")
    p.put("p/p.csproj", proj(tfm).replace("</Project>", '<Target Name="X" BeforeTargets="ComputeRunArguments"><PropertyGroup><RunArguments>from a target</RunArguments></PropertyGroup></Target></Project>'))
    p.go("a target with a say", times=3, want="half"); p.go("and arguments", ["--", "x"], want="half")
    p.put("p/p.csproj", proj(tfm, "<RunCommand>/bin/echo</RunCommand><RunArguments>hi</RunArguments>")); p.go("a command of its own", times=3, want="half")
    p.put("p/q.csproj", proj(tfm)); p.go("two projects", want="real", times=1)

def frameworks(p, tfm):
    other = "net10.0" if tfm == "net11.0" else "net8.0"
    p.put("p/p.csproj", proj(f"{tfm};{other}", "<LangVersion>latest</LangVersion>", True))
    p.go("not said which", want="real", times=1); p.go("said", ["-f", tfm], times=3, want="own"); p.go("the other", ["--framework", other], times=3, want="own"); p.go("neither", ["-f", "net5.0"], times=1)

def library(p, tfm):
    p.put("p/p.csproj", proj(tfm).replace("<OutputType>Exe</OutputType>", "")); p.put("p/Program.cs", "class A {}\n"); p.go("a library", times=3)
    p.put("p/p.csproj", "<Project"); p.go("a broken project", times=2)

cases = dict(plain=plain, profiles=profiles, shapes=shapes, frameworks=frameworks, library=library)
jobs = [(f, Pair(n, v), "net" + v.split(".")[0] + ".0") for v in versions for n, f in cases.items() if only in (None, n)]
with cf.ThreadPoolExecutor(8) as x: done = [(x.submit(f, p, t), p) for f, p, t in jobs]
bad = 0; ways = {}
for d, p in done:
    print(f"== {p.root}"); print("\n".join(p.lines if "-v" in sys.argv else [l for i, l in enumerate(p.lines) if not l.startswith("ok  ")]))
    if d.exception(): print("BAD  stopped:", repr(d.exception())); bad += 1
    bad += p.bad
    for k, v in p.ways.items(): ways[k] = ways.get(k, 0) + v
print(f"{sum(ways.values())} runs compared, {bad} bad; done by the stand-in: {ways}")
sys.exit(bad > 0)
