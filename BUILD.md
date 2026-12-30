# A fast `dotnet build`

Status: 29 December 2026. **Milestone 1 is built**: a stand-in for `dotnet` in [accel](accel/README.md) that records and replays `dotnet build`. The rest is a proposal, backed by throwaway experiments in [tools/build](tools/build/README.md).

## Milestone 1: the gate is met

[verify.py](accel/verify.py) makes 23 kinds of change to a clone, one after another, and builds each with `dotnet` and with the stand-in. **On all ten repositories the files, the printed text and the exit codes were the same at every step.** It allows for what follows.

- Test assemblies in JustSaying and Spectre.Console that plain `dotnet` never builds the same twice.
- The order of the lines and the times in them, and two of MSBuild's caches that hold file times.
- The number of warnings, where one of the two compiles a file that the other finds unchanged.
- After an error, lines for projects that MSBuild leaves out and we still build.

| | Nothing changed: `dotnet` | Stand-in | One method body: `dotnet` | Stand-in | |
|---|---|---|---|---|---|
| NodaMoney | 2.60 s | 6.9 ms | 3.91 s | 0.77 s | 5.1x |
| Polly | 3.42 s | 9.5 ms | 10.00 s | 3.58 s | 2.8x |
| JustSaying | 2.15 s | 7.4 ms | 1.75 s | 0.28 s | 6.2x |
| FusionCache | 1.63 s | 6.5 ms | 2.95 s | 1.28 s | 2.3x |
| Spectre.Console | 2.58 s | 5.9 ms | 4.77 s | 1.47 s | 3.2x |
| MinVer | 1.57 s | 4.2 ms | 1.56 s | 0.17 s | 9.2x |
| dotnet-outdated | 1.51 s | 3.3 ms | 1.62 s | 0.14 s | 11.6x |
| EfficientDynamoDb | 1.42 s | 4.9 ms | 1.84 s | 0.52 s | 3.5x |
| Buildalyzer | 1.56 s | 4.6 ms | 4.64 s | 2.03 s | 2.3x |
| DynamoDB.SourceGenerator | 1.04 s | 3.2 ms | 8.75 s | 7.48 s | 1.2x |

Medians on a shared machine with other work going on, so trust the ratios more than the times. The last row changes a generator, so everything that uses it has to be compiled again.

**What is not faster:** the first build, a new commit or branch, an added or removed file, and a project or settings edit. Those are recorded again, which costs a little more than `dotnet build`: up to 35% in two repositories measured on a quiet machine, and two or three times as long in some runs on the busy one. Milestone 4 is about them.

**What is refused:** of 23 repositories tried, 10 are the ones above, 2 did not restore and 11 are left to MSBuild. Their reasons: running other programs, F#, packing during the build, rewriting their own sources, and packages with tasks we do not know (MarkdownSnippets, Grpc.Tools, BenchmarkDotNet, IgnoresAccessChecksToGenerator).

## The proposal in one paragraph

Do not reimplement MSBuild. **Record it once, then replay it natively.** A real `dotnet build` runs once and we record what it did: the compiler command lines, the file copies, and everything those depended on. After that, a native Blood driver decides what is out of date, compiles and copies. If anything the recording depended on changes, MSBuild runs again and we record again. This works for most projects as they are, on both the LTS and STS SDKs. A native evaluator comes later, to make re-recording rare. A NuGet resolver comes last, if at all.

## What we measured

SDKs 10.0.405 and 11.0.101, warm build servers, `--no-restore`, medians of 3. **Another process was using about 10 of the 16 cores throughout**, so trust the ratios more than the absolute times.

| | Ten small projects (.NET 11) | FusionCache (.NET 10) | JustSaying (.NET 10) |
|---|---|---|---|
| Compiles in the build | 10 | 33 | 28 |
| Nothing changed: `dotnet build` | 0.73 s | 1.26 s | 0.98 s |
| Nothing changed: replay, in Python | 0.08 s | 0.16 s | 0.14 s |
| Nothing changed: the check alone, in Blood | 0.0013 s | 0.008 s | 0.009 s |
| One method body changed: `dotnet build` | 0.44 s | 2.41 s | 1.13 s |
| One method body changed: replay, in Python | 0.10 s | 1.43 s | 0.41 s |

