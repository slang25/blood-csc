# blood-csc

A C# compiler written in [Blood](https://blood-lang.org/), designed to run natively with no runtime under it.
It is a new design, not a port of Roslyn, but its output has to be Roslyn's: for 16 real assemblies, Roslyn's
own two among them, it writes the same file byte for byte, and with `/debug:portable` the same PDB.

- [DESIGN.md](DESIGN.md): how it works, what is proven, timings, and what is missing.
- [tools/README.md](tools/README.md): how it is checked against Roslyn.
- [accel/README.md](accel/README.md): a stand-in for `dotnet` that records a `dotnet build` and replays it natively,
  with Roslyn's compiler server for now. [BUILD.md](BUILD.md) is the plan it is part of.

```bash
blood check && blood test
blood build -o csc
./csc @project.rsp /out:Some.dll      # the options and response files of csc
```

Written with Blood 0.0.25. `kinds.blood`, `nodes.blood` and `opcodes.blood` are generated from the sources of
[Roslyn](https://github.com/dotnet/roslyn) (MIT, .NET Foundation and contributors), whose behaviour the rest follows.
