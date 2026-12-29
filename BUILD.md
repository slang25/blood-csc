# A fast `dotnet build`

Status: 29 December 2026. **Milestone 1 is built**: a stand-in for `dotnet` in [accel](accel/README.md) that records and replays `dotnet build`. **Milestone 3 is half built**: [`dotnet run`](#2-dotnet-run-and-dotnet-test) meets its gate, `dotnet test` gives the same results but is not within 50 ms. The rest is a proposal, backed by throwaway experiments in [tools/build](tools/build/README.md). **What comes next was decided again on 29 December**: see [Next](#next-builds-that-are-not-edits).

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

**What is not faster:** the first build, a new commit or branch, an added or removed file, and a project or settings edit. Those are recorded again, which costs a little more than `dotnet build`: up to 35% in two repositories measured on a quiet machine, and two or three times as long in some runs on the busy one. Milestones 2 and 5 are about them.

**What is refused:** of 23 repositories tried, 10 are the ones above, 2 did not restore and 11 are left to MSBuild. Their reasons: running other programs, F#, packing during the build, rewriting their own sources, and packages with tasks we do not know (MarkdownSnippets, Grpc.Tools, BenchmarkDotNet, IgnoresAccessChecksToGenerator).

## Next: builds that are not edits

Measured on 29 December with the machine to itself, warm servers, one run each unless it says otherwise. NuGet's audit is off, because it now fails FusionCache.

| `dotnet` / stand-in | NodaMoney (.NET 11) | JustSaying (.NET 10) | FusionCache (.NET 10) |
|---|---|---|---|
| Nothing changed | 1.31 s / 4 ms | 1.52 s / 4 ms | 1.74 s / 4 ms |
| One method body | 1.95 s / 0.70 s | 1.75 s / 0.26 s | 3.20 s / 1.35 s |
| New source file | 2.65 s / 2.47 s | 2.34 s / 2.48 s | 3.31 s / 3.45 s |
| A comment in a project file | 1.86 s / 1.92 s | 1.74 s / 2.19 s | 3.29 s / 3.02 s |
| A commit | 2.62 s / 2.63 s | 2.38 s / 2.48 s | 3.27 s / 3.30 s |
| Fresh worktree | 3.33 s / 2.85 s | 3.11 s / 2.90 s | 5.62 s / 3.95 s |

**The last four rows are the gap.** They are also what coding agents do all day.

### 1. A fresh worktree takes over what another one built

The same commit built by `dotnet` in two folders gives nearly the same tree: of NodaMoney's 4,202 files, 3,984 are identical. The others hold the folder's path, or a hash of something that does. So: clone the other worktree's output (reflinks), rewrite what holds the path, and compile only what cannot be rewritten. [adopt.py](tools/build/adopt.py) does this in Python:

| | `dotnet build` | Clone and rewrite | Plus compiling what is refused | Assemblies moved |
|---|---|---|---|---|
| NodaMoney | 2.84 s | 0.33 s | about 0.03 s | 24 of 25 |
| JustSaying | 2.39 s | 0.44 s | about 0.5 s | 21 of 28 |
| FusionCache | 3.05 s | 0.20 s | about 0.5 s | 30 of 33 |

- **All 75 moved assemblies and their PDBs are byte for byte what Roslyn wrote in the other folder.** That includes module ids, hashes, strong names, and PDBs embedded in compressed form.
- **The other 11 were refused, none was wrong.** 8 have their own path in their code or attributes (`CallerFilePath`), 2 have `file`-local types, whose names hold a hash of the path, and 1 is a PE32+ file, which the experiment does not read.
- **Compression has to be .NET's.** We call the native library that comes with the runtime, with the input cut into the same pieces as Roslyn's writer makes.
- **An id travels.** A PDB lists the id of every reference, so moving one assembly changes the PDBs of those compiled against it.
- **Not done:** MSBuild's own caches under `obj` still hold hashes of the old paths, so the first real `dotnet build` afterwards compiles again. Warnings are not repeated. An `AssemblyInfo.cs` with a long path in it breaks its lines elsewhere. The refused compiles were timed on their own, in another worktree. Only worktrees at the same commit were tried; a different one should be this plus a replay.
- **Needs reflinks** (XFS, Btrfs, APFS, ReFS) to be this fast.

Roslyn has an experimental cache for the same purpose, `UseRoslynCompilerCache`, and names agents in fresh worktrees as the reason. It still runs all of MSBuild, and by its own documentation maps paths and turns Source Link and the commit off, so its output is not that of a normal build.

### 2. `dotnet run` and `dotnet test`

Built on 29 December. **Keep both, and stop there for now**: `run` is done, and what is left of `test` is expensive to win.

| .NET 11.0.101 | Nothing changed: `dotnet` | Stand-in | After an edit: `dotnet` | Stand-in | Program or tests alone |
|---|---|---|---|---|---|
| `run`, console program | 653 ms | **18 ms** | 678 ms | **29 ms** | 15 ms |
| `test`, one small VSTest project | 1,389 ms | 928 ms | 1,413 ms | 932 ms | not measured |
| `test`, one small Microsoft.Testing.Platform project | 1,260 ms | 1,126 ms | 1,275 ms | 1,051 ms | 227 ms |
| `test`, JustSaying's 304 unit tests (.NET 10.0.405) | 4.03 s | 2.20 s | 4.33 s | 2.27 s | 1.81 s |

Medians on a shared machine, at a load of 8 to 16 for `run` and 3 to 7 for `test`. `run` on 10.0.405, at a load of 11: 1,003 ms against 21 ms, 1,035 ms against 32 ms after an edit, program alone 17 ms. The first time costs more than `dotnet`, because the build is recorded: 7.9 s for JustSaying's tests in one run, and 14.7 s against 11.5 s for Polly's.

#### `run`

**The build is ours, and so is the start.** What `run` starts depends on launch profiles, run properties and a dozen variables. We work that out ourselves, but do not trust it: the first time, the real `dotnet run --no-build` starts a small witness in place of the program. The witness compares its arguments and environment with what we worked out, and only if they are the same do we start the program ourselves from then on. Otherwise the real `run` starts it every time, after our build.

- **Compared with the real command** by [verify_run.py](accel/verify_run.py): text on a pipe and on a terminal, exit code, arguments, environment, folder, signals, standard input. 135 runs on each of 11.0.101 and 10.0.405, no difference. Of these the stand-in did 78 alone, 41 with the real `run --no-build`, and passed 16 on. The profile cases alone also agree on 10.0.111, 10.0.301, 10.0.404 and 11.0.100.
- **In a real repository** `verify.py` finds the same files, text and exit code after all 23 changes to GloSharp, run as `run --project src/GloSharp.Cli -- --help`. With nothing changed that took 41 ms instead of 0.81 s.
- **Projects that hook into `run`** (Aspire, WebAssembly, `ComputeRunArguments`) get our build and the real start.
- **Passed on unchanged:** other languages than English, profiles that start another program or hold `%` or `$(`, SDKs we have not studied, previews.

Two differences are left, both accidents of version 11:

- After SIGTERM to the whole process group, the real one usually returns 0, by a race in it. We return the program's own code, as version 10 does.
- It sets `_MSBUILDTLENABLED` for the program in about half of all runs. We never do on 11.

**Programs of one file** (`dotnet run a.cs`) are not worth taking on. The SDK already skips MSBuild for them: 53 ms with nothing changed on 11.0.101, 255 ms after an edit, which is mostly the compiler.

#### `test`

**The build is ours, the tests are the real `dotnet test --no-build`.** `test` builds with targets of its own, so it has a plan of its own, recorded with a test step that does nothing.

- **`--no-build` runs the same tests in the same way.** Its text is the real one less the lines of the build. The two variables that a build leaves for the tests we set ourselves.
- **Compared** by [verify_test.py](accel/verify_test.py), with VSTest and Microsoft.Testing.Platform, several projects and frameworks, failing tests and failing builds: 116 runs on each of 10.0.111, 10.0.301, 10.0.404, 10.0.405, 11.0.100 and 11.0.101. No difference is left but lines broken by another project that printed at the same time. Trying the older versions was worth it: 10.0.1xx says something else after a failed build, which we had wrong.
- **In real repositories** JustSaying, Polly.Core (two frameworks, 1,650 tests), Kevlar, FusionCache and LocalSqsSnsMessaging gave the same results. `verify.py` found no difference after all 23 changes to JustSaying. GloSharp's tests and `Kevlar.slnx` are left to the real command, because of what their builds run.
- **Left to the real command:** a VSTest build with errors, or with warnings on a terminal; coverlet.msbuild; any option not on our list. When such a build has already been done by us, its compiled files are removed first, so that the warnings are printed again.
- **Different to watch:** nothing is printed until the build has ended, which shows most when it is recorded. VSTest normally tests each project as soon as it is built; now all are built first, so lines come in another order. On a terminal the last line, "Build succeeded in", gives the shorter time.

**Why not go further.** What remains on top of the tests is `dotnet test` itself: about 0.8 s for the small Platform project and 0.4 s for JustSaying.

| | On top of the tests, small / JustSaying | Why not |
|---|---|---|
| `dotnet test --no-build`, as now | 790 / 380 ms | |
| `--test-modules` | 590 / 120 ms | prints other paths, and leaves out variables, launch settings and the layout of the results |
| Our own Platform runner | not tried | a pipe protocol and a terminal reporter, in 14,303 lines of the SDK that change with each version |
| VSTest: `dotnet test x.dll` | 325 ms less than `--no-build` | another command, with other output |

So the gate of 50 ms holds for `run` and not for `test`. We would look at a runner of our own again if Microsoft documents the protocol, or if somebody's loop is mostly small Platform projects.

### 3. One edit should not compile 24 assemblies

One method body in FusionCache compiles 24 of its 33 assemblies, 13 of them for `netstandard2.0`, where the SDK makes no reference assembly. The dependents come out the same but for the id in their PDB, which we can now write ourselves. We need to know that the public surface has not changed: ask Roslyn for a reference assembly as well (`/refout`). Not tried.

Analyzers are not the cost here: without them the same edits took 1.10 s instead of 1.12 s, and 0.21 s instead of 0.24 s.

### 4. Record less often

- **Keep several plans,** chosen by the contents of the project files, so that switching back to a branch does not record again.
- **A new file:** predict its place on the command line, but only where our rule gives the order that was recorded. That is the general idea: **a shortcut must first reproduce what MSBuild did in this repository.** Whether the order comes from sorting or from the file system is still open.
- **A commit:** 22 of 38 reference assemblies came out exact when only the commit was replaced. No whole assembly has yet.
- **Refuse a project, not a build.** 11 of 23 repositories are left to MSBuild altogether. Speed does nothing for them.

### What Microsoft is doing

| | State | For us |
|---|---|---|
| [Precompute](https://github.com/dotnet/msbuild/pull/15835) | Proposed. First version: tasks must be annotated, one process, no scheduler, no command line | The same split as our plan and replay. Take from it: a step is known by its definition and inputs, so a project edit that changes no step costs nothing. If its graph file ships, it could replace our recorder |
| [Evaluation cache](https://github.com/dotnet/msbuild/issues/14234) | Prototype, in memory, in MSBuild Server | Their upper bound is 15 to 20% of a no-op build of OrchardCore; so far the total time is not measurably better |
| Compiler output cache | Experimental. The compiler server in SDK 11.0.101 has it; the MSBuild property is newer | See above |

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
| Embedded sources in the PDB | 61 |
| Reference assembly (`/refout`) | 46 |
| Documentation file | 34 |
| Real signing | 23 |
| Executable | 17 |
| A generator that produces something | 14 |

- **Debug builds come first,** in milestone 6. `csc` now writes portable PDBs that are byte for byte Roslyn's, but only for optimised code, so it can still take none of these 71. Left on that point are unoptimised code (`/debug+`, `/optimize-`), `/embed`, `/sourcelink` and `/pathmap`. That puts milestone 9 of [DESIGN.md](DESIGN.md) ahead of the rest for this purpose.
- **Generators matter less than feared.** All 71 compiles pass analyzers to the compiler, but in 57 no generator wrote anything. We need a safe way to know that in advance.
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
| 2 | A fresh worktree adopts the output of another, natively, MSBuild's caches included | on the 10 repositories: the same tree as `dotnet build`, and a real `dotnet build` afterwards compiles nothing; at least 3x faster |
| 3, `run` built, `test` in part | `dotnet run` and `dotnet test` | same output and exit codes; 50 ms or less on top of the program. Met by `run`; `test` has the same results but adds 0.4 to 0.8 s |
| 4 | Do not compile dependents whose references changed only inside | FusionCache's body edit at least 2x faster, trees identical |
| 5 | Several plans; new files, project edits that change no step, commits; refuse projects rather than builds | recording only for real project and package changes; 18 of 23 repositories taken on |
| 6 | `csc`: unoptimised code, sources and Source Link in the PDB, reference assemblies, executables; then in the driver, with Roslyn checking behind it | byte-identical to Roslyn on the compiles above; body edits at least 2x faster than milestone 4 |
| 7 | Native evaluation for `Microsoft.NET.Sdk` and `.Web` | whole evaluations identical on the corpus; anything else refused |
| 8 | Restore from a lock file; plans that work on another machine | a clean CI build at least 2x faster |

Milestone 1 is worth having on its own, and tells us whether the rest is.

## Risks

| Risk | Response |
|---|---|
| A stale plan gives a wrong build. This is the worst failure: it is silent | Refuse when unsure. A `--verify` mode that runs MSBuild as well and compares the trees, on by default in our own CI |
| Roslyn's server protocol is internal and changes. The SDK's server rejected a request without a field that newer Roslyn has removed | Test per SDK version; otherwise start `csc` as a process |
| Microsoft makes MSBuild faster. .NET 11 did | Measure against the newest SDK. The check itself is over 100x faster than a no-op build today |
| Real edits stay limited by the compiler | That is this repository's reason to exist |