- **MSBuild's own work is nearly all overhead.** Building the ten projects takes 22 evaluations and 1,343 task runs. The useful result is 10 compiles and 76 copies.
- **After replay, compiling is what is left**: 96% of the FusionCache edit and 80% of the JustSaying edit. That is the part `csc` in this repository can take over.
- **.NET 11 raised the bar.** MSBuild Server is now on by default. A no-op build of one library takes 0.41 s, against 1.87 s on .NET 10.

### Is the result the same?

Same edit, once by MSBuild and once by replay, then a hash of every file under `bin`, `obj` and `artifacts` except MSBuild's private caches and stamps:

| | Files | Different |
|---|---|---|
| Ten projects, internal and public change | 232 | **0** |
| FusionCache, internal change, 32 compiles | 1,317 | **0** |
| JustSaying, internal change, 28 compiles | 2,188 | **2**, the same DLL twice |

The JustSaying DLL is a TUnit test project that is not deterministic: three plain MSBuild builds gave three different files. Replay also reported that repository's own analyzer error (`RS0016`) when we added an undeclared public type. Running MSBuild after a replay works normally.

This is one edit per real repository, not proof of general parity.

## The options

| | Verdict | Why |
|---|---|---|
| Reimplement MSBuild | No | Evaluation is feasible, see below. Execution is not worth it: a web project has 706 targets and runs about 90 kinds of task, and tasks are .NET assemblies that we cannot load. |
| Hard-code the SDK's pipeline for projects of a fixed shape | Not first | Only 24 of 1,547 local project files define a target, but much more arrives through `Directory.Build.*` and packages. Many real repositories would be refused, and every SDK release would need work. |
| **Record and replay** | **Yes, first** | Works with custom targets whose results are stable. The SDK version hardly matters. MSBuild stays the authority. |
| Native evaluation to produce the plan | Yes, later | Makes project edits, branch switches and fresh clones fast too. The recorder gives it a perfect test. |

The .NET SDK already does a small version of this: `dotnet run file.cs` keeps the compiler arguments of the last build and skips MSBuild when only the source changed.

### How hard is evaluation?

Easier than expected. A throwaway evaluator of under 600 lines, scored on 93 evaluations from the three builds:

| | Same as MSBuild |
|---|---|
| Files imported | 10,808 of 10,812 |
| Properties | 98.7% of 60,680 |
| Items with all metadata | 95.6% of 74,022 |
| Whole evaluations identical | **0 of 93** |

The last row matters: the core is small and the tail of quirks is long. It took engine-supplied properties and the list of workload manifests from the recording. A native evaluator must match completely, or refuse.

## Design

```
dotnet build + recorder  ──►  plan  ──►  native driver  ──►  blood csc, when it can
        ▲                                    │         └──►  Roslyn's compiler server, otherwise
        └────────── plan no longer valid ────┘
```

**Stand-in.** An executable called `dotnet`, earlier on the PATH than the real one. It takes over `dotnet build` when it can, and otherwise becomes the real `dotnet` with `exec`, so everything else behaves as before.

**Recorder.** An MSBuild logger that writes down what the build did. The stand-in makes the plan from that.

**Plan.** Compiles and copies as one graph. Copies have to be in the graph: `netstandard2.0` projects have no reference assembly, so other projects compile against the *copied* DLL. Our first version got this wrong, and the comparison caught it.

**Driver.** Checks times and sizes, hashes what differs, runs what is out of date. A changed method body leaves the reference assembly the same, so dependents are skipped, as in MSBuild.

**Compiler choice, per project.** `csc` from this repository if it supports everything the command line asks for. Otherwise Roslyn's warm server, through its own socket. That already gives all diagnostics, analyzers and generators, so **the driver is useful before our compiler is finished**.

### When a plan is no longer valid

| Changed | Response |
|---|---|
| Contents of a `.cs` file, or a referenced DLL | Replay |
| Project file, any import, `global.json`, SDK, `project.assets.json`, an environment variable MSBuild read | Record again |
| A source file added or removed | Record again at first; later, add it to the plan if it matches a known glob |
| A file that did not exist now does, such as a new `Directory.Build.props` | Record again. MSBuild does not log failed lookups, so we must work out the candidates |
| The git commit | It is written into `AssemblyInfo` and SourceLink files. We must write those ourselves, or every commit means recording again |
| `.razor`, `.cshtml`, `.css`, `wwwroot` | Record again at first; these feed the static web asset tasks |

