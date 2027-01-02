# A C# compiler designed for Blood

Status: 2 January 2027. It compiles 16 real assemblies, Roslyn's own two among them, to files that are **byte for byte what Roslyn writes**, on all cores, both in Release and in [Debug](#debug-builds). It reports the everyday errors and warnings, **nullable warnings and ref safety errors included**, with Roslyn's codes, positions and texts, but it still accepts some wrong programs (see [Errors](#errors)). When it meets a feature it does not know, it says so. It takes the options that real builds pass: libraries and programs, resources, strong names, reference assemblies, documentation, and PDBs beside the assembly or in it. Of 268 compilations recorded from builds of eight repositories it makes 221 as Roslyn does and leaves 41 to it ([the others](BUILD.md#our-compiler-in-real-builds)).

## The idea in one paragraph

Roslyn is a compiler and an IDE engine: immutable trees, lazily filled symbols, any question answerable at any time from any thread. A batch `csc` needs none of that. It can run in strict phases, where each phase fills flat tables, freezes them and hands them to every core to read without locks. C# suits this well because a method's signature never depends on a method's body. Once signatures are frozen, every body can be compiled independently.

## Where the time goes today

Roslyn compiling its own C# project (557,000 lines, 1,172 files), fully warmed up, 16 threads, Ryzen 7 8845HS:

| Phase | Time | Share |
|---|---|---|
| Read and parse | about 0.11 s | 5% |
| Open references | 0.02 s | 1% |
| Declarations | 0.15 s | 7% |
| Bind and analyse bodies, lower, write IL | about 1.9 s | **87%** |

- That run allocates 1.9 GB, about 740 bytes for every token in the source.
- Nullable analysis is only 0.2 to 0.3 s of it.
- Parsing cannot carry this project. An infinitely fast parser saves 5%. **The design stands or falls on method bodies.**

## Byte-identical assemblies

Same source, same options, same references, `cmp` on the two files. Reference compiler: `Microsoft.Net.Compilers.Toolset` 5.16.0-1.26618.5.

| Assembly | Bytes |
|---|---|
| Microsoft.CodeAnalysis.CSharp | 6,718,976 |
| Humanizer | 4,360,192 |
| Microsoft.CodeAnalysis | 3,074,048 |
| Npgsql | 1,477,632 |
| LiteDB | 1,219,072 |
| Brighter | 986,112 |
| Newtonsoft.Json (net6.0) | 726,016 |
| FluentValidation | 491,008 |
| FusionCache | 388,096 |
| AutoMapper | 310,272 |
| CsvHelper | 302,592 |
| JustSaying | 289,280 |
| Polly.Core | 210,432 |
| Serilog | 167,424 |
| NodaMoney | 137,216 |
| MediatR | 114,176 |

**These were all worked on until they matched, so they do not say how the next project will do.** This does: the share of method bodies that were right the first time each project was compiled, before anything was fixed for it.

| First contact | Bodies right |
|---|---|
| First six projects (Polly, NodaMoney, FusionCache, JustSaying, Brighter, Humanizer) | 19,137 of 19,192 (99.7%); Humanizer crashed the compiler first |
| Next eight (Serilog, FluentValidation, Newtonsoft.Json, CsvHelper, MediatR, AutoMapper, Npgsql, LiteDB) | 24,724 of 25,182 (98.2%) |

One of the fourteen files, MediatR, was identical at first contact. A new project should be expected to compile nearly all its bodies and still need something fixed.

## Byte-identical PDBs

With `/debug:portable` all 16 assemblies and their PDBs are byte for byte Roslyn's as well: 110,827 methods, 94,210 of them with sequence points.

- **A debug point is a field of a bound node** (`Node.point`: none, hidden, or an index into spans). The lowering carries it along where Roslyn wraps a node in a `BoundSequencePoint`. The emitter turns points and scopes into marks (`emit/debug.blood`), which get their places once the method is laid out. Each worker keeps its own, and they are merged with the bodies, so a PDB too is the same at any thread count.
- **The same instructions with and without.** `/debug` changes nothing in the assembly but the debug directory, and what hangs on the hash. Rows for types that only the PDB mentions go into the assembly's tables, as Roslyn's do, so the PDB is gathered (`write/pdb.blood`) before those are full.
- **A PDB names its compiler.** Roslyn writes its own version and that of the .NET it runs on into it. Both are constants in `write/pdb.blood`, those of the reference compiler here; with another .NET under Roslyn the files differ in that string.
- **Paths are full ones,** so two PDBs can only be the same if they were built from the same place.
- **Forms:** `/debug`, `/debug:portable`, `full` and `pdbonly` (portable too, as Roslyn does outside Windows), `/debug+`, `/debug-`, `/pdb:`. `/debug:embedded`, `/embed`, `/sourcelink` and `/pathmap` as well.

## Debug builds

With `/debug+ /debug:portable /optimize-`, which is what the SDK passes for Debug, all 16 assemblies and their PDBs are byte for byte Roslyn's. So they are with `/debug+ /optimize+`, for which Roslyn has rules of its own (`d.debug` and `d.debug_plus` here).

- **Mostly less is done.** The optimiser (`emit/optimize.blood`) and the merging of blocks and slots are left out, conditions and results go through locals, and each `{`, `}` and jump gets a `nop` or a point to stop at. Closures are not merged, lambdas are not turned into static ones, and the state machine of an async method is a class with a field for every local.
- **Every long-lived local has a reason.** `Var.role` is Roslyn's `SynthesizedLocalKind`. It decides which temporaries get a slot of their own, in what order, and what the PDB says about them.
- **Edit and continue needs a map from the old method to the new one.** The PDB has three rows for it: the slots, the lambdas with their closures, and the states of a state machine. Each names the place in the source that a thing comes from (`emit/trace.blood`). Which place that is for a temporary is not written down anywhere: often it is the syntax that Roslyn's factory was last set to, such as the last test of a pattern or the last `await` that was moved out of an expression. `Before.syntax` in `lower/spill.blood` and `trace.last` follow that.
- **The assembly is only comparable at the same path**, as the PDB's path and hash are in it.

**On code that we did not work from:** four samples of 325 correct snippets of Roslyn's own tests (at least 500 bytes each; 1,190 different ones) were compiled as Debug. 290 were refused and 12 had no reference. Of the 998 that we compiled, 897 were the same and 101 were not. Those 101 all differ in Release too, so none is only in Debug. See [What is not done](#what-is-not-done).

## Time and memory

Whole process, from start to written file. Ryzen 7 8845HS, 16 threads. Medians of 9 runs (ours) and 3 runs (Roslyn, cold start, no analyzers).

| Assembly | Ours, 1 thread | Ours, 16 threads | Memory | Roslyn, cold | CPU time | Memory |
|---|---|---|---|---|---|---|
| Microsoft.CodeAnalysis.CSharp | 0.76 s | **0.42 s** | 275 MB | 8.7 s | 59 s | 851 MB |
| Microsoft.CodeAnalysis | 0.30 s | **0.20 s** | 118 MB | 3.9 s | 24 s | 457 MB |
| Humanizer | 0.25 s | **0.15 s** | 134 MB | 3.1 s | 19 s | 440 MB |
| Npgsql | 0.14 s | **0.09 s** | 63 MB | 2.4 s | 11 s | 310 MB |
| Newtonsoft.Json | 0.09 s | **0.06 s** | 47 MB | 1.6 s | 7.8 s | 259 MB |

- **Cold Roslyn is mostly the JIT.** The fair opponent is a warm compiler server: 2.1 s for the first row, on 16 threads. Against that we are about **2.8x** faster on one thread and **5x** on 16.
- **The table is from before errors and nullable analysis.** What they add was measured in turns on a busy machine on 29 December, so compare the columns with each other, not with the table above:

| Assembly | 1 thread, with errors | plus nullable | 16 threads, with errors | plus nullable |
|---|---|---|---|---|
| Microsoft.CodeAnalysis.CSharp | 0.95 s | 1.41 s | 0.53 s | **0.62 s** |
| Microsoft.CodeAnalysis | 0.35 s | 0.51 s | 0.22 s | **0.25 s** |
| Humanizer | 0.27 s | 0.35 s | 0.16 s | **0.17 s** |
| Npgsql | 0.16 s | 0.20 s | 0.10 s | **0.11 s** |
| Newtonsoft.Json | 0.10 s | 0.13 s | 0.07 s | **0.08 s** |
| Polly.Core | 0.04 s | 0.05 s | 0.03 s | **0.04 s** |

- **Nullable analysis costs 21% to 48% on one thread and 6% to 17% on 16**, because it runs with the bodies. Peak memory for the largest project goes from 301 to 334 MB. Everything should be measured again on an idle machine.
- **Ref safety costs too little to measure here.** With and without it, the CPU time of six projects differed by less than the noise of a busy machine, and peak memory by at most 1 MB more. Most bodies have no reference in them and are not gone over.
- **We still do less work:** a long tail of rarer checks is missing, and Roslyn's time includes it.
- **Only bodies are compiled in parallel:** 0.42 s of work takes 0.07 s, plus 0.01 s to merge. Everything else (reading, parsing, declarations, writing the file) still runs on one thread and is most of what is left. The machine has 8 cores, and going from 8 threads to 16 gains nothing.

## What is proven phase by phase

| | Roslyn, warm | Blood | |
|---|---|---|---|
| Lex and parse 26 MB, 1 thread | 390 ms | 70 ms | **5.6x** |
| Lex and parse 26 MB, 16 threads | 60 to 150 ms | 15 ms | 4x or more |
| of which lexing, 1 thread | 180 ms | 40 ms | 4.5x |

- **Tokens:** 1,172 of 1,172 files identical in kind and position (2.6M tokens). On Roslyn's own test sources, 2,149 of 2,150 (9.6M tokens). The miss is a Shift-JIS file.
- **Trees:** identical in all 1,172 compiler files (2.3M nodes), all 2,146 comparable test files (9.8M nodes), and all 65,730 valid snippets found in the strings of Roslyn's tests.
- **Rejecting bad code:** of 77,480 snippets that Roslyn's parser rejects, 75,035 are rejected here too. About 2,000 of the rest are members outside a type. The other 443 mostly need the lexical checks listed below.
- **Method bodies, speed, at an earlier stage:** about 40,000 bodies on one thread took 0.24 s, against 3.9 s for warm Roslyn. Lambdas, async and iterators were not in it then. Binding and emitting all 43,613 bodies now takes 0.41 s.

## What is not done

- **Diagnostics:** a long tail of rarer codes. See [Errors](#errors).
- **Three known differences in the output** for small test files, none of them in the 16 assemblies: the order of custom attributes on some fields (`ci`), five method rows (`cl`), and a lambda with default parameters (`co`), which is refused. An earlier note that all test files matched was wrong.
- **Unusual code can come out different without a word.** About one in ten of the snippets of Roslyn's tests that we compile gives another file than Roslyn's (`tools/debug/snip.py`), in Release as in Debug. Of 88 such snippets, at least 56 have other instructions; the rest differ in rows, such as attributes, or in order. Some of them **behave differently**: a struct's constructor with `: this()` leaves out the field initializers (snippet 132640), `[CallerMemberName]` in an explicit implementation gives `I.Add` for `Add` (33469), and a constant NaN has the other sign (131926). They have not been sorted yet.
- **PDB:** `#line` with a span and `#pragma checksum`, which are refused only with `/debug`.
- **Options:** `/deterministic-`, `/platform` other than AnyCPU, language versions before C# 12.
- **Documentation files:** `<include>`, extension blocks, XML that is not well-formed. All of these are refused.
- **Features refused:** calls with `dynamic` arguments (they gave wrong IL until 29 December), `dynamic` or 8-element tuple equality, user-defined `&&`, fixed buffers, some function pointer forms, extension operators, unions and closed classes, inline arrays of 31 elements or more, indexers that only set, lambdas with default parameter values, partial members other than methods, `nint` where `IntPtr` is no number yet (targets before .NET 7), `with` on a type parameter, arguments out of order in expression trees, and a few rarer ones.
- **Lexer:** checks on directives, raw-string indentation and escapes; Unicode letter categories; non-UTF-8 files.
- **Decimal constants** follow .NET 11's arithmetic. Roslyn's own result depends on the .NET version it runs on.

## Principles

1. **Everything is a `u32`.** Names, nodes, types, symbols and methods are indexes into tables. Equality is an integer compare. This is also what Blood's ownership rules want: one owner per table, no object graph.
2. **Phases freeze.** A table is written in one phase and read-only afterwards. Workers borrow frozen tables and return owned results. No locks, no lazy fields.
3. **Never allocate per node.** Each worker keeps scratch buffers, cleared after each method and never freed until exit.
4. **Do not build what batch mode does not need.** No trivia, no parent-linked trees, no public object model.
5. **The slow path is separate.** Working code should never pay for error messages. The parser stops at the first syntax error and records where it was.

## Data model

| Table | Layout | Replaces |
|---|---|---|
| Tokens | kind `u8`, start, end, name: 13 bytes | token objects plus trivia |
| Nodes | kind, first and last token, main token, start of child list: 20 bytes, plus 4 per child | green and red trees |
| Names | hash table to `u32`; known words are ids 0 to 126 | .NET strings |
| Types | interned; `List<int>` has one id | structural type comparison |
| Members | per type, sorted by name id | dictionaries of lists |
| Extensions | name id to candidate methods, all assemblies | walking every `using` scope |

**Node kinds keep Roslyn's numbers**, and children come before parents, so a tree is one array that can be walked from front to back without recursion. An earlier draft had 13-byte nodes with two operands. The larger node costs little and makes every tree directly comparable with Roslyn's.

**Types made inside bodies.** Bodies create new constructed types after the type table is frozen. Each worker therefore goes on from its own copy of the table, so equality remains an integer compare inside a worker, and what it added is merged afterwards.

## Phases

| # | Phase | Parallel over | Freezes |
|---|---|---|---|
| 1 | Map files, lex, parse | files | tokens, nodes |
| 2 | Merge names, map references | then shards | names, reference index |
| 3 | Declare types, join partials | files, then merge | namespaces, type ids |
| 4 | Resolve bases and constraints | types; cycles found by graph walk | hierarchy |
| 5 | Resolve signatures, constants, attributes | types; constants by dependency order | members, extension index |
| 6 | **Compile bodies** | methods, work-stealing | per-method IL and fix-ups |
| 7 | Lay out and write PE and PDB | tables, then method blobs | output file |

Phase 5 is the awkward one. Constants, enum values, default arguments and attribute arguments are expressions, so it needs the expression binder on a restricted diet, plus cycle detection.

## Method bodies: the 87%

Roslyn builds a syntax tree, a bound tree, several flow analyses over that tree, then a chain of rewriters (locals, closures, iterators, async, spilling), each allocating a new tree. Here one worker takes one method from start to finish with everything still in cache:

1. **Bind** nodes into a flat, typed instruction list.
2. **Overload resolution** filters by argument count and cheap type tests before full applicability, using precomputed member tables. Results for lambda arguments are memoised by parameter types, which removes the repeated rebinding in nested lambdas.
3. **Flow** runs once over one control-flow graph: reachability, definite assignment and nullable state together, as bitsets.
4. **Lower and emit** in one pass where possible. Closures, iterators and async methods take an extra step that uses liveness to decide which locals to hoist.
5. **Output** is IL bytes plus a fix-up list. Final tokens are only known in phase 7.

**In parallel** the unit of work is a type, because what the compiler makes inside a type (closure classes, delegate caches, their numbers) depends only on that type. Workers take types from the largest to the smallest and note how long their tables were before each one. One thread then takes the pieces over in that same fixed order and renumbers them, so the output does not depend on who did what. Checked byte for byte with 1, 2, 3 and 16 threads on all 16 assemblies, and with 5, 8 and 32 on the largest.

## No compiler server

`VBCSCompiler` exists to keep JIT-compiled code and loaded references warm. Here the whole process, from start to exit, indexes 169 references in 3 ms, and mapped reference pages are already shared between processes by the OS. If decoding members becomes a cost, a prebuilt index per reference, keyed by content hash, can be mapped the same way.

## Errors

The compiler first compiles, and only a method that has a problem is bound again by a careful version that says what is wrong. Declarations are checked once, on one thread. As in Roslyn, syntax errors stop everything else, and errors in declarations stop the bodies. `/nowarn`, `/warn`, `/warnaserror`, `#pragma warning` and `#nullable` are respected.

**Correct code must not pay for messages.** The first version of the declaration checks built the name of every member before it knew whether it had to be mentioned. That alone was 200 ms of 760 ms for one project; now the checks take about 30 ms.

Measured on the C# in the strings of Roslyn's own tests, without `/nullable`. "Same" means the same codes at the same positions, all of them, for the whole snippet:

| Snippets that Roslyn | How many | All messages the same | Accepted or rejected as Roslyn does | Crashes |
|---|---|---|---|---|
| stops at a syntax error (sample) | 6,000 of 77,468 | 89.7% | 99.6% | 0 |
| stops at an error in a declaration | 10,788 | 43.1% | 73.4% | 0 |
| takes as far as the bodies: 25,823 correct, 8,958 not | 34,781 | 75.3% | 87.6% | 0 |

- **These are compiler tests, not everyday mistakes.** Much of what is missing is exotic, so the numbers are a lower bound for ordinary code. How far off they are is not measured.
- **On the 14 projects from outside Roslyn** there is no false error or warning. Only CS2023, about the command line, is missing.
- **Refused though correct:** 3,045 of the 25,823 correct ones (12%). Nearly all are the refused features above and say so; in a sample of 8,000, 96 (1.2%) got an error that is simply wrong.
- **Accepted though wrong:** 1,283 of 8,958 with errors in bodies (14%) and 2,865 of 10,788 with errors in declarations (27%). **Until these are closed, a clean compile is no proof that Roslyn would accept the code.**
- **Warnings that are never given,** of the more usual ones: CS8383, CS8519, CS8520, CS8793 (patterns that always or never match), CS7095, CS8359, CS8360 (filters), CS8848, CS9179, CS0078, CS1058, CS0728. The stand-in compares messages too, so it would notice.
- **Largest gaps:** names in odd scopes of pattern and `out` variables (CS0103), and rules of declarations.

## Ref safety

No reference may outlive what it refers to. A walker goes over the bound code of each body that has a reference or a `ref struct` in it, as Roslyn's `RefSafetyAnalysis` does, once and in the order of the source. Each expression has two answers to how far it may go: the reference to where it is, and its value. Calls are judged by `scoped`, `ref`, `out` and `[UnscopedRef]` of the parameters alone. In `unsafe` code the errors are warnings, as in Roslyn. It never touches the IL. What stands for another method (overrides, implementations, partial halves, lambdas and methods given for a delegate) must admit all that the other one does; that is `check/escape/escape_agree.blood`.

| Compared, in the snippets of Roslyn's tests | Messages by Roslyn | The same: code and place | False |
|---|---|---|---|
| Ref safety and what may be passed or returned by reference | 2,062 | 1,652 (80%) | 11 |
| `scoped` that does not fit a delegate (CS8986) | 62 | 58 | 1 |
| `scoped` that does not fit what is overridden or implemented (CS8987) | 47 | 47 | 0 |
| `scoped` that does not fit the other half of a partial member (CS8988) | 18 | 12 | 0 |

- **The 410 that are missing** are mostly in code that also uses a feature we refuse, so nothing is said of it. Only 11 snippets differed in ref safety and nothing else when this was last sorted out. Known: references in expression trees (CS8153), `stackalloc` in a query, and enumerators found through a conversion.
- **The false ones** are in code that Roslyn rejects too, for another reason. Correct snippets and the 14 projects from outside get none.
- Natural types of lambdas with `scoped` parameters or `ref` results need a delegate type of our own making that says so; we refuse them. Before, they silently became `Func` or `Action`.
- Delegate types made for a method group do not keep its `[UnscopedRef]`.

## Nullable analysis

A walker goes over the bound code of each body once more and follows what may be null, as Roslyn's `NullableWalker` does: type arguments are inferred again with their `?`, attributes such as `NotNullWhen` count, and what a loop or a `goto` leads back to is gone over until nothing changes. It never touches the IL.

Real projects build without nullable warnings, so they only show that nothing false is said. To get warnings, **both compilers were given the same real projects with their annotations taken out**: once without any `!` that silences a warning, once without the `?` of reference types.

| Compared | Messages by Roslyn | The same: code, place and text |
|---|---|---|
| 12 real projects as they are | 0 nullable warnings | none here either |
| Roslyn's two projects without `!` | 2,152 | 2,152 |
| Roslyn's two projects without `?` | 8,667 | 8,660 |
| Ten other projects without `!` | 1,246 | 1,246 |
| Nine of them without `?` | 3,599 | 3,596 |
| Snippets of Roslyn's tests with `/nullable` that both accept | 6,275 snippets with warnings | 6,000 snippets (95.6%) |

- **These were worked on until they matched.** At first contact, the other projects gave 4,835 of 4,845 (99.8%). Eight of the ten differences came from five bugs, now fixed. The other two are CS8826, below.
- Humanizer is left out of the row for nine: without its `?` Roslyn gives 45,422 warnings, nearly all of them CS8625 in generated tables. All are the same here.
- In the snippets, 14,706 warnings are right, 507 are missing and 143 are false. The largest groups missing are CS8602 (114) and CS8619 (69), and the most false ones are CS8602 (58). On real code no false warning is known, only two about tuples with another text than Roslyn's.
- Partial methods whose two halves differ only in `?` or in parameter names (CS8826) are not told.

## Analyzers and source generators

These are .NET assemblies written against Roslyn's API, so they need .NET and Roslyn. `csc` does without both when it can, and otherwise runs them itself (`host/`):

1. **Is it needed?** The generators of the .NET SDK (regex, JSON, logging, options, interop) write nothing unless the source has one of their attributes. After lexing, the names in the source answer that. If nothing wakes them and analyzers are off (`/skipanalyzers+`), no .NET is started.
2. **In this process.** Otherwise `csc` loads .NET into itself (`hostfxr`) with a small assembly, `csc-host.dll`, that drives the Roslyn of the SDK. No second program, nothing left running: for CI and single builds.
3. **In a server,** with `/shared`: the same program stays, with Roslyn and the analyzers loaded, behind a socket that only the user can open. It is started by whoever needs it first, takes many builds at once, loads analyzers again when their files change, gives memory back after three idle seconds and leaves after ten idle minutes. If it is stopped in the middle, the compiler does the work itself.

**Or without .NET at all,** if somebody made a library for it: see [below](#compiled-ahead-of-time).

- **Generators and analyzers start at once,** beside our own reading and parsing. We wait for the generators before declarations, as their files are part of the program, and for the analyzers only before writing the assembly, as they may report errors.
- **Suppressors** can take away our own warnings. Only for those does Roslyn compile the code a second time, to find the same warnings itself.
- **Which Roslyn:** that of the SDK in the paths of `/analyzer`, `/roslyn:FOLDER`, or the newest SDK there is. It has to be of SDK 9.0.200 or later.
- **A wrong guess is loud.** If analyzers run anyway and a generator that we took to be asleep wrote something, the build fails and says so.

**Checked:** 14 real projects with their own analyzers and generators, in this process and through the server.

| | |
|---|---|
| Same assembly and PDB, byte for byte | 11 |
| Generators that write something else in each run, with Roslyn too (Serilog, Brighter, Humanizer) | 3: the same when Roslyn compiles the files that ours generated |
| Same messages | 13; in LiteDB, two of our own warnings on obsolete members are worded differently |
| Small sources with awkward analyzers and generators (`tools/host/cases`) | 36 of 36 |
| Regex and JSON generators with the Roslyn of SDK 9.0.317, 10.0.405 and 11.0.101 | same assembly |

**Time,** in ms, medians of 5 (cold: of 3), 30 December 2026. The machine was very busy (load 28 to 79), so only compare within a row, and only roughly.

| | Roslyn, cold | Roslyn's server | Ours, in this process | Ours, server | Without analyzers: Roslyn's server | Ours, in this process | Ours, server |
|---|---|---|---|---|---|---|---|
| MediatR | 3,924 | 850 | 2,641 | **162** | 327 | 1,028 | **145** |
| Polly.Core | 7,068 | 2,222 | 7,218 | **1,424** | 1,026 | 1,686 | **171** |
| Newtonsoft.Json | 3,616 | 2,894 | 3,713 | **1,081** | 2,350 | 1,256 | **354** |
| Brighter | 5,371 | 2,172 | 4,004 | **591** | 2,266 | 2,465 | **396** |
| Npgsql | 9,806 | 2,978 | 5,934 | 3,606 | 2,463 | 3,741 | **717** |

- **Analyzers cost what they cost in Roslyn,** and they need Roslyn to bind everything as well. Humanizer's take over 30 s and 5 GB either way. Where they are most of the time, as in Npgsql, we gain nothing. Local builds can leave them to CI with `/skipanalyzers+`.
- **Severities from `.editorconfig`** and global configuration files count for our own warnings as well. **Not done:** generators of ASP.NET are always run, as nobody has looked at what wakes them. COM interop (`[GeneratedComInterface]`) needs function pointers with other calling conventions, such as `unmanaged[MemberFunction]`, which the compiler refuses.

### Compiled ahead of time

`host/aot/build.py FOLDER RSP…` compiles Roslyn, `host/` and the analyzers and generators of some command lines into one native library (NativeAOT). `csc` loads it instead of .NET, in its own process or, with `/shared`, in the server.

- **Only for exactly those files.** Beside the library is a list with the SHA-256 of Roslyn, of `csc-host.dll` and of each analyzer. `csc` compares, which takes about 3 ms for the largest, and uses a library if it has all that the command line asks for. Otherwise .NET runs all of them, as before: as soon as one needs it, there is nothing to gain from the others. `/aot-` never uses one, `/aot+` refuses to do without, `/aot:FOLDER` looks somewhere else than in `aot/` beside `csc`.
- **The same code runs.** `Session.cs` is shared; only `Loader.cs` differs. Roslyn still reads each file to see what is in it, and gets the types that were compiled in, so which analyzers there are, their order and what cannot be loaded are Roslyn's decisions in both.
- **Tried before it is kept.** The build ends with a small source for which all analyzers are switched on, once with .NET and once with the library. If messages or files differ, there is no library. This is needed: the first one loaded no analyzer at all, and still gave the right assembly for projects that need no generated code.
- **Left out** are types that cannot be loaded beside a compiler anyway, such as code fixes, which need `Microsoft.CodeAnalysis.Workspaces` (`roots.cs`).
- **One version of an assembly for each library.** Projects can share one if they agree on that. JustSaying cannot have one: two AWS packages each bring another `SharedAnalysisCode.dll`.
- **One difference is left:** the stack trace in the message about an analyzer that throws has no line numbers.

In ms, medians of 5 by turns, 31 December 2026, load 3 to 6. All analyzers and generators run; `native` starts no .NET.

| | .NET, in this process | Native, in this process | .NET, server | Native, server |
|---|---|---|---|---|
| MediatR | 1,424 | **202** | 103 | 100 |
| AutoMapper | 1,467 | **238** | 102 | 107 |
| CsvHelper | 1,883 | **560** | 444 | 453 |
| LiteDB | 1,940 | **569** | 566 | 443 |

So it is for single builds, 3 to 7 times faster, and for CI. A server that is warm is as fast with .NET.

**Checked:** MediatR, AutoMapper, CsvHelper and LiteDB with Roslyn 5.16 on .NET 10, in the process and in a server: assembly, PDB and messages of analyzers are as from Roslyn. MediatR with the Roslyn of SDK 11.0.101 on .NET 11: the same as with .NET (1,300 ms, natively 225 ms). The 36 cases of `tools/host/cases` with `/aot+`: only the two whose files cannot be in a library differ, as `/aot+` refuses those. JustSaying, FluentValidation, Newtonsoft.Json and Brighter had no library and went to .NET. With that same Roslyn of the SDK, the same 34 cases give what they give with .NET.

**What it costs:** a library has 60 to 66 MB for Roslyn and one small assembly, 118 to 131 MB with what the SDK and a few packages bring. Making it takes 1.5 to 4 minutes and up to 7 GB for those. The large sets have none yet: the compiler ran out of memory for NodaMoney (Roslynator and more, 11 GB) and for Polly (SonarAnalyzer, StyleCop and more, 13 GB, after 10 minutes), so those stay with .NET. Next would be to keep only analyzers, generators and what they call, instead of every type. An update of the SDK or of one package needs a new one; until then .NET does it. `build.py` needs an SDK of .NET 10 or later, and has only been tried on Linux x64. `accel/native.py` makes them for what was built with the stand-in, which [uses them](accel/README.md#with-our-own-compiler) for builds without a compiler server.

## Incremental builds, later

Phases have explicit inputs, so a body's IL can be cached by its tokens plus the signatures it consulted. This is worth designing for now (record what each body consults) and building only after a full compile is correct.

## What "correct" means

- **Must match Roslyn:** accepted programs, diagnostic codes and positions, metadata, and the IL bytes of every method body. Decided 28 December 2026.
- **What that costs:** lowering must reach the same result as Roslyn's rewriters (local slots, branch shapes, generated names, closure layout), though not by the same route. The single-pass idea survives only where it gives the same bytes.
- **What it buys:** every method in every real project becomes a test case, with no test to write. The end point is a byte-identical assembly under `/deterministic`.
- **Corpus:** Roslyn has about 59,000 test methods. Hook its test helpers to save each source, options, diagnostics and expected output as data.

## Risks

| Risk | Response |
|---|---|
| Missing analysis eats the speed gain | Diagnostics cost 5% to 19% on 16 threads, nullable another 6% to 17%, ref safety nothing that can be measured |
| C#'s long tail: about 20 years of rules | Recorded corpus; unsupported features fail loudly |
| Blood is pre-alpha; its checker accepts some unsafe programs | Pin the version; compare against Roslyn at every phase |
| No `dyn`, no stored capturing closures | Not needed: enums, tables and `match` throughout |
| Generators keep Roslyn in the build | Start it only if a generator would write something; a server for local builds; accept the limit for analyzers |

## Milestones

| | Build | Continue only if |
|---|---|---|
| 1 | Lexer, names, reference reader | **Done** |
| 2 | Full parser, tree shape checked against Roslyn | **Done**: 5.6x, gate was 3x |
| 3 | Phases 3 to 5, plus a binder for a small subset: locals, calls, generics, overloads | **Done**: about 16x, at least 5x like for like; gate was 3x |
| 4 | IL for everything outside milestone 5, then an assembly writer | **Done** |
| 5 | Lambdas, patterns, iterators, async, nullable attributes, expression trees; grow by corpus pass rate | **Done** for the 16 assemblies above |
| 6 | Compile Roslyn's C# project | **Done**: 0.76 s on one thread |
| 7 | Bodies on all cores | **Done**: still byte-identical at any thread count, 0.42 s; gate was 0.5 s |
| 8 | Flow analysis and diagnostics | **Partly done**: see Errors, Ref safety and Nullable analysis. Left: the long tail |
| 9 | Executables, resources, PDB, unoptimised code; run in a real `dotnet build` | **Done**, for builds without a compiler server and with Roslyn checking: see [BUILD.md](BUILD.md#our-compiler-in-real-builds) |

The refused features and the long tail of errors are what is left.
