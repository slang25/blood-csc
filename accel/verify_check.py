#!/usr/bin/env python3
"""Checks that a build that is checked by the real `dotnet` is found right when it is, and wrong when it is not.

    accel/verify_check.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, each case gets a repository of its own, all
at the same time. SDK chooses the version (11.0.101).
"""
import concurrent.futures, os, subprocess, sys

tool, work = map(os.path.abspath, sys.argv[1:3])
sdk = os.environ.get("SDK", "11.0.101")
tfm = f"net{sdk.split('.')[0]}.0"
if os.path.exists(work): sys.exit(f"{work} is there already")


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: f.write(text)


def case(name):
    at = f"{work}/{name.replace(' ', '-')}"
    extra = "<Deterministic>false</Deterministic>" if name == "never the same" else ""
    put(f"{at}/global.json", '{"sdk":{"version":"%s","rollForward":"disable"}}' % sdk)
    put(f"{at}/Lib/Lib.csproj", f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>{tfm}</TargetFramework>{extra}</PropertyGroup></Project>')
    put(f"{at}/Lib/A.cs", "public class A { }\n")
    if name == "another order":
        # its generator goes by the order of a hash: another in each process, and the same for as long as a compiler server lives
        put(f"{at}/Lib/Lib.csproj", '<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>netstandard2.0</TargetFramework><LangVersion>latest</LangVersion></PropertyGroup><ItemGroup><PackageReference Include="PolySharp" Version="1.17.1" PrivateAssets="all" /></ItemGroup></Project>')
    put(f"{at}/App/App.csproj", f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>{tfm}</TargetFramework>{extra}</PropertyGroup><ItemGroup><ProjectReference Include="../Lib/Lib.csproj" /></ItemGroup></Project>')
    put(f"{at}/App/P.cs", "System.Console.WriteLine(new A());\n")
    config = f"{at}/config"
    if name == "elsewhere": put(f"{config}/blood-dotnet", f"in {work}/nowhere\n")
    if name == "one in one": put(f"{config}/blood-dotnet", f"in {at}\ncheck 1\n")

    def build(mode):
        e = dict(os.environ, PATH=tool + ":" + os.environ["PATH"], XDG_CACHE_HOME=f"{at}/cache", XDG_CONFIG_HOME=config, NuGetAudit="false")
        e.pop("BLOOD_DOTNET", None)
        if mode: e["BLOOD_DOTNET"] = mode
        r = subprocess.run(["dotnet", "build", "App/App.csproj", "-v", "q"], cwd=at, env=e, capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def log(): return [l.split("\t")[3] for l in open(f"{at}/cache/blood-dotnet/log")] if os.path.exists(f"{at}/cache/blood-dotnet/log") else []

    lib = f"{at}/App/bin/Debug/{tfm}/Lib.dll"
    faults = []
    def want(what, yes):
        if not yes: faults.append(what)
    code, out, err = build("" if name == "elsewhere" else "explain")
    quiet = log() == []
    if name == "elsewhere":
        want("unless asked by hand", "plan made" in build("explain")[2])
        want(f"it is left alone: {code}, {out.strip()[-600:]}", code == 0 and "accel" not in err and quiet and os.path.exists(lib))
        return name, [f"{x}: {err.strip()}" for x in faults]
    want("recorded first", code == 0 and "plan made" in err)
    if name in ("nothing changed", "never the same", "one in one"):
        code, _, err = build("" if name == "one in one" else "check")
        want("right", code == 0 and ("accel" not in err if name == "one in one" else "checked by the real dotnet: right" in err) and log()[-1] == "checked")
    if name in ("an edit", "never the same"):
        put(f"{at}/Lib/A.cs", "public class A { public int B; }\n")
        code, _, err = build("check")
        want("right after an edit", code == 0 and "checked by the real dotnet: right" in err)
        code, _, err = build("explain")
        want("still replayed after that", code == 0 and "replayed in" in err)
    if name == "an error":
        put(f"{at}/Lib/A.cs", "public class A { nothing x; }\n")
        code, _, err = build("check")
        want("right that it fails", code == 1 and "checked by the real dotnet: right" in err)
    if name == "another order":
        # as if another server had made it
        for f in (lib, f"{at}/Lib/obj/Debug/netstandard2.0/Lib.dll", f"{at}/Lib/bin/Debug/netstandard2.0/Lib.dll"):
            s = os.stat(f)
            with open(f, "r+b") as o: o.seek(s.st_size // 2); b = o.read(1)[0]; o.seek(s.st_size // 2); o.write(bytes([b ^ 1]))
            os.utime(f, ns=(s.st_atime_ns, s.st_mtime_ns))
        code, _, err = build("check")
        want("not called wrong", code == 0 and "checked by the real dotnet: right" in err and log()[-1] == "checked")
    if name == "wrong":
        good = open(lib, "rb").read()
        s = os.stat(lib)
        with open(lib, "r+b") as f: f.seek(len(good) // 2); f.write(bytes([good[len(good) // 2] ^ 1]))
        os.utime(lib, ns=(s.st_atime_ns, s.st_mtime_ns))
        code, _, err = build("check")
        want("found wrong", code == 0 and "WRONG" in err and lib in err and log()[-1] == "wrong")
        want("mended", open(lib, "rb").read() == good)
        want("what was wrong is kept", any("plan" in fs for _, _, fs in os.walk(f"{at}/cache/blood-dotnet/wrong")))
        code, _, err = build("explain")
        want("recorded after that", code == 0 and "recording" in err)
    else:
        want("nothing is kept", not os.path.exists(f"{at}/cache/blood-dotnet/wrong") or os.listdir(f"{at}/cache/blood-dotnet/wrong") == [])
    return name, [f"{x}: {err.strip()}" for x in faults]


bad = 0
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    for name, faults in pool.map(case, ["nothing changed", "an edit", "an error", "never the same", "another order", "wrong", "one in one", "elsewhere"]):
        print(f"{'WRONG' if faults else 'right'}  {name}" + "".join(f"\n       not so: {x}" for x in faults), flush=True)
        bad += bool(faults)
print("RIGHT" if not bad else f"{bad} WRONG")
sys.exit(bool(bad))
