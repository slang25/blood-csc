#!/usr/bin/env python3
"""Checks the stand-in on a small repository in which C# and F# refer to each other.

    accel/verify_fsharp.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a C# library, an F# library for two frameworks on
top of it with texts, resources, documentation and warnings, one that is optimized and signed, a C# and an F# program,
and F# tests. Then these run at the same time, each on a clone of its own: `verify.py` with edits of an F# source and of
the C# one, `verify_adopt.py` for `build`, `test` and `run`, and once more one commit further.
SDK chooses the version (11.0.101), and WORKERS (8) how many run at the same time.
"""
import concurrent.futures, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
tool, work = map(os.path.abspath, sys.argv[1:3])
sdk = os.environ.get("SDK", "11.0.101")
new = f"net{sdk.split('.')[0]}.0"
repo = work + "/repo"
RESX = """<?xml version="1.0" encoding="utf-8"?>
<root>
  <resheader name="resmimetype"><value>text/microsoft-resx</value></resheader>
  <resheader name="version"><value>2.0</value></resheader>
  <resheader name="reader"><value>System.Resources.ResXResourceReader, System.Windows.Forms</value></resheader>
  <resheader name="writer"><value>System.Resources.ResXResourceWriter, System.Windows.Forms</value></resheader>
  <data name="Hello"><value>hello</value></data>
</root>
"""


def put(path, text):
    os.makedirs(os.path.dirname(f"{repo}/{path}") or repo, exist_ok=True)
    with open(f"{repo}/{path}", "w") as f:
        f.write(text)


def proj(framework, properties="", items=""):
    which = "TargetFrameworks" if ";" in framework else "TargetFramework"
    return f'<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup><{which}>{framework}</{which}>{properties}</PropertyGroup>\n  <ItemGroup>{items}</ItemGroup>\n</Project>\n'


def refer(*to): return "".join(f'<ProjectReference Include="../{t}" />' for t in to)
def take(*files): return "".join(f'<Compile Include="{f}" />' for f in files)
def git(*a): subprocess.run(["git", "-C", repo, "-c", "user.name=v", "-c", "user.email=v@localhost", *a], check=True, capture_output=True)


os.makedirs(repo)
put("global.json", '{"sdk":{"version":"%s","rollForward":"disable"},"test":{"runner":"Microsoft.Testing.Platform"}}' % sdk)
put(".gitignore", "bin/\nobj/\n")
put("Lib/Lib.csproj", proj("netstandard2.0"))
put("Lib/Calc.cs", "namespace Lib\n{\n    public class Calc { public int Add(int a, int b) => a + b; }\n}\n")
put("Core/Core.fsproj", proj(new + ";netstandard2.0", "<GenerateDocumentationFile>true</GenerateDocumentationFile><OtherFlags>--warnon:1182 --nowarn:3370</OtherFlags><DefineConstants>$(DefineConstants);A B</DefineConstants>",
    take("A b.fs", "Texts.fsi", "Texts.fs") + '<EmbeddedResource Include="a text.txt" />' + refer("Lib/Lib.csproj")))
put("Core/A b.fs", "module Core.A\n\n/// Twice.\nlet twice x = Lib.Calc().Add(x, x)\nlet warned (x: int) =\n    let unused = 1\n    x\n")
put("Core/Texts.fsi", "module Core.Texts\n\nval four: int -> int\n")
put("Core/Texts.fs", "module Core.Texts\n\nlet hidden = 1\nlet four x = A.twice (A.twice x)\nlet where = __SOURCE_DIRECTORY__\n")
put("Core/a text.txt", "text\n")
put("Core/Names.resx", RESX)
put("Fast/Fast.fsproj", proj(new, "<Optimize>true</Optimize><DebugType>embedded</DebugType><SignAssembly>true</SignAssembly><PublicSign>true</PublicSign><AssemblyOriginatorKeyFile>../key.snk</AssemblyOriginatorKeyFile><WarningLevel>5</WarningLevel><Nullable>enable</Nullable>",
    take("Fast.fs")))
