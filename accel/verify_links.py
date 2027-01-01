#!/usr/bin/env python3
"""Checks the stand-in on a small repository in which MSBuild makes hard links instead of copies.

    accel/verify_links.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a library for two
frameworks, one that refers to it and to a package, one in F#, and a program. In `Own` only what a project makes is linked
into its output folder, as Brighter has it; in `All` what it refers to as well, so that one file has a name in many
folders, and the package's own file too. The step `environment` of `verify.py` turns that off. Then these run at the same
time, each on a clone of its own: `verify.py` with edits, commits and branches, and `verify_adopt.py`, once more one commit
further, and once with the packages on another file system (OTHER, /dev/shm), to which nothing can be linked. The checkers
compare which files are one. See verify_made.py for SDK and WORKERS.
"""
import os, shutil, tempfile
from verify_made import EARLY, LATE, commit, new, proj, put, refer, take, verify

OWN = "<CreateHardLinksForCopyFilesToOutputDirectoryIfPossible>true</CreateHardLinksForCopyFilesToOutputDirectoryIfPossible>"
ALL = OWN + "<CreateHardLinksForCopyLocalIfPossible>true</CreateHardLinksForCopyLocalIfPossible><CreateHardLinksForAdditionalFilesIfPossible>true</CreateHardLinksForAdditionalFilesIfPossible>"
# an assembly that is linked once more, one that is copied before another task would link it, and one that is linked then
# all the same
MAY = 'UseHardlinksIfPossible="$(CreateHardLinksForCopyFilesToOutputDirectoryIfPossible)"'
COPY = '<Copy SourceFiles="@(IntermediateAssembly->\'%(FullPath)\')" DestinationFiles="$(OutDir)twice/{}.dll" SkipUnchangedFiles="true" {} />'
TWICE = f'<Target Name="Twice" AfterTargets="CopyFilesToOutputDirectory">{COPY.format("linked", MAY)}{COPY.format("copied", "")}{COPY.format("copied", MAY)}{COPY.format("relinked", "")}{COPY.format("relinked", MAY).replace("true", "false")}</Target>'
# the reference assembly as any other file
REFERENCE = f'<Target Name="Reference" AfterTargets="CopyFilesToOutputDirectory">{COPY.format("reference", MAY).replace("@(IntermediateAssembly", "@(IntermediateRefAssembly")}</Target>'
# turned off: what is linked stays so until it is copied again, and the first edit after that is still recorded
OFF = "project,after project,environment,body in environment,body again there,lost output there,environment back"
COMMITS = LATE[LATE.index("commit,"):]
for d, properties in (("Own", OWN), ("All", ALL)):
    put(f"{d}/Directory.Build.props", f"<Project><PropertyGroup Condition=\"'$(Product)' != 'Other'\">{properties}</PropertyGroup></Project>\n")
    put(f"{d}/Core/Core.csproj", proj(f"{new};netstandard2.0", "<LangVersion>latest</LangVersion><GenerateDocumentationFile>true</GenerateDocumentationFile>", '<None Include="note.txt;empty.txt;alike.txt" CopyToOutputDirectory="PreserveNewest" /><Content Include="always.txt" CopyToOutputDirectory="Always" />').replace("</Project>", TWICE + "</Project>"))
    put(f"{d}/Core/note.txt", "note\n")
    put(f"{d}/Core/alike.txt", "note\n")
    put(f"{d}/Core/empty.txt", "")
    put(f"{d}/Core/always.txt", "always\n")
    put(f"{d}/Core/Sum.cs", "namespace Core;\n/// <summary>Sum</summary>\npublic static class Sum\n{\n    /// <summary>Of</summary>\n    public static int Of(int a, int b) => a + b;\n}\n")
    put(f"{d}/Use/Use.csproj", proj(new, "", refer("Core/Core.csproj") + '<PackageReference Include="Newtonsoft.Json" Version="13.0.4" />'))
    put(f"{d}/Use/Twice.cs", "namespace Use;\npublic static class Twice\n{\n    public static string Of(int a) => Newtonsoft.Json.JsonConvert.SerializeObject(Core.Sum.Of(a, a));\n}\n")
    put(f"{d}/Sharp/Sharp.fsproj", proj(new, "", take("Math.fs") + refer("Core/Core.csproj")).replace("</Project>", REFERENCE + "</Project>"))
    put(f"{d}/Sharp/Math.fs", "module Sharp.Math\nlet four () = Core.Sum.Of(2, 2)\n")
    put(f"{d}/App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Use/Use.csproj", "Sharp/Sharp.fsproj")))
    put(f"{d}/App/Program.cs", "System.Console.WriteLine(Use.Twice.Of(2) + Sharp.Math.four());\n")
    put(f"{d}.slnx", "<Solution>" + "".join(f'<Project Path="{d}/{p}/{p}.{"fs" if p == "Sharp" else "cs"}proj" />' for p in ("App", "Core", "Sharp", "Use")) + "</Solution>\n")
commit()

other = tempfile.mkdtemp(prefix="verify-links", dir=os.environ.pop("OTHER", "/dev/shm"))
try:
    verify({
        "edits where some is linked": ("verify.py", ["Own/Core/Sum.cs", "Own.slnx"], {"STEPS": EARLY}),
        "edits where all is linked": ("verify.py", ["All/Core/Sum.cs", "All.slnx"], {"STEPS": EARLY}),
        "no links where some was": ("verify.py", ["Own/Core/Sum.cs", "Own.slnx"], {"STEPS": OFF}),
        "no links where all was": ("verify.py", ["All/Core/Sum.cs", "All.slnx"], {"STEPS": OFF}),
        "no links in F#": ("verify.py", ["All/Sharp/Math.fs", "All.slnx"], {"STEPS": OFF}),
        "commits where some is linked": ("verify.py", ["Own/Core/Sum.cs", "Own.slnx"], {"STEPS": COMMITS}),
        "commits where all is linked": ("verify.py", ["All/Core/Sum.cs", "All.slnx"], {"STEPS": COMMITS}),
        "edits of F#": ("verify.py", ["All/Sharp/Math.fs", "All.slnx"], {"STEPS": "nothing,body,public,error,mended,lost output,commit,body after commit"}),
        "build where some is linked": ("verify_adopt.py", ["Own.slnx"], {}),
        "build": ("verify_adopt.py", ["All.slnx"], {}),
        "build where some is linked, a commit further": ("verify_adopt.py", ["Own.slnx"], {"EDIT": "Own/Core/Sum.cs"}),
        "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "All/Core/Sum.cs"}),
        "run": ("verify_adopt.py", ["run", "--project", "All/App/App.csproj"], {}),
        "build, packages elsewhere": ("verify_adopt.py", ["All.slnx"], {"NUGET_PACKAGES": other}),
    })
finally:
    shutil.rmtree(other)
