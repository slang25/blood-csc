#!/usr/bin/env python3
"""Checks the stand-in on a small repository with web projects that have static files.

    accel/verify_web.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a library of Razor
components with styles of their own, scripts and static files; two web projects that refer to it, one with pages and a file
that is compressed in more than one piece; and a program that refers to one of them. With SDK 11 each of the two has a key of its own. Then
these run at the same time, each on a clone of its own: `verify.py` with edits of a style, a static file, a page and a
class, and `verify_adopt.py` for `build`, `build` one commit further, and `run`. See verify_made.py for SDK and WORKERS.
"""
from verify_made import EARLY, LATE, commit, new, proj, put, refer, solution, verify


def web(items="", sdk="Web", properties=""):
    return proj(new, "<Nullable>enable</Nullable><ImplicitUsings>enable</ImplicitUsings>" + properties, items).replace("Microsoft.NET.Sdk", "Microsoft.NET.Sdk." + sdk)


put("Parts/Parts.csproj", web('<FrameworkReference Include="Microsoft.AspNetCore.App" />', "Razor"))
put("Parts/_Imports.razor", "@using Microsoft.AspNetCore.Components.Web\n")
put("Parts/Button.razor", "<button class=\"wide\">@Text</button>\n@code { [Parameter] public string Text { get; set; } = \"\"; }\n")
put("Parts/Button.razor.css", ".wide { width: 100%; }\n")
put("Parts/Button.razor.js", "export function press() { return 1; }\n")
put("Parts/Words.cs", "namespace Parts;\npublic static class Words\n{\n    public static string Hello() => \"hello\";\n}\n")
put("Parts/wwwroot/parts.css", "body { margin: 0; }\n")
put("Parts/wwwroot/Parts.lib.module.js", "export function beforeWebStart() { }\n")
# one of its static files is somewhere else
put("Shop/Shop.csproj", web(refer("Parts/Parts.csproj") + '<Content Include="Brand/about.md" Link="wwwroot/about.md" />'))
put("Shop/Brand/about.md", "# About\n")
put("Shop/Program.cs", "var b = WebApplication.CreateBuilder(args);\nb.Services.AddRazorPages();\nvar app = b.Build();\napp.MapStaticAssets();\napp.MapRazorPages();\nConsole.WriteLine(Parts.Words.Hello());\nif (args.Length > 0) app.Run();\n")
put("Shop/Pages/Index.cshtml", "@page\n@model Shop.Pages.IndexModel\n<h1>@Model.Title</h1>\n")
put("Shop/Pages/Index.cshtml.css", "h1 { color: red; }\n")
put("Shop/Pages/Index.cshtml.cs", "using Microsoft.AspNetCore.Mvc.RazorPages;\nnamespace Shop.Pages;\npublic class IndexModel : PageModel\n{\n    public string Title => Parts.Words.Hello();\n}\n")
put("Shop/wwwroot/css/site.css", "h1 { font-size: 2em; }\n")
# compressed in pieces, and not the same if they were of another size
put("Shop/wwwroot/js/long.js", "export const n = `\n" + "".join(f"{i * 7919 % 100003} {i ** 5 % 99991} {i ** 7 % 8191}\n" for i in range(15000)) + "`;\n")
put("Shop/wwwroot/data+more/a b.txt", "text\n")
put("Shop/wwwroot/empty.txt", "")
put("Shop/appsettings.json", "{}\n")
put("Admin/Admin.csproj", web(refer("Parts/Parts.csproj")))
put("Admin/Program.cs", "var app = WebApplication.CreateBuilder(args).Build();\napp.MapGet(\"/\", () => Parts.Words.Hello());\nConsole.WriteLine(\"admin\");\npublic partial class Program { }\n")
put("Admin/wwwroot/admin.css", "p { margin: 0; }\n")
put("Try/Try.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Admin/Admin.csproj")))
put("Try/Program.cs", "System.Console.WriteLine(typeof(Program).Assembly.GetName().Name);\n")
solution("Admin/Admin.csproj", "Parts/Parts.csproj", "Shop/Shop.csproj", "Try/Try.csproj")
commit()

verify({
    "edits of a class": ("verify.py", ["Parts/Words.cs", "All.slnx"], {"STEPS": EARLY}),
    "edits of a class, and commits": ("verify.py", ["Parts/Words.cs", "All.slnx"], {"STEPS": LATE}),
    "edits of a page": ("verify.py", ["Shop/Pages/Index.cshtml.cs", "All.slnx"], {"STEPS": "nothing,body,public,error,mended,commit,body after commit"}),
    "edits of a static file": ("verify.py", ["Shop/wwwroot/css/site.css", "All.slnx"], {"STEPS": "nothing,body,public,touch,new file,edit new file,file gone,commit,body after commit,branch,switch back,as it was"}),
    "edits of a static file from elsewhere": ("verify.py", ["Shop/Brand/about.md", "All.slnx"], {"STEPS": "nothing,public,touch,commit,body after commit"}),
    "edits of a component's style": ("verify.py", ["Parts/Button.razor.css", "All.slnx"], {"STEPS": "nothing,body,public,commit,body after commit,branch,switch back,as it was"}),
    "build": ("verify_adopt.py", ["All.slnx"], {}),
    "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "Parts/Words.cs"}),
    "build, with nothing new": ("verify_adopt.py", ["Admin"], {"EDIT": "-"}),
    "build, with links": ("verify_adopt.py", ["All.slnx"], {"CreateHardLinksForCopyFilesToOutputDirectoryIfPossible": "true", "CreateHardLinksForCopyLocalIfPossible": "true"}),
    "release": ("verify_adopt.py", ["All.slnx", "-c", "Release"], {}),
    "run": ("verify_adopt.py", ["run", "--project", "Shop/Shop.csproj"], {}),
})