put("Fast/Fast.fs", "namespace Fast\n\ntype Shape =\n    | Circle of float\n    | Square of float\n\nmodule Shapes =\n    let inline area s = match s with Circle r -> r * r * 3.0 | Square a -> a * a\n    let first (s: Shape option) = match s with Some x -> area x\n")
put("App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Core/Core.fsproj", "Fast/Fast.fsproj")))
put("App/Program.cs", 'System.Console.WriteLine(Core.Texts.four(3) + " " + Fast.Shapes.area(Fast.Shape.NewSquare(2)));\n')
put("FApp/FApp.fsproj", proj(new, "<OutputType>Exe</OutputType>", take("Program.fs") + refer("Core/Core.fsproj", "Fast/Fast.fsproj")))
put("FApp/Program.fs", '[<EntryPoint>]\nlet main args = printfn "%d %f %A" (Core.Texts.four 5) (Fast.Shapes.area (Fast.Circle 1.0)) args; 0\n')
put("Tests/Tests.fsproj", proj(new, "<OutputType>Exe</OutputType>", take("Tests.fs") + '<PackageReference Include="xunit.v3" Version="4.0.4" />' + refer("Core/Core.fsproj")))
put("Tests/Tests.fs", "module Checks\n\nopen Xunit\n\n[<Fact>]\nlet ``four times`` () = Assert.Equal(12, Core.Texts.four 3)\n")
put("All.slnx", "<Solution>" + "".join(f'<Project Path="{p}" />' for p in ("App/App.csproj", "Core/Core.fsproj", "FApp/FApp.fsproj", "Fast/Fast.fsproj", "Lib/Lib.csproj", "Tests/Tests.fsproj")) + "</Solution>\n")
rsa = subprocess.run(["openssl", "genrsa", "-traditional", "1024"], capture_output=True, check=True).stdout
modulus = subprocess.run(["openssl", "rsa", "-noout", "-modulus"], input=rsa, capture_output=True, check=True).stdout.decode().split("=")[1].strip()
# a public key as `sn -p` writes it: what a public signature needs
blob = bytes([6, 2, 0, 0, 0, 0x24, 0, 0]) + b"RSA1" + (1024).to_bytes(4, "little") + (65537).to_bytes(4, "little") + bytes.fromhex(modulus)[::-1]
with open(repo + "/key.snk", "wb") as f:
    f.write(bytes([0, 0x24, 0, 0, 4, 0x80, 0, 0]) + len(blob).to_bytes(4, "little") + blob)
git("init", "-q")
git("add", "-A")
git("commit", "-qm", "one")

env = dict(os.environ, NuGetAudit="false", WORK=work)
jobs = {
    "edits of F#": ["verify.py", tool, "CLONE", "Core/A b.fs", "All.slnx"],
    "edits of F#, and commits": ["verify.py", tool, "CLONE", "Core/A b.fs", "All.slnx"],
    "edits of C#": ["verify.py", tool, "CLONE", "Lib/Calc.cs", "All.slnx"],
    "edits of C#, and commits": ["verify.py", tool, "CLONE", "Lib/Calc.cs", "All.slnx"],
    "build": ["verify_adopt.py", tool, "CLONE", "CLONE.w", "All.slnx"],
    "build, a commit further": ["verify_adopt.py", tool, "CLONE", "CLONE.w", "All.slnx"],
    "test": ["verify_adopt.py", tool, "CLONE", "CLONE.w", "test", "--solution", "All.slnx"],
    "run": ["verify_adopt.py", tool, "CLONE", "CLONE.w", "run", "--project", "FApp/FApp.fsproj", "--", "x"],
}


# the two halves of what `verify.py` does
EARLY = "nothing,body,body again,public,touch,error,error again,mended,lost output,new file,edit new file,file gone,settings"
LATE = "project,after project,environment,environment back,commit,body after commit,branch,switch back,as it was"


def do(name):
    clone = work + "/" + "".join(c for c in name if c.isalnum())
    subprocess.run(["git", "clone", "-q", repo, clone], check=True)
    with open(clone + ".txt", "w") as out:
        code = subprocess.run([sys.executable, "-u", here + "/" + jobs[name][0], *[a.replace("CLONE", clone) for a in jobs[name][1:]]], stdout=out, stderr=subprocess.STDOUT,
            env=dict(env, STEPS=LATE if "commits" in name else EARLY) if "edits" in name else dict(env, EDIT="Core/A b.fs") if "commit" in name else env).returncode
    return name, code, clone + ".txt"


bad = 0
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("WORKERS", "8"))) as pool:
    for name, code, log in pool.map(do, jobs):
        print(f"{'right' if code == 0 else 'WRONG'}  {name}  ({log})", flush=True)
        bad += code != 0
print("RIGHT" if not bad else f"{bad} WRONG")
sys.exit(bool(bad))
