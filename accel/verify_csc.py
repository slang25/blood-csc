#!/usr/bin/env python3
"""Checks that our own C# compiler does builds without a compiler server, that Roslyn does what it cannot, and that a
compilation that is not right is found behind the build and made right by the next.

    accel/verify_csc.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh), with a library of the analyzers of a plain project in `aot` (accel/native.py).
In WORK, which must not exist yet, each case gets a repository of its own. SDK chooses the version (10.0.405).
"""
import concurrent.futures, glob, os, shutil, subprocess, sys, time

tool, work = map(os.path.abspath, sys.argv[1:3])
sdk = os.environ.get("SDK", "10.0.405")
tfm = f"net{sdk.split('.')[0]}.0"
if os.path.exists(work): sys.exit(f"{work} is there already")


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)


# after our compiler has done it, one that is wrong in a byte that nothing looks at, or that never ends
BROKEN = '#!/bin/sh\nfor a; do case $a in /out:*) o=${a#/out:};; esac; done\n"$(dirname "$0")/csc.real" "$@" || exit\nprintf x | dd of="$o" bs=1 seek=100 conv=notrunc 2>/dev/null\n'


def case(name):
    at = f"{work}/{name.replace(' ', '-')}"
    bin_ = tool
    if name == "a wrong one":
        bin_ = f"{at}/tool"
        shutil.copytree(tool, bin_, symlinks=True)
        os.rename(f"{bin_}/csc", f"{bin_}/csc.real")
        put(f"{bin_}/csc", BROKEN); os.chmod(f"{bin_}/csc", 0o755)
    put(f"{at}/global.json", '{"sdk":{"version":"%s","rollForward":"disable"}}' % sdk)
    put(f"{at}/Lib/Lib.csproj", f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>{tfm}</TargetFramework><GenerateDocumentationFile>true</GenerateDocumentationFile><NoWarn>CS1591</NoWarn></PropertyGroup></Project>')
    put(f"{at}/Lib/A.cs", "public class A { public object M(dynamic d) => d.Y; }\n" if name == "cannot do it" else "public class A { }\n")
    put(f"{at}/App/App.csproj", f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>{tfm}</TargetFramework></PropertyGroup><ItemGroup><ProjectReference Include="../Lib/Lib.csproj" /></ItemGroup></Project>')
    put(f"{at}/App/P.cs", "System.Console.WriteLine(new A());\n")
    put(f"{at}/config/blood-dotnet", "check 0\n" if name == "not asked for" else "check 0\ncsc 1\n")

    def build(mode="explain", server=False):
        e = dict(os.environ, PATH=bin_ + ":" + os.environ["PATH"], XDG_CACHE_HOME=f"{at}/cache", XDG_CONFIG_HOME=f"{at}/config", NuGetAudit="false")
        e.pop("BLOOD_DOTNET", None)
        if mode: e["BLOOD_DOTNET"] = mode
        r = subprocess.run(["dotnet", "build", "App/App.csproj", "-v", "q", *([] if server else ["-p:UseSharedCompilation=false"])], cwd=at, env=e, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def log(): return [l.rstrip("\n").split("\t")[3::3] for l in open(f"{at}/cache/blood-dotnet/log")]

    faults = []
    def want(what, yes, *more):
        if not yes: faults.append(f"{what}: {' '.join(map(str, more)).strip()[-700:]}")
    server = name == "with a server"
    code, out, err = build(server=server)
    want("recorded first", code == 0 and "plan made" in err, out, err)
    edit = {"a warning": "public class A { public void M() { int unused; } }\n", "an error": "public class A { int M() => 1 + ; }\n",
            "cannot do it": "public class A { public object M(dynamic d) => d.X; }\n"}.get(name, "public class A { public int B; }\n")
    put(f"{at}/Lib/A.cs", edit)
    code, out, err = build("" if name == "behind it" else "explain", server)
    said = log()
    if name in ("an edit", "a warning"):
        want("ours did both", code == 0 and ["csc", "2 of 2 compilations"] in said, said, out, err)
        want("Roslyn agrees", err.count("our compiler was right about") == 2, err)
        want("the warning is told", ("CS0168" in out) == (name == "a warning"), out)
    if name == "an error": want("Roslyn tells of it", code == 1 and "CS1525" in out and ["csc", "0 of 1 compilations"] in said, said, out, err)
    if name == "cannot do it": want("Roslyn did one", code == 0 and ["csc", "0 of 1 compilations"] in said, said, out, err)
    if name in ("with a server", "not asked for"): want("left alone", code == 0 and not any(x[0].startswith("csc") for x in said), said, out, err)
    if name == "behind it":
        want("quiet", code == 0 and err == "", out, err)
        until = time.time() + 30
        while time.time() < until and [x[0] for x in log()].count("csc right") < 2: time.sleep(.1)
        want("checked behind it", [x[0] for x in log()].count("csc right") == 2, log())
    if name == "a wrong one":
        want("found", code == 0 and err.count("accel: WRONG") == 2, err)
        want("kept", len(glob.glob(f"{at}/cache/blood-dotnet/wrong/csc-*/roslyn-*.dll")) >= 2, glob.glob(f"{at}/cache/blood-dotnet/wrong/*/*"))
        code, out, err = build()
        want("told again, and replayed", code == 0 and "accel: WRONG" in err and log()[-1][0] in ("csc", "replayed"), log(), err)
        want("Roslyn does them now", ["csc", "0 of 2 compilations"] in log(), log())
        for p in ("Lib", "App"):
            new = open(f"{at}/{p}/obj/Debug/{tfm}/{p}.dll", "rb").read()
            want("as Roslyn has it", new[100] != ord("x") and new == open(f"{at}/App/bin/Debug/{tfm}/{p}.dll", "rb").read(), p)
        want("quiet after that", "WRONG" not in build()[2])
    if name != "an error":
        r = subprocess.run([f"{at}/App/bin/Debug/{tfm}/App"], capture_output=True, text=True, env=dict(os.environ, DOTNET_ROOT=os.path.dirname(os.path.realpath(shutil.which("dotnet")))))
        want("it runs", r.stdout == "A\n", r.stdout, r.stderr)
        # the real one finds nothing to do but what has a time in it
        e = dict(os.environ, BLOOD_DOTNET="off")
        before = {f: open(f, "rb").read() for f in glob.glob(f"{at}/*/bin/**/*.dll", recursive=True)}
        r = subprocess.run(["dotnet", "build", "App/App.csproj", "-v", "q", "--no-incremental"], cwd=at, env=e, capture_output=True, text=True)
        want("the real one makes the same", r.returncode == 0 and all(open(f, "rb").read() == b for f, b in before.items()), [f for f, b in before.items() if open(f, "rb").read() != b], r.stdout)
    return name, faults


names = ["an edit", "a warning", "an error", "cannot do it", "with a server", "not asked for", "behind it", "a wrong one"]
bad = 0
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for name, faults in pool.map(case, names):
        print(f"{'RIGHT' if not faults else 'WRONG'}  {name}")
        for f in faults: print(f"       {f}")
        bad += bool(faults)
print(f"{len(names) - bad} of {len(names)} right")
sys.exit(bad > 0)
