#!/usr/bin/env python3
"""Checks the stand-in on a small repository whose documents the package MarkdownSnippets keeps up with every build.

    accel/verify_quotes.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a library that has the
package, with a source that a document quotes a piece of, one that is quoted as a whole, and one that is not quoted; a
program that refers to it; and documents that ask for those, for a text and for another document. Then these run at the same
time, each on a clone of its own: `verify.py` with edits of each of those files, and `verify_adopt.py` for `build` and
`run`, and once more one commit further. VERSION is that of the package (31.0.0, which needs SDK 11; 29.0.0 for SDK 10). See verify_made.py for SDK and WORKERS.
"""
import os, subprocess
from verify_made import EARLY, LATE, commit, new, proj, put, refer, repo, solution, verify

put("mdsnippets.json", '{ "Convention": "InPlaceOverwrite" }\n')
put("Lib/Lib.csproj", proj(new, "<LangVersion>latest</LangVersion>", f'<PackageReference Include="MarkdownSnippets.MsBuild" Version="{os.environ.get("VERSION", "31.0.0")}" PrivateAssets="all" />'))
put("Lib/Plain.cs", "namespace Lib;\npublic static class Plain\n{\n    #region Not a name to ask for\n    public static int Of(int a) => a;\n    #endregion\n}\n")
put("Lib/Piece.cs", "namespace Lib;\npublic static class Piece\n{\n    // begin-snippet: Piece\n    public static int Of(int a) => a + 1;\n    // end-snippet\n}\n")
put("Lib/Whole.cs", "namespace Lib;\npublic static class Whole\n{\n    public static int Of(int a) => a + 2;\n}\n")
put("App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Lib/Lib.csproj")))
put("App/Program.cs", "System.Console.WriteLine(Lib.Plain.Of(1) + Lib.Piece.Of(2) + Lib.Whole.Of(3));\n")
put("docs/part.include.md", "A part.\n")
put("docs/said.txt", "said\n")
put("docs/other.md", "# Other\n\nQuotes nothing.\n")
# the project beside it, for `verify.py`
put("Lib/readme.md", "# Lib\n\ntoc\n\n## One\n\nsnippet: Piece\n\n## Two\n\nsnippet: Whole.cs\n\ninclude: part\n\ninclude: docs/said.txt\n")
solution("App/App.csproj", "Lib/Lib.csproj")
# as in a real repository, the documents that are committed are those that a build leaves
subprocess.run(["dotnet", "build", "All.slnx", "-v", "q", "--nologo"], cwd=repo, env=dict(os.environ, BLOOD_DOTNET="off", NuGetAudit="false"), check=True, capture_output=True)
commit()

verify({
    "edits of what is not quoted": ("verify.py", ["Lib/Plain.cs", "All.slnx"], {"STEPS": EARLY}),
    "edits of what is not quoted, and commits": ("verify.py", ["Lib/Plain.cs", "All.slnx"], {"STEPS": LATE}),
    "edits of a source with a piece": ("verify.py", ["Lib/Piece.cs", "All.slnx"], {"STEPS": "nothing,body,body again,public,error,mended,lost output,commit,as it was"}),
    "edits of a source that is quoted": ("verify.py", ["Lib/Whole.cs", "All.slnx"], {"STEPS": "nothing,body,body again,public,error,mended,commit,body after commit"}),
    "edits of a document": ("verify.py", ["Lib/readme.md", "All.slnx"], {"STEPS": "nothing,body,body again,public,commit,body after commit,as it was"}),
    "build": ("verify_adopt.py", ["All.slnx"], {}),
    "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "Lib/Plain.cs"}),
    "run": ("verify_adopt.py", ["run", "--project", "App/App.csproj"], {}),
}, remote="https://github.com/someone/thing.git")
