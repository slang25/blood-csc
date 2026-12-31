#!/usr/bin/env python3
"""Checks the stand-in on a small repository with gRPC.

    accel/verify_protos.py FOLDER WORK

FOLDER holds the stand-in (accel/build.sh). In WORK, which must not exist yet, a repository is made: a library with a
service, which imports a file of another folder and one of the package, a client made of the same files, a library that
takes in every `.proto` file below it, one of them without services, and a program. Then these run at the same time, each on
a clone of its own: `verify.py` with edits of the file with the service, of the one that it imports, and of one that is
found, and `verify_adopt.py` for `build` and `run`, and once more one commit further. See verify_made.py for SDK and WORKERS.
"""
from verify_made import EARLY, LATE, commit, new, proj, put, refer, solution, verify

PACKAGES = '<PackageReference Include="Google.Protobuf" Version="3.37.1" /><PackageReference Include="Grpc.Core.Api" Version="2.85.0" /><PackageReference Include="Grpc.Tools" Version="2.86.0" PrivateAssets="all" />'
put("protos/shared/common.proto", 'syntax = "proto3";\npackage shared;\noption csharp_namespace = "Shared";\nmessage Name { string first = 1; }\n')
put("Api/Protos/greet.proto", 'syntax = "proto3";\npackage greet;\nimport "shared/common.proto";\nimport "google/protobuf/empty.proto";\n'
    "service Greeter {\n  rpc Hello (shared.Name) returns (Reply);\n  rpc Ping (google.protobuf.Empty) returns (google.protobuf.Empty);\n}\nmessage Reply { string text = 1; }\n")
put("Api/Api.csproj", proj(new, "", PACKAGES + '<Protobuf Include="Protos/greet.proto" AdditionalImportDirs="../protos" ProtoRoot="Protos" /><Protobuf Include="../protos/shared/common.proto" ProtoRoot="../protos" GrpcServices="None" />'))
put("Api/Impl.cs", "namespace Api;\npublic class Impl : Greet.Greeter.GreeterBase\n{\n    public static string Hello(Shared.Name n) => new Greet.Reply { Text = \"hello \" + n.First }.Text;\n}\n")
put("Client/Client.csproj", proj(new, "", PACKAGES + '<Protobuf Include="../Api/Protos/greet.proto" ProtoRoot="../Api/Protos" AdditionalImportDirs="../protos" GrpcServices="Client" Access="Internal" /><Protobuf Include="../protos/shared/common.proto" ProtoRoot="../protos" GrpcServices="None" Access="Internal" />'))
put("Client/Use.cs", "namespace Client;\npublic class Use { public string Name => nameof(Greet.Greeter.GreeterClient); }\n")
put("Many/Many.csproj", proj(new + ";netstandard2.0", "", PACKAGES + '<Protobuf Include="**/*.proto" />'))
put("Many/one/a b.proto", 'syntax = "proto3";\npackage many;\nmessage One { int32 x = 1; }\n')
put("Many/two/two.proto", 'syntax = "proto3";\npackage many;\nimport "one/a b.proto";\nmessage Two { One one = 1; }\n')
put("App/App.csproj", proj(new, "<OutputType>Exe</OutputType>", refer("Api/Api.csproj", "Client/Client.csproj", "Many/Many.csproj")))
put("App/Program.cs", 'System.Console.WriteLine(Api.Impl.Hello(new Shared.Name { First = "you" }) + " " + new Client.Use().Name + " " + new Many.Two { One = new Many.One { X = 3 } });\n')
solution("App/App.csproj", "Api/Api.csproj", "Client/Client.csproj", "Many/Many.csproj")
commit()

verify({
    "edits of a service": ("verify.py", ["Api/Protos/greet.proto", "All.slnx"], {"STEPS": EARLY}),
    "edits of a service, and commits": ("verify.py", ["Api/Protos/greet.proto", "All.slnx"], {"STEPS": LATE}),
    "edits of a file that is found": ("verify.py", ["Many/one/a b.proto", "All.slnx"], {"STEPS": EARLY}),
    "edits of C#": ("verify.py", ["Api/Impl.cs", "All.slnx"], {"STEPS": "body,public,project,after project,commit,body after commit"}),
    "build": ("verify_adopt.py", ["All.slnx"], {}),
    "build, a commit further": ("verify_adopt.py", ["All.slnx"], {"EDIT": "Api/Impl.cs"}),
    "run": ("verify_adopt.py", ["run", "--project", "App/App.csproj"], {}),
})