**Refuse when unsure.** Every kind of task in the recording must be on a list that we have studied. An unknown task or an `Exec` means that project always goes through MSBuild, and we say why. 13 of the local repositories have an `Exec` somewhere in their build files, often only for packing or publishing.

Milestone 1 checks all of these. What it learned on the way:

- **New references come from code too.** The first use of a type from another assembly adds a reference to the compiled file, and MSBuild may then copy other things. We compare each new assembly's name, version and references with the last one's, and let MSBuild build when they differ.
- **Some builds change their own sources.** An AWS Lambda generator rewrites `serverless.template` in every build. Such a build is left to MSBuild.
- **Versions from git tags** (MinVer) are replayed by watching the commit and all tags.
- **The compiler server may decline**, for instance when a generator has changed. We then run `csc` ourselves, as its own client does. An early version lost the warnings of those compiles, and only a repeated comparison showed it.
- **The year in a copyright line** is common enough to support: the plan holds until the year changes. Any other use of the clock is refused.

## What our compiler needs

The 71 compiles in the three builds, all Debug:

| Needed | Compiles |
|---|---|
| Unoptimised code, PDB | 71 |
| Embedded sources in the PDB (**done** for generated files) | 61 |
| Reference assembly (`/refout`) | 46 |
| Documentation file | 34 |
| Real signing | 23 |
| Executable | 17 |
| A generator that produces something | 14 |

- **Debug builds come first.** `csc` now writes portable PDBs that are byte for byte Roslyn's, but only for optimised code, so it can still take none of these 71. Left on that point are unoptimised code (`/debug+`, `/optimize-`), `/embed`, `/sourcelink` and `/pathmap`. This moves milestone 9 of [DESIGN.md](DESIGN.md) ahead of the rest for this purpose.
- **Generators matter less than feared.** All 71 compiles pass analyzers to the compiler, but in 57 no generator wrote anything. `csc` now knows that in advance for the generators of the .NET SDK, and runs the others: see [DESIGN.md](DESIGN.md#analyzers-and-source-generators).
- **Missing diagnostics are the real obstacle.** `csc` accepts wrong code, so it cannot be the only compiler in a build yet. Nullable analysis and ref safety are done, but it still accepts 1,283 of the 8,958 snippets of Roslyn's tests with errors in bodies. Until that is closed, it could write the output at once while Roslyn checks the same code behind it, and the build only succeeds when both do.

## NuGet

| | |
|---|---|
| Nothing to restore | Part of the plan check: `project.assets.json` and its inputs are unchanged. |
| Something changed | Run `dotnet restore`. It is rare in the inner loop. |
| Fresh clone or CI | Later: download and unpack in parallel from a lock file. We found one in only 2 local repositories. |
| Our own resolver | Not planned. The work is large and a wrong answer is hard to notice. |

## Milestones

| | Build | Continue only if |
|---|---|---|
| 1, built | Recorder and native driver, Roslyn's server for every compile, full validity checks | identical trees on 10 real repositories over a script of edits, commits and branch switches; no-op under 20 ms |
| 2 | `csc`: unoptimised code, sources and Source Link in the PDB, reference assemblies, executables (portable PDBs: **done** for optimised code) | byte-identical to Roslyn on the compiles above |
| 3 | `csc` in the driver, with Roslyn checking behind it | body edits at least 2x faster than milestone 1 on FusionCache |
| 4 | Add and remove source files, new commits, web assets, without recording again | recording is needed only for project and package changes |
| 5 | Native evaluation for `Microsoft.NET.Sdk` and `.Web`, .NET 10 and 11 | whole evaluations identical on the corpus; anything else refused |
| 6 | Restore from a lock file; recorded plans that work on another machine | a clean CI build at least 2x faster |

Milestone 1 is worth having on its own, and tells us whether the rest is.

## Risks

| Risk | Response |
|---|---|
| A stale plan gives a wrong build. This is the worst failure: it is silent | Refuse when unsure. A `--verify` mode that runs MSBuild as well and compares the trees, on by default in our own CI |
| Roslyn's server protocol is internal and changes. The SDK's server rejected a request without a field that newer Roslyn has removed | Test per SDK version; otherwise start `csc` as a process |
| Microsoft makes MSBuild faster. .NET 11 did | Measure against the newest SDK. The check itself is over 100x faster than a no-op build today |
| Real edits stay limited by the compiler | That is this repository's reason to exist |
