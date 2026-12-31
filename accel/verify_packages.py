#!/usr/bin/env python3
"""Checks the stand-in on a small repository whose projects are packed with every build.

    accel/verify_packages.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a library for two
frameworks with symbols, a readme and other files in its package, which names the branch; one that refers to it, whose
package is checked by the SDK and warned of; one for two frameworks that is checked, where a change to what it offers has to
be recorded; an analyzer, which is packed in another folder; and a program that is not packed. Then these run at the same
time, each on a clone of its own: `verify.py` with edits of the first three and of the readme, and `verify_adopt.py` for
`build` and `run`, and once more one commit further. See verify_made.py for SDK and WORKERS.
"""
from verify_made import EARLY, LATE, commit, new, proj, put, refer, solution, verify

PACK = "<LangVersion>latest</LangVersion><GeneratePackageOnBuild>true</GeneratePackageOnBuild><PublishRepositoryUrl>true</PublishRepositoryUrl>"
put("Core/Core.csproj", proj(f"{new};netstandard2.0", PACK + "<PackageReadmeFile>README.md</PackageReadmeFile><IncludeSymbols>true</IncludeSymbols><SymbolPackageFormat>snupkg</SymbolPackageFormat><GenerateDocumentationFile>true</GenerateDocumentationFile>",
    '<None Include="README.md" Pack="true" PackagePath="/" /><None Include="build/**" Pack="true" PackagePath="build" /><PackageReference Include="Newtonsoft.Json" Version="13.0.4" />'))
put("Core/README.md", "# Core\n")
put("Core/build/Core.props", "<Project />\n")
put("Core/Sum.cs", "namespace Core;\n/// <summary>Sum</summary>\npublic static class Sum\n{\n    /// <summary>Of</summary>\n    public static int Of(int a, int b) => a + b;\n}\n")
# larger than the pieces in which files are read
put("Core/Long.cs", "namespace Core;\ninternal static class Long\n{\n" + "".join(f'    internal static string M{i}() => "{i * 7919 % 100003} {i ** 5 % 99991}";\n' for i in range(4000)) + "}\n")
put("Use/Use.csproj", proj(new, PACK + "<EnablePackageValidation>true</EnablePackageValidation><DebugType>embedded</DebugType>", refer("Core/Core.csproj") + '<PackageReference Include="Newtonsoft.Json" Version="13.0.5-beta1" />'))
put("Use/Twice.cs", "namespace Use;\npublic static class Twice\n{\n    public static int Of(int a) => Core.Sum.Of(a, a);\n}\n")
put("Both/Both.csproj", proj(f"{new};netstandard2.0", PACK + "<EnablePackageValidation>true</EnablePackageValidation>"))
put("Both/Same.cs", "namespace Both;\npublic static class Same\n{\n    public static int Of(int a) => a;\n}\n")
put("Rules/Rules.csproj", proj("netstandard2.0", PACK + "<IncludeBuildOutput>false</IncludeBuildOutput><DevelopmentDependency>true</DevelopmentDependency><NoWarn>$(NoWarn);NU5128</NoWarn>", '<None Include="$(OutputPath)/$(AssemblyName).dll" Pack="true" PackagePath="analyzers/dotnet/cs" Visible="false" />'))
put("Rules/Rule.cs", "namespace Rules;\npublic static class Rule { }\n")
put("App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Use/Use.csproj", "Both/Both.csproj")))
put("App/Program.cs", "System.Console.WriteLine(Use.Twice.Of(2) + Both.Same.Of(3));\n")
solution("App/App.csproj", "Both/Both.csproj", "Core/Core.csproj", "Rules/Rules.csproj", "Use/Use.csproj")
commit()

verify({
    "edits of a library": ("verify.py", ["Core/Sum.cs", "All.slnx"], {"STEPS": EARLY}),
    "edits of a library, and commits": ("verify.py", ["Core/Sum.cs", "All.slnx"], {"STEPS": LATE}),
    "edits of one that is checked": ("verify.py", ["Use/Twice.cs", "All.slnx"], {"STEPS": "nothing,body,public,error,mended,lost output,commit,body after commit"}),
    "edits of one that is checked for two frameworks": ("verify.py", ["Both/Same.cs", "All.slnx"], {"STEPS": "nothing,body,public,error,mended,branch,body after commit"}),
    "edits of a readme": ("verify.py", ["Core/README.md", "All.slnx"], {"STEPS": "nothing,body,body again,public,commit,body after commit,as it was"}),
    "build": ("verify_adopt.py", ["All.slnx"], {}),
    "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "Core/Sum.cs"}),
    "run": ("verify_adopt.py", ["run", "--project", "App/App.csproj"], {}),
}, remote="https://github.com/someone/thing.git")
