# A fast `dotnet build`

Status: 2 January 2027. **Milestones 1, 2, 3 and 6 are built**: a stand-in for `dotnet` in [accel](accel/README.md) that records and replays `dotnet build`, lets a fresh worktree take over the build of another, also for `run` and `test`, and does [`dotnet run` and `dotnet test`](#2-dotnet-run-and-dotnet-test) with less than 50 ms on top of the program, except that VSTest is still run by the real command. Builds that start no compiler server can use [our own compiler](#our-compiler-in-real-builds). The rest is a proposal, backed by throwaway experiments in [tools/build](tools/build/README.md). **What comes next was decided again on 2 January**: see below.

## What comes next

Until now the plan went by what could be built. This one goes by what was typed: 40 days of sessions of coding agents on this machine, about 8,500 `dotnet build`, `test` and `run` commands, and trial builds of eight repositories.

| What we saw | What follows |
|---|---|
| 45% of the builds had an option that we did not know (`-nodeReuse:false`, `-m`, `-clp`, `-tl:off`), so the real `dotnet` did them | **Done:** 93% are taken on |
| 64% of `dotnet test` commands say `--no-build` | **Done:** we run those ourselves |
| 24% of the builds turn the compiler server off, nearly all of them for Playwright | **Done:** [our compiler](#our-compiler-in-real-builds) does them, where it can |
| Nobody used the stand-in, as it was on no `PATH` | `accel/install.sh` puts it there, for chosen repositories only |
| With analyzers, LocalSqsSnsMessaging takes 180 s, without them 30 s | [A few rules of one repository](#what-analyzers-cost), not a task for us |

1. **Use it, for a week.** In mutato, JustSaying and, since 2 January, Shouldly, one in ten builds checked against the real `dotnet` ([how](accel/README.md)). `accel/used.py` counts. Go on if 80% of the builds are replayed or taken over, and none is wrong. Then Playwright, whose agents open the most worktrees.
2. **Our compiler in those builds,** every result checked by Roslyn until a week has gone by without a difference. Then check fewer.

**Dropped for now:** milestone 4, as [one property does it](#3-one-edit-should-not-compile-24-assemblies); analyzers beside the build instead of in front of it, as [they cost little](#what-analyzers-cost) but for a few rules; our own MSBuild evaluation (milestone 7) and restoring (8), versions of another length, more work on analyzers compiled ahead of time, and the long tail of Roslyn's own test snippets. They would have helped few of the commands we saw.

## What analyzers cost

Measured on 2 January 2027: every C# compilation of a whole Debug build, made again by the SDK's `csc` in a process of its own, with and without analyzers. Generators always run. CPU, as the machine was busy; one run each.

| | Compilations | Without | With | |
|---|---|---|---|---|
| Brighter | 471 | 1,047 s | 1,306 s | 1.2x |
| mutato | 20 | 114 s | 146 s | 1.3x |
| JustSaying | 28 | 59 s | 75 s | 1.3x |
| Playwright | 11 | 28 s | 36 s | 1.3x |
| Shouldly | 15 | 38 s | 68 s | 1.8x |
| LocalSqsSnsMessaging | 12 | 366 s | 1,596 s | 4.4x |

In a warm server, which is how most builds run, in seconds of waiting. Medians of 3 to 5, but one run for LocalSqsSnsMessaging:

| | Without | With | With all but the dearest rules |
|---|---|---|---|
| mutato, `Mutato.Cli` | 1.83 | 2.17 | |
| JustSaying, integration tests | 0.55 | 0.65 | |
| Brighter, core tests, .NET 10 | 3.03 | 3.18 | |
| Shouldly, .NET 11 | 0.51 | 0.94 | 0.54, without trimming (`IL…`) |
| LocalSqsSnsMessaging, library, .NET 8 | 1.8 | 54 | 2.8, without `CA1508` and `CA3001` to `CA3012` |
| LocalSqsSnsMessaging, server | 2.1 | 154 | **2.9,** without the same |

- **It is a few rules, not analyzers.** `CA1508` and the twelve rules from `CA3001` to `CA3012`, which look for injections, follow values through the whole program. `AnalysisMode` `All` turns them on. In the server both have to go: without `CA1508` alone it still takes 152 s, without the others alone 53 s.
- **The repository can solve that itself,** by leaving these rules to CI. Running analyzers beside the build would hide it, be paid for in all repositories, and a build that says it is good before they are done is not one that an agent can trust.

## Our compiler in real builds

Roslyn without its server starts anew for each project, which takes 1 to 2 seconds before it has read a line. `csc` starts in milliseconds. So the stand-in uses it where a build asks for no server, if somebody has compiled the project's analyzers and generators [ahead of time](DESIGN.md#compiled-ahead-of-time). If `csc` says that there is an error, or something it does not know, Roslyn compiles the project instead. And Roslyn checks what `csc` made once the build is over: a single byte that differs, or one message, turns `csc` off.

**268 compilations were recorded from real builds of eight repositories,** with all their options, and made again:

| | Same as Roslyn's | Never the same twice, with Roslyn too | Left to Roslyn | Different |
|---|---|---|---|---|
| mutato | 19 | | 1 | |
| JustSaying | 25 | | 3 | |
| Playwright | 17 | | 1 | |
| LocalSqsSnsMessaging | 11 | | 1 | |
| Shouldly | 4 | 3 | 3 | |
| Brighter | 16 | 2 | 2 | |
| OpenTelemetry | 128 | | 30 | |
| AWS SDK | 1 | | | 1 |
| **All** | **221** | **5** | **41** | **1** |

The same means the assembly, the PDB, the reference assembly, the documentation and the messages. The one that is different is AWSSDK.Core, where a span gets another conversion; Roslyn's check would find it. Left to Roslyn are mostly `/deterministic-`, large inline arrays, an indexer that only sets, `nint` on old targets, `dynamic` and union types.

| One edit in the lowest project, compiler server off | `dotnet build` | Stand-in with Roslyn | Stand-in with our compiler |
|---|---|---|---|
| Playwright, 4 projects | 8.2 to 8.9 s | 6.7 s | **2.2 s** |
| mutato, 21 projects | 8.8 to 9.2 s | | **2.2 to 2.5 s** |

In the same build, with nothing changed: 6 ms. A fresh worktree: 7.3 s instead of 18 to 19 s, 3 of the 4 projects moved. Two or three runs each, on 2 January.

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

**What is not faster:** the first build, an added or removed file, and a project or settings edit. (A new commit or branch was not either; see [below](#a-commit-in-the-same-worktree).) Those are recorded again, which costs a little more than `dotnet build`: up to 35% in two repositories measured on a quiet machine, and two or three times as long in some runs on the busy one. Milestones 2 and 5 are about them.

**What is refused:** of 23 repositories tried, 10 are the ones above, 2 did not restore and 11 are left to MSBuild. Their reasons: running other programs, F# and packing during the build (both until 31 December), rewriting their own sources, and packages with tasks we do not know (MarkdownSnippets, Grpc.Tools, BenchmarkDotNet, IgnoresAccessChecksToGenerator).

## Milestone 2: a fresh worktree takes over a build

**The trees are right on all ten repositories, also one commit further. The speed gate is met, except the first time in two repositories that build with their own source generator, and at some commits where versions come from tags.**

[verify_adopt.py](accel/verify_adopt.py) builds one worktree with the stand-in, lets another take that over, and compares with a real `dotnet build` in the same place: every file, its permissions, the text and the exit code. Then `dotnet build` runs once more. **No differences, and nothing was compiled again.** It leaves out three kinds of cache that hold file times, and assemblies with `<Deterministic>false`.

| | `dotnet build` | Taken over, first time | | Compiled | Once generators are known | | One commit further | | Compiled |
|---|---|---|---|---|---|---|---|---|---|
| NodaMoney | 3.90 s | 0.17 s | 24x | 0 of 25 | 0.16 s | 24x | 0.25 s, or 1.77 s | 11x, or **2.1x** | 0, or 25 |
| Polly | 13.54 s | 0.27 s | 50x | 0 of 45 | 0.27 s | 50x | 0.39 s | 35x | 0 |
| JustSaying | 3.22 s | 0.74 s | 4.4x | 7 of 28 | 0.19 s | 17x | 0.20 s | 15x | 1 |
| FusionCache | 3.31 s | 0.19 s | 17x | 1 of 33 | 0.12 s | 28x | 0.12 s | 27x | 0 |
| Spectre.Console | 3.09 s | 2.21 s | **1.4x** | 10 of 19 | 0.53 s | 5.9x | 0.52 s | 6.0x | 2 |
| MinVer | 2.33 s | 0.05 s | 44x | 0 of 22 | 0.05 s | 44x | 0.06 s | 40x | 0 |
| dotnet-outdated | 1.12 s | 0.19 s | 6.0x | 2 of 8 | 0.05 s | 22x | 0.05 s | 22x | 0 |
| EfficientDynamoDb | 1.25 s | 0.06 s | 20x | 0 of 8 | 0.06 s | 20x | 0.17 s | 7.7x | 0 |
| Buildalyzer, one test project | 1.71 s | 0.03 s | 62x | 0 of 5 | 0.03 s | 65x | 0.03 s | 59x | 0 |
| DynamoDB.SourceGenerator | 1.73 s | 1.19 s | **1.4x** | 6 of 8 | 0.08 s | 21x | 0.09 s | 21x | 0 |

Medians of 5, taken by turns, with warm servers and enough memory. The load was 10 to 27 on 16 cores, mostly from the real builds themselves. The commit is an empty one, and each ratio is to a real build of the same commit. NodaMoney has two values there: its version went from `alpha.0.9` to `alpha.0.10` in the second, see below. Two earlier runs on a busier machine gave the same two repositories below 3x.

**The allowances:** Buildalyzer as a whole is refused, as one of its projects builds into `/tmp`. NodaMoney's lock files are out of date and restoring rewrites them, so they were brought up to date first; otherwise the first build is not recorded.

Also tried, on one or two repositories each, and right:

- the donor's worktree deleted, a worktree inside the donor's, and two worktrees at once
- another file system, without reflinks, at a path that sorts elsewhere
- an edit after taking over
- killed after 5 to 300 ms, then built again. This left unfinished copies behind, which are now removed
- killed while something was being compiled, then built again at once. The compiler server goes on for a moment, so the next build could copy an assembly that was half written and take it for whole ever after. Now each copy is read again, and made again if need be
- edited, built again, or killed while the build was being put on the shelf: then nothing goes on it

**Another commit** was compared with a real build on all ten, and an edit in the core library on four: NodaMoney, Polly, FusionCache and EfficientDynamoDb. FusionCache then has 24 of 33 to compile and gives 2.7x to 2.9x, Polly 16 of 45 and 2.8x, both on a busy machine.

**Versions from tags:** three of the ten make them in a Debug build, all with MinVer: NodaMoney, Polly and EfficientDynamoDb. (This file said five before. That counted who refers to the package; two of those switch it off for Debug.) At another commit we run MinVer again, with the command that was recorded, which takes about 0.1 s. If only the part after the hyphen is different, it is replaced wherever it stands. Limits:

- A longer or shorter version, as after 9 or 99 commits, means compiling every assembly that holds it, and what refers to those: 2.1x in NodaMoney.
- Other tags, a release, or other first three numbers mean a recording. So does a project file that takes the version apart.

### How it can be trusted

- **Make it before you move it.** Whatever goes on the shelf is first made again from what we think it is made of, and moved to an imaginary place and back. That caught three mistakes in our own code during development.
- **It is not enough.** A mistake that is made the same way in both directions does not show. Four did not, and only real builds in a third place found them: the column of a statement after a path, where 32-bit files say their data starts, line breaks in a file of Verify's, and a string of exactly 81 characters. **Keep comparing with real builds, at paths of several lengths.**
- **All 203 assemblies that can be compared are byte for byte Roslyn's,** with a path a little longer and about 160 characters longer, and both ways back. So are their reference assemblies. 3 others are never built the same twice. The experiment in Python refused 11 of 86.
- **Generators are believed only after they have been seen** to make the same in two checkouts, per project, version and compiler. This is evidence and not proof: one that uses the path only for some sources could still fool us.

### Beyond the first ten

On 30 December we tried 25 other repositories (a 26th needs a private feed). **Nothing taken over was wrong, but few can be taken over**: 4 of 25, fglair-dotnet, nuget-to-complog, cli and, since then, XenoAtom.MsBuildPipeLogger. In 20 others the real `dotnet` does the build, as it should. One project that we do not understand is enough for the whole solution, so the first ten, which were chosen when milestone 1 was made, say little about others.

| Why not | Repositories |
|---|---|
| Tasks that change or read what was compiled, WebAssembly | Kevlar, MSBuildStructuredLog, spectreconsole-playground |
| A build that writes into its own sources | aws-dotnet-messaging, LocalSqsSnsMessaging |
| Runs `dotnet` or other programs | glosharp, csharpc |
| Other tasks of packages or of its own | cake, extensions, OpenTelemetry, Shouldly, TUnit, Verify |

**F# and gRPC are no longer reasons,** since 31 December. That adds curb and mutato, and takes one reason away from Kevlar, OpenTelemetry, spectreconsole-playground, TUnit, Verify and WoofWare.PawPrint, which all had others.

- F#'s compiler is a step of its own. Run alone with the arguments that MSBuild gave it, it writes the same bytes. In another worktree F# is compiled, never moved.
- What `protoc` makes stays while the `.proto` files and their imports do. An edit to one is recorded.

| `dotnet` / stand-in | curb (F# and C#) | mutato (21 projects, one F#, gRPC) |
|---|---|---|
| Nothing changed | 1.47 s / 5 ms | 1.21 s / 5 ms |
| One edit | 2.86 s / 1.76 s, in F# | 2.35 s / 1.16 s, in C# |
| Fresh worktree | 4.92 s / 2.56 s | 7.09 s / 5.62 s |

Medians of five with other work on the machine; one run each for fresh worktrees. Mutato gains little there, because its test projects have to be compiled: they have methods that hold the path, beside lambdas. [verify_fsharp.py](accel/verify_fsharp.py) and [verify_protos.py](accel/verify_protos.py) compare small repositories on SDK 10.0.405 and 11.0.101, and [verify.py](accel/verify.py) found the same files on both of these. An edit to a `.proto` file in mutato takes longer than with `dotnet`, 8 to 13 s against 4 to 5 on a busy machine: one of its files is copied only if newer, so everything is recorded.

**Nor are packages made with every build,** since 31 December. That adds goa and lunr-core. We make the package ourselves, of what NuGet put into the one that was recorded, and byte for byte as NuGet would have at that moment. Each is first made again from its parts when the build is recorded, all 28 of goa's among them.

| `dotnet` / stand-in | lunr-core (12 compilations) | goa (46 compilations, 28 packages) |
|---|---|---|
| Nothing changed | 1.79 s / 5 ms | 3.29 s / 7 ms |
| One edit | 2.28 s / 0.22 s | 5.28 s / 0.04 s |
| Fresh worktree | 7.39 s / 0.10 s | 13.8 s / 0.72 s |

Medians of five by turns, and of three for fresh worktrees, after the first, in which generators are tried. **The machine was busy,** with a load of 20 to 30, and single runs of `dotnet` differ by up to six times, so only the size of the gap is of use. [verify_packages.py](accel/verify_packages.py) is right on SDK 10.0.405 and 11.0.101, [verify.py](accel/verify.py) on both repositories, and `verify_shelf.py` on lunr-core. One assembly of goa, `Goa.Functions.Core.dll`, is not always the same with `dotnet` alone either: one of six builds of the same sources gave another. It is compiled in every worktree, never moved.

**Nor is Nerdbank.GitVersioning,** since 31 December. That adds Humanizer, and WoofWare.PawPrint for all but take-overs: Myriad, which writes some of its F# sources, goes by the times of files, so it has to run in every worktree. MSBuildStructuredLog has a reason of its own left: Avalonia's tasks write into the assemblies that were compiled. At another commit the package itself is asked for the versions, by a small program, and we swap them where they stand.

| `dotnet` / stand-in | Humanizer (22 compilations) |
|---|---|
| Nothing changed | 1.68 s / 9 ms |
| An edit in the analyzers | 1.89 s / 0.13 s |
| An edit in the library | 22.7 s / 23.3 s |
| A commit, in the same checkout | 50 s / 33 s |
| Fresh worktree | 23.6 s / 20.8 s |

Medians of five by turns, of three for the commit and of four for fresh worktrees. **The machine was busy,** with a load of about 20, and single runs of the same thing differ by up to two times.

Humanizer gains little where its library has to be compiled, and that is nearly always. The generator in it does not always write the same, so the library, and what refers to it, is not the same twice with `dotnet` alone either. Where [verify.py](accel/verify.py) and [verify_adopt.py](accel/verify_adopt.py) still find differences in Humanizer, it is in those assemblies only. Its projects are therefore moved only if the generator made the same in two checkouts, 3 to 16 of the 22 assemblies in our runs. In one of the four take-overs of that check the stand-in was slower than `dotnet`, 37 s against 31 s.

- **The file version changes with every commit,** as its fourth number is made of the commit. It is in the assembly twice: as text, and as numbers in the block that Windows shows. C# and F# count those numbers from the text in two different ways.
- If that number gets a digit more or less, the assemblies that hold it are compiled. By the odds that is about one commit in four.
- The date of a commit is a number in the code, not a text.
- Humanizer writes the first three numbers down by themselves, and asks whether the version is for the public. That is allowed as long as neither is another at the new commit.
- F# counts the bytes that fill a text up to four in the block that Windows shows, and C# does not. That only shows when a version gets longer, as from 0.18.99 to 0.18.100.
- Roslyn compresses the debug information inside an assembly in pieces, and the names of local variables in pieces of 4096 bytes. We had missed that, because no assembly before had so many.
- [verify_versions.py](accel/verify_versions.py) is right with version 3.10.94 of the package on SDK 10.0.405 and 11.0.101, and with 3.7.115 and 3.8.38-alpha on 10.0.405. With 3.7.115 the F# of SDK 11 does not compile, with `dotnet` alone either.

**Nor are hard links instead of copies,** since 31 December. That adds Brighter, the largest so far: 262 projects, 471 compilations and 29,356 copies.

| Brighter | `dotnet` | Stand-in |
|---|---|---|
| The whole solution, first build | 97.0 s, 109.4 s | 61.2 s, 74.5 s |
| Nothing changed | 29.3 s | 0.71 s |
| A new internal class in a library that most others use | 49.6 s | 23.0 s |
| A method body there | 23.5 s | 2.5 s |
| Its core tests (20 compilations), in a fresh worktree | 22.8 s | 6.1 s |
| The same, one commit further | 17.0 s | 9.6 s |

Single runs, on a busy machine. The stand-in always built second, with files and servers warm; a first build is not really faster, as MSBuild does it. For a worktree that takes over the whole solution, see web projects below. The edits were checked with `EnableHotReloadInRuntimeConfigDevFile=false`, as goa's were.

**Brighter's own assemblies cannot be compared:** 75 of them are not the same twice with `dotnet` alone either. All else that the edits left was the same. In the core tests it is three assemblies and the copies of them, which are all that [verify_adopt.py](accel/verify_adopt.py) finds to differ. We looked at the one that the others refer to: what was moved differs from where it came from in its id, in its debug information, and in what follows from the length of that.

- **A linked `bin` changes while the compiler writes `obj`.** We compared files in `bin` with what they had been and saw nothing new, so the copies made of them stayed old. Now what is a link counts as changed when its source is.
- A link changes a time of the file it is made of. So the files of a package, which we do not read, looked edited to every repository that uses it, as soon as one repository made links of them.
- F#'s compiler replaces its debug file, where C#'s writes into it. The link has to be made again then.
- [verify_links.py](accel/verify_links.py) is right on SDK 10.0.405 and 11.0.101, with only what a project makes linked, with everything linked, and with the packages on another file system. All checkers now compare which files are one.

**Nor are web projects, in a take-over,** since 1 January. The SDK keeps lists of a web project's static files, with the path, hash, length and time of each, and the addresses that they are served at. SDK 11 also makes a private key in `obj` of every web project for Hot Reload, another one in each checkout. So no Debug build with a web project in it could be taken over there. Now a new checkout gets a key of its own, made by .NET's library as the SDK would, and everything that follows from it is worked out again: the script that has the public half in it, its compressed copy, their names, and the lists. The private half never leaves its checkout.

| A fresh worktree, default settings, SDK 11.0.101 | `dotnet` | The first take-over, in which generators are tried | The next |
|---|---|---|---|
| goa (46 compilations, 1 key) | 14.2 s, 9.0 s | 9.0 s, 3.1 s | 1.7 s, 0.8 s |
| Brighter (471 compilations, 16 keys) | 94.3 s, 38.6 s | 27.2 s, 27.8 s | 30.9 s, 25.5 s |

Two rounds by turns in one place, with the keys already there and 8 processors for .NET. In the first round the compiler server was still cold, which `dotnet`, as the first of the three, paid for. So the second round is the one to compare. Making a key takes 50 to 400 ms, and once took 1.4 s. goa's first take-over compiled 31 assemblies and its next 8 or 9. `Goa.Functions.Core.dll` and its copies can differ afterwards, which is the one that `dotnet` alone does not always make the same.

**Brighter gains least:** 396 of its assemblies are moved and 75 compiled, and those are its tests, the slowest of all. 74 of them have a method with the path in it, beside locals or lambdas. After a take-over 784 files were not what a real build had made, all of them assemblies and their debug files. Two more real builds in the same place differed in 773 and 788, and all of the 784 were among those.

- **.NET compresses in pieces of 131072 bytes.** `Stream.CopyTo` asks for a buffer of 81920 and uses all of the larger one that it gets. We had cut at 81920, which gave the same for our own test file, and for all but 8 of Brighter's 102 compressed files.
- **A build taken over on top of an old one read all copies twice,** one after the other, once they had been made or compared. In Brighter that is 29,000 files and took 24 s, so that a take-over in a checkout that had its keys already was slower than `dotnet`: 48 to 54 s, and 26.7 s now. A commit in the same worktree goes the same way.
- **With styles of components or Razor pages, the first change to a project file left everything to MSBuild** from then on. It skips two targets then that we had not read. Both are made only of what we watch.
- **A static file that is written again with the same in it** was replayed with the old time in the lists. Now that is recorded.
- A take-over that was killed also took the key that had been there before. Nothing was wrong with the new one, but the old one should have stayed.
- After a commit, MSBuild leaves `*.deps.json` with the version of the one before. If a take-over is killed while it writes there, the next build puts the new version in, as `dotnet` does when it has to compile again. That was so before, and is left.
- [verify_web.py](accel/verify_web.py) is right on SDK 10.0.405 and 11.0.101, and so is `verify_shelf.py` on the same projects, with damage, kills and races.
- Jobs that share MSBuild's processes take each other down when one ends, and the real `dotnet` fails then. `MSBUILDNODEHANDSHAKESALT` gives each its own.

**What packages found:**

- **Wrong without a word, in a take-over:** version 1.0.0 of SourceLink takes the root of a `git worktree` for its `.git` folder. A worktree that took over the build of a clone got the right links, where `dotnet` writes wrong ones, so that `dotnet` compiled everything again. And since that version embeds every source there, a new one was missing from the debug file. Such builds now only go to checkouts of the same kind, and a new source is recorded. Versions 1.1.1 and 8.0.0 and the SDK's own do not do this.
- An empty file under `obj` was taken for a copy of any other empty one, and kept the build of a web project from being taken over.
- What the compiler writes into the project's folder for generators counted as an edit during the build. After the first change to a project file, goa was left to MSBuild for good.

Several have more than one reason. The first build of cli failed once, on a machine that was short of memory, and then succeeded three times; we do not know why. A build of dotnet-outdated once ended after the restore with exit code 1 and no message. That one is explained: SDK 11 builds in a server that all sessions of a user share, and another session ended and took it along. Plain `dotnet build` does exactly the same when its server is killed, and the build after it is right on both sides. `DOTNET_CLI_USE_MSBUILD_SERVER=0` avoids it. Playwright does not build without steps of its own.

**What this found, and what is fixed:**

- **Wrong without a word, since milestone 1.** A compiled file that another project copies only if newer (`CopyToOutputDirectory="PreserveNewest"`) stayed as it was after an edit. There was a check against this, but it came before we knew which files are copies of what we compile. Now it is copied like any other. Which files those are is only certain when all were copied, so such a build is always recorded whole.
- **The same for a project's own file,** if it is copied only if newer and has a target path of its own (`ContentWithTargetPath`). After a recording in which it did not have to be copied, or the first one over a build of the real `dotnet`, an edit to it went unnoticed. The recorder now takes MSBuild's list of what is to be copied. [verify_copies.sh](accel/verify_copies.sh) checks it.
- **An old version in `*.deps.json`.** MSBuild does not write that file again when only the commit changed. With versions from tags, a worktree that took over a build recorded after a commit got the version of the one before. It is now given the version that MinVer made; if it cannot be told which that is, the build stays off the shelf.
- **Files that an earlier build copied,** and a later recording does not mention, were not on the shelf: those of the package EmptyFiles, which come with Verify. The next worktree went without them. The same went for an empty folder that the SDK makes for static web assets.
- Spectre.Console was left to MSBuild after the first new file: it lists its own output as an item, which we took for a file to be copied.
- The first build on a machine was not put on the shelf, because NuGet had just unpacked the packages.
- The shelf held four builds, so a few worktrees that went their own way pushed out the one that the next needed. Now it holds 16, or 1 GiB.
- What is on the shelf had no checksum.
- Targets that are never started, such as those for publishing, kept a build from being replayed.
- An empty folder that MSBuild makes for generators was missing.

[verify_shelf.py](accel/verify_shelf.py) tries 47 ways in which a worktree can differ, commits among them, and then damage, kills and races. All are right in a made-up repository of 22 projects with unusual settings, and the first 30 in fglair-dotnet: embedded, missing and mapped debug information, `file`-local types, caller paths, resources, links, several frameworks, and a web application with its tests.

### A commit in the same worktree

Where the commit is written into the assemblies, every commit used to be recorded again. Now a build from the shelf replaces the old one in place, mostly the one that was recorded here before. Everything else that a take-over checks has to hold, so a commit with a new file or a changed project is only fast if it was built before it was committed, which is the usual order.

| | `dotnet build` | First commit | Later commits | Faster | Compiled |
|---|---|---|---|---|---|
| Buildalyzer | 1.98 s | 0.09 s | 0.05 s | 36x | 0 of 5 |
| dotnet-outdated | 1.78 s | 0.53 s | 0.06 s | 30x | 0 of 8 |
| FusionCache | 3.06 s | 0.31 s | 0.16 s | 19x | 0 of 33 |
| JustSaying | 2.45 s | 0.82 s | 0.24 s | 10x | 1 of 28 |
| minver | 2.12 s | 0.24 s | 0.23 s | 9x | 4 of 22 |
| EfficientDynamoDb | 1.58 s | 0.24 s | 0.20 s | 8x | 0 of 8 |
| Spectre.Console | 9.74 s | 6.00 s | 1.38 s | 7x | 2 of 19 |
| Polly | 21.15 s | 8.89 s | 5.97 s | 4x | 10 of 45 |
| DynamoDB.SourceGenerator | 6.53 s | 5.97 s | 3.65 s | 2x | 1 of 8 |
| NodaMoney | 5.05 s | 3.73 s | 3.29 s | 2x | 25 of 25 |

An empty commit in a folder that was just built, 30 December. `dotnet` and later commits are medians of five, by turns; the first commit is one run, and there generators are tried. **The machine was busy,** with a load of 15 to 35 on its own and other work, so take the ratios as rough. NodaMoney, with versions from tags, went from height 9 to 10 at the first commit. A build that was taken over is not saved again, so the one from the shelf stays a digit shorter, and all 25 are compiled at every commit until the next recording. What the others compile every time: in Polly and minver, test projects that hold a name in a way we do not know; in JustSaying and Spectre.Console, test projects that are never made the same twice; in DynamoDB.SourceGenerator, a project whose generator makes something else at each commit.

What is different from a take-over in a new worktree:

- **MSBuild leaves alone what has not become older than its inputs.** After a commit it does not write `*.deps.json` again, so that file keeps the version of an earlier commit. We leave it too, if no project file or package is newer. If one is, the build is recorded.
- Files left over from the old build, which MSBuild would remove, mean a recording. So does a project that would have to be restored.
- What a generator makes is compared between two commits and not two places, and trusted for commits only.
- A build that is killed while it replaces the old one leaves no plan behind, and the next one starts afresh.
- One line of text can be missing: in dotnet-outdated, "1 of 4 projects are up-to-date for restore." in a worktree that takes over from one that took over itself. The files are right.

Running it on eleven repositories found the first of these, and that the same file was wrong on the shelf. The made-up repository could not show it, as it has no versions from tags.

### New, renamed and removed source files

A new source used to mean a recording. It changes only three things: the compiler's command line, the hash in `*.csproj.CoreCompileInputs.cache`, and what has to be watched. Now we change these ourselves, in the same worktree and when a worktree takes over a build.

| `dotnet` / stand-in | JustSaying | FusionCache | NodaMoney |
|---|---|---|---|
| New source file | 6.53 s / 1.27 s | 6.36 s / 1.48 s | 5.33 s / 1.41 s |
| The same file removed | 5.96 s / 1.08 s | 6.29 s / 1.39 s | 5.09 s / 1.41 s |
| An edit, for comparison | 4.17 s / 0.37 s | 5.77 s / 1.13 s | 4.54 s / 0.85 s |

Medians of five by turns, 30 December. **The machine was busy,** with a load of 20 to 38, so only the ratios are of use: 4 to 5 times as fast. Before this, a new file took as long as with `dotnet`. A recording did not become slower: 3.23 s before, 3.29 s now in FusionCache.

**A shortcut must first reproduce what MSBuild did in this repository.** So the list is only changed if

- we would have put the old one in the same order. In 13 repositories our rule gave the order of all 216 compilations
- the old hash comes out of the old list. It did in 214 of the 216. In the other two a package adds sources afterwards, so only the project's own part of the list is compared
- at least one source is there only because of the SDK's own pattern
- nothing in a project file, a package or the SDK can be about the file. A property that we cannot read can be anything
- MSBuild itself does not leave the file out. The recorder asks it for `DefaultItemExcludes` after evaluation, so options, `Directory.Build.rsp` and imports are all in it
- no `.resx` is beside it, it does not bring or end an `.editorconfig`, and git does not ignore it

Otherwise the build is recorded, and `explain` says why. A new, edited, renamed and removed source, and one in a new folder, were all built without a recording in 13 of 13 repositories, and the real `dotnet` had nothing to compile afterwards.

[verify_sources.py](accel/verify_sources.py) tries 59 ways in which a source can mean more than one more file to compile, and 14 in which the build is killed half way. All are right with the SDKs 9, 10 and 11, and when another worktree with these changes takes over the build with SDK 10. In real repositories the scenarios of `verify_shelf.py` that add, rename or remove sources, with commits among them, were right too: 16 in each of JustSaying, FusionCache, minver, NodaMoney and cli, none of them recorded.

**What this found:**

- **Wrong without a word, in a take-over:** a folder that only the new worktree has was not looked into, so sources in it were left out.
- **The SDK leaves out all of `OutputPath`,** not only the folder below it where the output goes. A source there was compiled when `dotnet` would not have.
- After a take-over, the first new file in that worktree was recorded.

### What we learned

- **`dotnet` leaves out different things while it restores and while it builds.** With `-p:DefaultItemExcludes=…` in `Directory.Build.rsp`, SDK 10 uses the option only for the build, and then compiles its own output the next time.
- **SDK 11 builds in one server for all sessions of a user.** If the session that started it ends, a build in another one stops with exit code 1 and no message, with the real `dotnet` too. `DOTNET_CLI_USE_MSBUILD_SERVER=0` avoids that.
- **The order of files on the command line comes from sorting,** not from the file system, on the three SDKs tried.
- MSBuild's hashes can be made: `Hash` is SHA-256 over the items with U+2028 after each, `*.assets.cache` starts with one over the parameters, and NuGet's is FNV-1a over pieces of 4096 bytes.
- `WriteCodeFragment` breaks a string after 81 characters and then after every 80, up to a length of 255.
- `file`-local types are named after the SHA-256 of their file's path, and xUnit v3's entry point after that of the project's.
- Sources from generators are compressed 1024 characters at a time with a flush at the end, other embedded sources in one piece.

### Recommendation: go on

Keep this, and use it every day behind `BLOOD_DOTNET=explain` before anything is built on it. Next, in this order:

1. **Projects that build with their own generator,** the only ones below 3x. Their first take-over compiles to see whether the generator can be believed. That could be done ahead of time, when nobody waits.
2. **A method that holds the path, beside locals or lambdas.** Such an assembly is compiled in every worktree. In Brighter they are 74 of 75, and nearly all of the time.
3. **A version of another length** without compiling, or at least once and not at every commit: save a build that was taken over, if much of it was compiled.

Done since the first version of this list: new and removed source files; builds are put on the shelf by a process of its own, so nobody waits for it and a crash there cannot fail a good build; versions from tags; plans over 16 MiB are read, though we have not had one to try it on; F#, gRPC and packages made with every build; versions from Nerdbank.GitVersioning; hard links; and web projects, with a key of their own.

## Builds that are not edits

Measured on 29 December with the machine to itself, warm servers, one run each unless it says otherwise. NuGet's audit is off, because it now fails FusionCache.

| `dotnet` / stand-in | NodaMoney (.NET 11) | JustSaying (.NET 10) | FusionCache (.NET 10) |
|---|---|---|---|
| Nothing changed | 1.31 s / 4 ms | 1.52 s / 4 ms | 1.74 s / 4 ms |
| One method body | 1.95 s / 0.70 s | 1.75 s / 0.26 s | 3.20 s / 1.35 s |
| New source file | 2.65 s / 2.47 s | 2.34 s / 2.48 s | 3.31 s / 3.45 s |
| A comment in a project file | 1.86 s / 1.92 s | 1.74 s / 2.19 s | 3.29 s / 3.02 s |
| A commit | 2.62 s / 2.63 s | 2.38 s / 2.48 s | 3.27 s / 3.30 s |
| Fresh worktree | 3.33 s / 2.85 s | 3.11 s / 2.90 s | 5.62 s / 3.95 s |

**The last four rows were the gap.** They are also what coding agents do all day. Three of them are closed by [milestone 2](#milestone-2-a-fresh-worktree-takes-over-a-build); a change to a project file is still recorded.

### 1. A fresh worktree takes over what another one built

**Built since, see [milestone 2](#milestone-2-a-fresh-worktree-takes-over-a-build).** This is the experiment that came before it.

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

Built on 29 December. **Keep both.** `run` starts the program itself, and `test` has a runner of its own for Microsoft.Testing.Platform, with next to nothing on top of the program. VSTest is still run by the real `dotnet test --no-build`.

| .NET 11.0.101 | Nothing changed: `dotnet` | Stand-in | After an edit: `dotnet` | Stand-in | Program or tests alone |
|---|---|---|---|---|---|
| `run`, console program | 653 ms | **18 ms** | 678 ms | **29 ms** | 15 ms |
| `test`, one small VSTest project | 1,389 ms | 928 ms | 1,413 ms | 932 ms | not measured |
| `test`, one small Microsoft.Testing.Platform project | 1,167 ms | **602 ms** | 1,202 ms | **623 ms** | 608 ms |
| `test`, JustSaying's 304 unit tests (.NET 10.0.405) | 3.77 s | **1.76 s** | 4.05 s | **2.04 s** | 1.75 s |

Medians on a shared machine, at a load of 8 to 16 for `run`, 3 to 7 for VSTest and 2 to 5 for the Platform. The small Platform project alone is timed while it speaks to a pipe, as it does under `dotnet test`; started by hand it takes 230 ms, because xUnit then uses another runner. `run` on 10.0.405, at a load of 11: 1,003 ms against 21 ms, 1,035 ms against 32 ms after an edit, program alone 17 ms. The first time costs more than `dotnet`, because the build is recorded: 7.9 s for JustSaying's tests in one run, and 14.7 s against 11.5 s for Polly's.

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

**The build is ours, and for Microsoft.Testing.Platform so is the runner.** `test` builds with targets of its own, so it has a plan of its own, recorded with a test step that does nothing.

- **Our runner** starts the test programs, speaks the SDK's pipe protocol (`dotnettestcli`) with them, and prints and returns what the SDK does: on a pipe, on a terminal with its progress lines, in GitHub Actions and Azure DevOps, and for Ctrl-C.
- **It is not trusted at once.** The first time, the real `dotnet test --no-build` runs the tests and we look on. Only if it starts the programs with the arguments, folder and environment that we expected, and nothing else, do we start them from then on.
- **On top of the test program** it adds 2 to 8 ms, so the gate of 50 ms is met. In LocalSqsSnsMessaging and JustSaying it adds -10 and 8 ms, against 405 and 446 ms for `--no-build`.
- **Everything else is the real `--no-build`**, after our build: VSTest, versions 10.0.1xx and 10.0.3xx, and what is listed below.

**Compared** by [verify_test.py](accel/verify_test.py), and no difference is left on what follows:

| | Runs compared | SDKs |
|---|---|---|
| A test program that says anything we tell it to, also nonsense: failures, retries, crashes, broken messages, Ctrl-C. Output compared line by line, with colours and links on a terminal | 156 on a pipe and 156 on a terminal for each | 10.0.405, 11.0.101 |
| xUnit and MSTest on the Platform, several projects and frameworks, edits, failing builds, launch settings, reports | 49 to 51 on a pipe for each; the same on a terminal for 10.0.405 and 11.0.101 | 10.0.111, 10.0.301, 10.0.404, 10.0.405, 11.0.100, 11.0.101 |
| VSTest | 58 for each | 10.0.405, 11.0.101 |

One thing depends on the moment: the line of a running program is drawn anew every half second. If `dotnet test` is ended by a signal right after a test, that line sometimes does not count the test yet, where the real one does. We found that on 31 December, in 5 of 988 runs on a busy machine.

In real repositories Kevlar.Tests (3,756 tests), LocalSqsSnsMessaging (344) and two projects of JustSaying gave the same output through our runner. Polly.Core and GloSharp gave the same too, with the tests left to the real command.

**Left to the real command**, and `explain` says so:

- *Results to merge.* Version 11 makes one file of the coverage or test reports of several programs. That is a further program to start, and we do not. We find out beforehand, or by looking on. If it still comes as a surprise, we say on standard error that the files were left as they are, and the real command does it from the next time. Polly's tests are such a case.
- *Options we have not studied*, such as `--timeout`, `--test-modules` and a `testconfig.json` beside the program.
- *Terminals we do not know*, and builds that cannot be replayed, such as those of GloSharp's tests.
- *For VSTest:* a build with errors, or with warnings on a terminal; coverlet.msbuild.

#### In a fresh worktree

Built on 31 December. The first `test` or `run` in a worktree takes over a build, as `dotnet build` does, and so does the first after a commit that is written into the assemblies.

| First command in a fresh worktree | `dotnet` | Stand-in | | The same command again |
|---|---|---|---|---|
| `run`, console program | 0.75 s | **0.03 s** | 25x | 0.02 s |
| `test`, two small Microsoft.Testing.Platform projects | 2.24 s | **0.69 s** | 3.2x | 0.65 s |
| `test`, two small VSTest projects | 2.23 s | **1.34 s** | 1.7x | 1.30 s |
| `test`, JustSaying's unit tests (.NET 10.0.405) | 7.76 s | **2.61 s** | 3.0x | 1.92 s |
| `test`, NodaMoney's smaller test project (VSTest) | 6.86 s | **2.43 s** | 2.8x | 2.48 s |

Medians of 5, by turns, in new worktrees, on .NET 11.0.101 where nothing else is said, at a load of 9 to 16 on 16 cores. The two real repositories varied much with the load: `dotnet` took 5.4 to 10.6 s for JustSaying and 6.4 to 15.2 s for NodaMoney. In JustSaying one or two of the five assemblies are compiled every time; elsewhere none is.

- **The programs are started by us at once.** How they are started is kept by recording and not by worktree, with the path of the checkout taken out. It also stays good when a source is added. Only a commit that changes a version made from git tags needs the real `--no-build` once more.
- **`build`, `test` and `run` share what they compile.** Before, an edit was compiled once by each of them, and its warnings were repeated; and after a new source that one had taken in, the next one recorded. Now each looks at what the others compiled here, by what went into it.
- **Compared** by [verify_mixed.py](accel/verify_mixed.py), a new check: 35 sequences in which the commands take turns with edits, commits, errors, lost and spoilt files. All are right with both runners on 10.0.405 and 11.0.101. `verify_shelf.py` and `verify_adopt.py` can now do `test` and `run` too, and are right with JustSaying, NodaMoney, minver and small projects.
- **Found on the way, wrong without a word:** a project whose last source was deleted got attributes that MSBuild leaves out then, which is recorded now; and a copy of an assembly that something else had changed stayed so if the next build ended in an error and the source was then put back.

**Different from the real one:**

- Nothing is printed until the build has ended, which shows most when it is recorded. On a terminal the last line, "Build succeeded in", gives the shorter time. VSTest's lines come in another order, because all projects are built before the first is tested.
- Where the SDK itself breaks down over what a program says, we print the same error without its .NET stack trace.
- Ctrl-C twice on version 11 always returns 3. The real one returns 3 or 137, by a race in it.
- The real `dotnet test` leaves a socket in `/tmp` with each run. We leave none.

**What it costs.** About 2,200 lines of Blood that follow 10.0.4xx and 11.0.1xx. The protocol is not documented, so each new feature band has to be read and compared before our runner takes it on; until then it gets the real `--no-build`, not a guess. `verify_test.py --only talk` does the comparing.

**Next, if wanted:** merging results, which would bring in projects like Polly.Core that collect coverage for two frameworks. VSTest is not worth it: `dotnet test x.dll` would save 325 ms, but is another command with other output.

### 3. One edit should not compile 24 assemblies

One method body in FusionCache compiles 24 of its 33 assemblies, as the SDK makes no reference assembly for `netstandard` and .NET Framework. **It makes one if asked,** so there is nothing for us to build:

```xml
<ProduceReferenceAssembly>true</ProduceReferenceAssembly>
```

An edit inside a method, whole solution, .NET 11.0.101, 2 January 2027. Medians of 3, with other builds running:

| | Compiled | With the property | Time | With the property |
|---|---|---|---|---|
| FusionCache, `dotnet` | 24 | **3** | 5.7 s | **2.0 s** |
| FusionCache, stand-in | 24 | **3** | 3.3 s | **1.5 s** |
| mutato, `Mutato.Runtime`, `dotnet` | 9 | **4** | 10.3 s | **3.6 s** |
| Shouldly, `dotnet` | 8 to 10 | **4** | 12.4 s | **6.3 s** |

**And it is rarely needed.** In the sessions of agents, of the builds that came after an edit and named a project, 41 of 2,986 made an assembly again that could have been spared, even if every edit had been inside a method. Where no project was named we took it for the whole solution, which is the most it can be: 204 of 3,439 over all. The repositories were mutato, Shouldly, JustSaying, Brighter and LocalSqsSnsMessaging. The Playwright port that agents work on is .NET 10 throughout, and has reference assemblies already.

We would have had to ask Roslyn for a reference assembly behind MSBuild's back, and show that the dependents come out the same. The property is a line in a repository, and helps the real `dotnet` as well.

Analyzers are not the cost here: without them the same edits took 1.10 s instead of 1.12 s, and 0.21 s instead of 0.24 s.

### 4. Record less often

- **Keep several plans,** chosen by the contents of the project files, so that switching back to a branch does not record again.
- **A commit:** 22 of 38 reference assemblies came out exact when only the commit was replaced. Since milestone 2 whole assemblies can be given another commit too, but only when a worktree takes over a build.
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
| A source file added or removed | Change the plan, if it is certain what MSBuild would do with the file. Otherwise record again |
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
| Unoptimised code, PDB (**done**) | 71 |
| Embedded sources in the PDB (**done**) | 61 |
| Reference assembly (`/refout`) (**done**) | 46 |
| Documentation file (**done**) | 34 |
| Real signing (**done**) | 23 |
| Executable (**done**) | 17 |
| A generator that produces something | 14 |

- **Debug builds are done.** `csc` writes unoptimised code and its PDB byte for byte as Roslyn does, with what edit and continue needs: see [DESIGN.md](DESIGN.md#debug-builds). So are the other options that these compiles pass, and reference assemblies, documentation, signing and executables.
- **Generators matter less than feared.** All 71 compiles pass analyzers to the compiler, but in 57 no generator wrote anything. `csc` now knows that in advance for the generators of the .NET SDK, and runs the others: see [DESIGN.md](DESIGN.md#analyzers-and-source-generators).
- **Missing diagnostics are the real obstacle.** `csc` accepts wrong code, so it cannot be the only compiler in a build. Nullable analysis and ref safety are done, but it still accepts 1,283 of the 8,958 snippets of Roslyn's tests with errors in bodies. So it writes the output at once, and Roslyn [checks the same code behind it](#our-compiler-in-real-builds).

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
| 2, built | A fresh worktree adopts the output of another, natively, MSBuild's caches included | on the 10 repositories: the same tree as `dotnet build`, and a real `dotnet build` afterwards compiles nothing; at least 3x faster |
| 3, built | `dotnet run` and `dotnet test` | same output and exit codes; 50 ms or less on top of the program. Met by `run`, and by `test` for Microsoft.Testing.Platform on 10.0.4xx and 11.0.1xx. VSTest has the same results, but adds what `--no-build` does |
| 4, dropped: [a property does it](#3-one-edit-should-not-compile-24-assemblies) | Do not compile dependents whose references changed only inside | FusionCache's body edit at least 2x faster, trees identical |
| 5 | Several plans; new files, project edits that change no step, commits; refuse projects rather than builds | recording only for real project and package changes; 18 of 23 repositories taken on |
| 6, built | `csc`: sources and Source Link in the PDB, reference assemblies, executables; then in the driver for builds without a compiler server, with Roslyn checking behind it | byte-identical to Roslyn on the compiles above. Met by 221 of 268, with 41 left to Roslyn and 1 different |
| 7, dropped for now | Native evaluation for `Microsoft.NET.Sdk` and `.Web` | whole evaluations identical on the corpus; anything else refused |
| 8, dropped for now | Restore from a lock file; plans that work on another machine | a clean CI build at least 2x faster |

Milestone 1 is worth having on its own, and tells us whether the rest is.

## Risks

| Risk | Response |
|---|---|
| A stale plan gives a wrong build. This is the worst failure: it is silent | Refuse when unsure. `check N`: one in N builds is made again by MSBuild, and the trees are compared |
| Roslyn's server protocol is internal and changes. The SDK's server rejected a request without a field that newer Roslyn has removed | Test per SDK version; otherwise start `csc` as a process |
| Microsoft makes MSBuild faster. .NET 11 did | Measure against the newest SDK. The check itself is over 100x faster than a no-op build today |
| Real edits stay limited by the compiler | That is this repository's reason to exist |
