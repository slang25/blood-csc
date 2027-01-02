# blood-csc

A C# compiler written in [Blood](https://blood-lang.org/), designed to run natively with no runtime under it.
It is a new design, not a port of Roslyn, but its output has to be Roslyn's: for 16 real assemblies, Roslyn's
own two among them, it writes the same file byte for byte, in Release and in Debug, and with `/debug:portable` the same PDB.

- [DESIGN.md](DESIGN.md): how it works, what is proven, timings, and what is missing.
- [tools/README.md](tools/README.md): how it is checked against Roslyn.
- [accel/README.md](accel/README.md): a stand-in for `dotnet` that records a `dotnet build` and replays it natively,
  with Roslyn's compiler server, or with this compiler where no server is wanted. [BUILD.md](BUILD.md) is the plan it is part of, and says what comes next.

```bash
blood check && blood test
host/build.sh out                       # the compiler, and beside it what runs analyzers and generators
out/csc @project.rsp /out:Some.dll      # the options and response files of csc
host/aot/build.py out project.rsp       # optional, takes minutes: its analyzers and generators as machine code
```

`blood build -o csc` is enough for projects without analyzers and generators. With them, a .NET SDK of 9.0.200 or later has to be there.

| Folder | What is in it |
|---|---|
| `.` | the command line, and compiling bodies on all threads |
| `syntax/` | the lexer, the parser, token and node kinds, names |
| `symbols/` | types and members, from references and from source, and finding them |
| `bind/` | what statements and expressions mean: calls, conversions, lambdas, patterns |
| `check/` | what is wrong beyond that: declarations, flow; `null/` for nullable warnings, `escape/` for ref safety |
| `lower/` | from what the source says to what the emitter knows: closures, iterators, async, spilling |
| `emit/` | instructions, their layout, and debug points |
| `write/` | the assembly and the PDB as bytes: rows, attributes, signatures |
| `report/` | error codes, and how messages are worded and shown |
| `host/` | running analyzers and source generators: .NET inside this process, a server, or compiled ahead of time (`aot/`) |
| `accel/` | the stand-in for `dotnet`, a program of its own |
| `tools/` | how it is all checked against Roslyn, and the generators |

The folders are for people: a file's `namespace` does not follow from where it is.

Written with Blood 0.0.30, which `package.blood` pins. `syntax/kinds.blood`, `syntax/nodes.blood`, `emit/opcodes.blood` and `report/errors.blood` are generated from the sources of
[Roslyn](https://github.com/dotnet/roslyn) (MIT, .NET Foundation and contributors), whose behaviour the rest follows.
