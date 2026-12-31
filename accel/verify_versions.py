#!/usr/bin/env python3
"""Checks the stand-in on a small repository that gets its versions from Nerdbank.GitVersioning.

    accel/verify_versions.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository with a few commits is made: a
library for two frameworks, one that refers to it, and a program, all with the version of the checkout, which is for the
public on its main branch only; one with a version of its own that only counts the commits in its folder and has the number
in what comes after the hyphen; one in F#; one that is packed; and one with parts of the version in it. Then these run at the same time, each on a clone of its
own: `verify.py` with edits, commits and branches, and `verify_adopt.py` for `build` and `run`, and once more one commit
further. NBGV is the version of the package (3.10.94). See verify_made.py for SDK and WORKERS.
"""
import os, subprocess
from verify_made import EARLY, LATE, commit, new, proj, put, refer, repo, solution, verify

nbgv = os.environ.get("NBGV", "3.10.94")
put("version.json", '{ "version": "1.2-beta", "publicReleaseRefSpec": ["^refs/heads/(main|master)$"] }\n')
put("Directory.Build.props", '<Project><ItemGroup><PackageReference Include="Nerdbank.GitVersioning" Version="%s" PrivateAssets="all" /></ItemGroup></Project>\n' % nbgv)
put("Core/Core.csproj", proj(f"{new};netstandard2.0", "<LangVersion>latest</LangVersion>"))
put("Core/Sum.cs", "namespace Core;\npublic static class Sum\n{\n    public static int Of(int a, int b) => a + b;\n    public static string Version => ThisAssembly.AssemblyInformationalVersion + ThisAssembly.GitCommitDate.Ticks;\n}\n")
put("Use/Use.csproj", proj(new, "<DebugType>embedded</DebugType>", refer("Core/Core.csproj")))
put("Use/Twice.cs", "namespace Use;\npublic static class Twice\n{\n    public static int Of(int a) => Core.Sum.Of(a, a);\n}\n")
put("Own/version.json", '{ "version": "3.0.0-preview.{height}", "pathFilters": ["."], "publicReleaseRefSpec": ["^refs/heads/(main|master)$"] }\n')
put("Own/Own.csproj", proj(new, "<ProduceReferenceAssembly>false</ProduceReferenceAssembly>"))
put("Own/Same.cs", "namespace Own;\npublic static class Same\n{\n    public static int Of(int a) => a;\n}\n")
# newer F# does not take the source that the package wrote before 3.8
put("Sharp/Sharp.fsproj", proj(new, "<LangVersion>8.0</LangVersion>" if nbgv.startswith("3.7.") else "", '<Compile Include="A.fs" />'))
put("Sharp/A.fs", "module Sharp.A\nlet one = 1\n")
put("Packed/Packed.csproj", proj(new, "<GeneratePackageOnBuild>true</GeneratePackageOnBuild>", refer("Own/Own.csproj")))
put("Packed/P.cs", "namespace Packed;\npublic static class P { public static int Q => Own.Same.Of(1); }\n")
put("App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Use/Use.csproj", "Own/Own.csproj", "Sharp/Sharp.fsproj")))
put("App/Program.cs", "System.Console.WriteLine(Use.Twice.Of(2) + Own.Same.Of(Sharp.A.one) + Core.Sum.Version);\n")
solution("App/App.csproj", "Core/Core.csproj", "Own/Own.csproj", "Sharp/Sharp.fsproj", "Use/Use.csproj")
put("Packed.slnx", '<Solution><Project Path="Packed/Packed.csproj" /><Project Path="Own/Own.csproj" /></Solution>\n')
put("Parted/version.json", '{ "version": "3.0.0-preview.{height}", "publicReleaseRefSpec": ["^refs/heads/(main|master)$"] }\n')
put("Parted/Parted.csproj", proj(new).replace("</Project>", """<Target Name="Say" AfterTargets="GetBuildVersion"><ItemGroup>
<AssemblyAttribute Include="System.Reflection.AssemblyMetadataAttribute"><_Parameter1>Public</_Parameter1><_Parameter2>$(PublicRelease)</_Parameter2></AssemblyAttribute>
<AssemblyAttribute Include="System.Reflection.AssemblyMetadataAttribute"><_Parameter1>Number</_Parameter1><_Parameter2>$(BuildVersionSimple)$(SemVerBuildSuffix)</_Parameter2></AssemblyAttribute>
</ItemGroup></Target></Project>"""))
put("Parted/Same.cs", "namespace Parted;\npublic static class Same\n{\n    public static int Of(int a) => a;\n}\n")
put("Parted.slnx", '<Solution><Project Path="Parted/Parted.csproj" /></Solution>\n')
commit()
for i in range(3):
    put(f"Own/{i}.txt", "a\n")
    for a in (["add", "-A"], ["commit", "-qm", "more"]):
        subprocess.run(["git", "-C", repo, "-c", "user.name=v", "-c", "user.email=v@localhost", *a], check=True, capture_output=True)

verify({
    "edits": ("verify.py", ["Core/Sum.cs", "All.slnx"], {"STEPS": EARLY}),
    "edits, commits and branches": ("verify.py", ["Core/Sum.cs", "All.slnx"], {"STEPS": LATE}),
    "commits to one that counts its own": ("verify.py", ["Own/Same.cs", "All.slnx"], {"STEPS": "nothing,body,commit,body after commit,branch,switch back,as it was"}),
    "commits to one that is packed": ("verify.py", ["Own/Same.cs", "Packed.slnx"], {"STEPS": "nothing,body,public,commit,body after commit,branch,switch back"}),
    "commits to one that writes parts of it down": ("verify.py", ["Parted/Same.cs", "Parted.slnx"], {"STEPS": "nothing,body,commit,body after commit,branch,switch back"}),
    "build": ("verify_adopt.py", ["All.slnx"], {}),
    "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "Core/Sum.cs"}),
    "build of one that is packed": ("verify_adopt.py", ["Packed.slnx"], {}),
    "run": ("verify_adopt.py", ["run", "--project", "App/App.csproj"], {}),
})
