# A stand-in for `dotnet` that builds by replay

Put it before the real `dotnet` on the PATH and go on typing `dotnet build`.

The first time, the real `dotnet` does the build with a small logger in it. From what the logger
writes down comes a plan: which compilers ran with which arguments, what was copied where, and every
file, folder, environment variable and commit that the answer depended on. The next time that all of
that still holds, the stand-in compiles what is out of date, copies what has changed, prints what
`dotnet build` prints, and is done. MSBuild is not started.

`dotnet run` and `dotnet test` build in the same way. `run` then starts the program itself, and `test`
runs test programs of Microsoft.Testing.Platform itself, also with `--no-build`. VSTest is handed to the real `dotnet test --no-build`.

Whenever something does not hold, or was never understood, the real `dotnet` does the build, and is
recorded again if that is worth it. All other commands go straight to the real `dotnet`, which takes
the place of the stand-in's process.

    accel/build.sh ~/some/folder            # builds `dotnet` and the logger into it
    PATH=~/some/folder:$PATH dotnet build

    BLOOD_DOTNET=explain dotnet build       # says what was decided, and why
    BLOOD_DOTNET=off dotnet build           # the real one

Plans are kept in `~/.cache/blood-dotnet`, and may be deleted at any time.

## Using it every day

    accel/install.sh [--check N] [--csc N] REPOSITORY ...   # builds it, and puts it on the PATH of new shells
    accel/install.sh                                        # a newer version, with the settings that there are
    accel/install.sh --remove                               # takes it off the PATH

It goes into `~/.local/share/blood-dotnet`. `~/.config/blood-dotnet` has the settings, one on each line:

| | |
|---|---|
| `in FOLDER` | it only does something in that folder, and in every worktree of the repository it is in. Without one, everywhere |
| `check N` | the real `dotnet` does one in N of our builds again and compares, see [below](#checked-by-the-real-one) |
| `csc N` | our own compiler is used where it can be, and one in N of its compilations is checked, see [below](#with-our-own-compiler) |

With `BLOOD_DOTNET` set to anything, such as `explain`, the settings do not count.

    accel/used.py [DAYS] [FOLDER]           # what became of each command so far, and why

It reads `~/.cache/blood-dotnet/log`, where every `build`, `run` and `test` leaves a line: replayed, taken over, recorded,
or left to the real `dotnet`, how long that took, and the reason. The log stays on this machine, and is put aside at 4 MB.

### Checked by the real one

With `check N`, or `BLOOD_DOTNET=check` for one command, the real `dotnet` builds again from the start after we have, in the same
folder. Then every file the projects made, and the exit code, are compared. The command takes that much longer. If anything is different it says so,
what we had made is kept in `~/.cache/blood-dotnet/wrong`, what `dotnet` made stays in place, and the plan is forgotten. If something was edited
in the meantime, the check says nothing either way. A build that was recorded is not checked, as it was the real one's.

Some generators never write the same twice, such as PolySharp's, which goes by the order of a hash. So if files differ, `dotnet` builds once
more, with a process for every compilation, and what comes out different by itself does not count. Of such a file the check can say nothing.

### With our own compiler

`csc N` is for builds that are to start no compiler server (`UseSharedCompilation=false`, as coding agents like to have it). There Roslyn
starts anew for every project, and [our compiler](../README.md) is 3 to 5 times as fast. It is used if

- `install.sh` put it beside the stand-in, and `accel/native.py` has made a library of exactly the analyzers and generators of the
  project (see [DESIGN.md](../DESIGN.md#compiled-ahead-of-time)). After an update of the SDK or of such a package there is none until
  `native.py` has run again
- it takes the project on. If it says that there is an error, or something that it does not know, or needs more than two minutes, Roslyn
  compiles the project instead, and its messages are the ones that are shown.

Of one in N compilations a note is kept, and a process of its own compiles them with Roslyn after the build, slowly and one by one. It compares
the assembly, the PDB, the reference assembly, the documentation and the messages. If a single byte is different, our compiler is turned
off from then on (`~/.cache/blood-dotnet/csc-off` says why, and deleting it turns it on again), both results are kept in
`~/.cache/blood-dotnet/wrong`, the wrong assembly is removed so that the next build makes it again, and the next command says so.

## What it takes on

`dotnet build` of a project, a solution or a folder, with `-c`, `-f`, `-r`, `-o`, `-p`, `-a`, `--os`,
`--version-suffix`, `--no-restore`, `--nologo` and `-v` `q` or `m`. Compiling is done by the SDK's own
compiler server, so the assemblies are Roslyn's. Where the build asks for no server, `csc` is started as it would be, or [our own](#with-our-own-compiler).

`-m`, `-nodeReuse`, `-tl:off` and `-clp` with `ErrorsOnly`, `Summary` or `NoSummary` are taken on as well. They say how to build, or what to print, so
they do not make it another build: `dotnet build -m:2 -v q` goes on from what `dotnet build` left. On a terminal, the last two are left to the real one.

`TMPDIR` only counts if a project asks for the folder for temporary files, or if the build uses a file there. Otherwise every
session with a folder of its own would record again.

F# projects are compiled by the SDK's own `fsc`, with the arguments that MSBuild gives it. There is no server for it, so
each compilation starts a process, beside those of C#.

With gRPC, what `protoc` made stays as it is while the `.proto` files, and all that they import, do. A change to one of
them is recorded, and `protoc` runs in that build. It has to be the one from the package, without options of its own.

NuGet packages that are [made with every build](#packages-made-with-every-build), with `GeneratePackageOnBuild`.

`dotnet run` of a project, with its launch profile. The first start with a given profile is made by the
real `dotnet run --no-build`, and only if it starts exactly what we expected do we start the program
ourselves the next time. Projects that hook into `run`, such as Aspire's, are built by us and always
started by the real one. `dotnet run file.cs` is passed on.

`dotnet test` of a project or solution, with VSTest or Microsoft.Testing.Platform. An option that is
not known, coverlet.msbuild, or a VSTest build with errors goes to the real command altogether.

On 10.0.4xx and 11.0.1xx we run the programs of Microsoft.Testing.Platform ourselves. The first time, the
real `dotnet test --no-build` does it while we look on, and only if it starts what we expected do we do it
the next time. Results of several programs that version 11 would merge are left to the real command.

With `--no-build` they are started at once, if a build of ours with the same options still holds but for the sources. With VSTest the real command does it all.

How a program or its tests are started depends on nothing but what makes MSBuild do the build again. So it is
kept for every worktree that takes over the build, and holds after a commit and with a new source too. After a commit
that changes a version made from git tags, the real one does it once more.

The package MarkdownSnippets puts pieces of code into the documents of a repository with every build. While no document, and nothing that one
can quote, has changed, it would write nothing, and the build is replayed. Otherwise it is recorded.

The three commands can take turns in one checkout. What one of them compiled, the others leave as it is.

`run` and `test` follow versions 10.0.1xx, 10.0.3xx, 10.0.4xx and 11.0.1xx of the SDK, in English only.

A build is recorded again after

- a change to a project file, or to anything it imports or reads
- a source file that was added or removed, if it is not certain [what MSBuild would do with it](#new-and-removed-sources)
- a change to a file that is copied as it is, such as `appsettings.json`
- a static file of a web project that was written again, even with the same in it, as its time is in the SDK's lists
- a change to a `.proto` file, or to one that it imports
- another value of an environment variable that a project file mentions
- a commit or a switch of branch that comes with any of these. Otherwise a saved build is
  [put in place](#after-a-commit) of the old one
- code that makes an assembly refer to an assembly it did not refer to before, or gives it another version

A build is left to MSBuild altogether if it runs a task that is not in `tasks.blood`, another program, or a
target with inputs of its own, or if it copies by symbolic links. `explain` names the reason. One such project is
enough for a whole solution, and that is common: translated resources do it. Targets that are never started, such as those for
publishing, do not count.

### Hard links

Where MSBuild makes hard links instead of copies (`CreateHardLinksForCopyFilesToOutputDirectoryIfPossible` and the like), so
do we, and we copy where the file system cannot. An assembly in `bin` is then the one in `obj` under another name, and the
compiler changes both at once. `Copy` does not say what a file is that was there already, so the recorder notes which tasks
are to make links. Once that is turned off, a link from before stays until its source is another file, as it does with MSBuild.

A new link changes a time of the file it is made of, although nobody has edited that. If a file is in a package, we
compare that time with the marker that NuGet leaves when it unpacks one. An edit there that keeps both the size and the time
of the file is only seen in `.props` and `.targets`, of which we compare the contents.

### Packages made with every build

NuGet makes a package of what a project built, of other files that it names, and of a few texts of its own. When one
of those files has changed, we make the package ourselves, with .NET's own compressor. The texts stay as NuGet wrote
them, except for the branch and, in a build that is taken over, the commit. The result is what NuGet would have written at
that moment, byte for byte. When a build is recorded each package is first made again from its parts, and if a single
byte is different, the build is left to MSBuild.

- Like MSBuild, we do not pack again just because of a switch of branch. The next package names the new one.
- A project file, a readme or another file that is listed in the project means a recording, as it does without packages.
- With `EnablePackageValidation` the SDK compares what the assemblies in the package offer. If there is more than one of them,
  or an earlier package to compare with, a change to what they offer is recorded. For frameworks without reference
  assemblies, such as `netstandard2.0`, that is every edit.
- What a build with packages prints comes all at once at the end, as it can only then be certain that MSBuild is not needed.
- Left to MSBuild: a `.nuspec` of your own, packages with sources, tools, `Deterministic=false`, empty files and names
  beyond ASCII in a package, and packages that name the commit when the assemblies do not.
- If nothing was checked out but a commit when the build was recorded, it is recorded again on a branch.

### Versions from Nerdbank.GitVersioning

The version depends on the commit, those before it, the branch and `version.json`, so we watch those. At another commit or
on another branch `Versions.dll`, a small program next to the stand-in, asks the package itself what the versions are now. That
takes 0.2 to 0.4 seconds. The rest is as [after any commit](#after-a-commit).

Left to MSBuild:

- a build on a build server, as the version may come from there
- `gitCommitIdShortAutoMinimum` in `version.json`, a project that says where the package is to look, other than in its own
  folder, and a project in a checkout inside this one
- versions of the package before 3

## Taking over the build of another checkout

After a build has been recorded, what it made goes on a shelf in the cache, in one file. When the same `dotnet build`,
`test` or `run` is asked for in a checkout of the repository where it was never done, such as a new `git worktree`, the
stand-in takes the newest build that fits from the shelf, writes MSBuild's own files as they would be there,
copies, and moves the assemblies to the new path, byte for byte as Roslyn would have written them. What cannot
be moved is compiled. The other checkout is not needed any more by then: it can have been changed or deleted.

A process of its own puts the build on the shelf, after `dotnet build` has returned, or beside the tests or the program.
That takes up to a second or two. If anything was edited or built in the meantime, or if it is killed, nothing goes on the shelf. With `explain`
the build waits for it, and says how it went. Up to 16 builds of a kind stay on the shelf, or 1 GiB of them, and
always the last 4. One that was damaged is noticed and removed.

Another command may have built here already, such as `dotnet build` before the first `dotnet test`. What it compiled
stays then, if this command would have compiled the same, and everything else that is there has to be what this command
would have written. A list of sources that has changed since is no obstacle: what it is about is compiled.

It has to be the same `dotnet`, command, arguments, environment and build files. Sources can be different, and so can
the commit; what depends on them is compiled.

### New and removed sources

A `.cs` file that is new, renamed or gone does not need a recording if the SDK's own pattern finds it, and if nothing
else can be about it. Then we change the list of sources, its hash and what is watched. The build is recorded if

- a project file, a package or an option names sources, or takes them out, in a way that can match the file. A property
  that we cannot read can be anything
- the file is in a folder for output, in `wwwroot`, `publish` or `packages`, or in one that begins with a dot
- a `.resx` of the same name is beside it, or an `.editorconfig` comes into use or goes out of use with it
- git ignores it, or its name has letters in it that MSBuild could read in another way
- all sources are named one by one, or MSBuild's list of them is not one that we could have made

`explain` says which it was.

### After a commit

Where the commit is written into the assemblies, every commit is a new build. If nothing but sources changed
with it, a build from the shelf replaces the old one in place. That is mostly the one that was recorded here
before. The commit and the version are swapped where they stand, and only projects with other sources are
compiled. The same is done after a switch of branch. If files are left that the new build would not have, or if
a project has to be restored again, the build is recorded.

A generator that is not trusted yet, see below, is tried at the first commit: its projects are compiled then, and
compared. Seen at two commits in one place, it is trusted for commits only.

**Versions from git tags:** at another commit MinVer is asked again, with the command that was recorded. If only
the part after the hyphen is different, it is replaced wherever it stands. If it is longer or shorter than before, as
from `alpha.0.9` to `alpha.0.10`, the assemblies that hold it are compiled.

**Versions from Nerdbank.GitVersioning:** the versions, the commit and its two dates are swapped in the source that the package
writes, in the assemblies and in what Windows shows of them. If a commit makes the version public, or not public any more, everything
is compiled, and so are assemblies in which the commit had one date twice and now has two.

**Nothing goes on the shelf that we could not make ourselves.** Each file is made again from what we think it
is made of, moved to a place that does not exist and back, and has to be the same. If one of MSBuild's files
is not, or is of a kind we do not know, the build stays off the shelf. If an assembly is not, it is compiled in
the other checkout. `explain` gives the reasons.

**Generators have to be seen first.** A source generator can use the path in ways that do not show. The first
time that a build is taken over, projects with an unknown generator are compiled, and the result is compared
with what moving would have given. If it is the same, that generator is trusted for that project until either
the generator or the compiler changes.

**Web projects:** the SDK keeps lists of their static files with the path, hash, length and time of each, and with the addresses they are
served at. They are worked out again from the files in the new checkout. SDK 11 also makes a key for each web project in
each checkout, for Hot Reload, and its public half is in a script that the project serves. A new checkout gets a new key, by .NET's
own library. So that script, its compressed copy, their names and the lists are different there, as they would be after a real build. The private half is never
put on the shelf. A key that is there already is kept, as the SDK does it.

Not taken over:

- a build of another commit, if a short form of the commit is written somewhere
- a build of another commit with versions from git tags, if there are other tags, if the first three numbers of the
  version change, if either commit is a release, or if a project file takes the version apart
- a build of another commit with versions from Nerdbank.GitVersioning, if the version of the assemblies changes, if a package is named after
  the version, or if a project file makes something else of it
- a build that writes outside its checkout, or reads files next to it
- a build in which Myriad writes sources, as it goes by the times of files
- a web project whose static files are of a kind, or in an order, that we cannot make again, such as a Blazor WebAssembly program, or
  where the key of SDK 11 (see below) is damaged or only half there
- a build in which the private half of such a key got into something else, such as an assembly, or two web projects have the same key
- with version 1.0.0 of the SourceLink packages, the build of a clone in a `git worktree` or the other way round, as that
  version takes the root of a worktree for another folder
- a checkout with unusual letters in its path, or where a project file looks for something in paths that is
  only in one of the two
- a checkout where `bin` or `obj` hold what the stand-in did not make, unless it is only what `dotnet restore` leaves

Assemblies that are always compiled: those of F#, those with `<Deterministic>false`, those with a source that names the
checkout, and, rarely, those where the name of a folder above the checkout is also something else in the debug
information. That happened with folders of one letter.

A worktree that takes over a build does not repeat what `protoc` warned of in it.

## Files

| | |
|---|---|
| `main.blood` | finds the real `dotnet`, reads the arguments, and decides |
| `recorder/` | the logger, in C# |
| `facts.blood` | reads what the logger wrote |
| `tasks.blood` | what is known about each MSBuild task |
| `scan.blood` | what project files ask about beyond what a build shows |
| `compile.blood` | reads a compiler's command line, `csc`'s or `fsc`'s |
| `protos.blood` | what `protoc` read and made |
| `parcels.blood` | what is in a NuGet package, and making one |
| `versions.blood`, `versions/` | versions from Nerdbank.GitVersioning, and the program in C# that asks for them |
| `plan.blood` | makes a plan, and says whether it still holds |
| `watch.blood` | looks at files, folders and the commit |
| `replay.blood` | carries out a plan |
| `server.blood` | talks to the compiler server |
| `console.blood` | prints what `dotnet build` prints |
| `sources.blood` | takes in sources that came or went |
| `ledger.blood`, `used.py` | the log of what became of each command, and a summary of it |
| `run.blood` | `dotnet run`: options, launch profiles, and starting the program |
| `test.blood` | `dotnet test`: options, and handing over |
| `platform.blood` | whether we can run the tests ourselves, and looking on the first time |
| `conduct.blood` | starts the test programs and speaks the SDK's pipe protocol with them |
| `report.blood`, `page.blood`, `bar.blood` | what is said about the tests, how it is written, and the progress lines of a terminal |
| `check.blood` | the settings, and comparing a build of ours with one of the real `dotnet` |
| `own.blood` | our own compiler: when it is used, and Roslyn checking it behind the build |
| `quotes.blood` | what MarkdownSnippets goes by |
| `install.sh`, `native.py` | put it on the PATH, and make libraries of the analyzers of what was built |
| `verify_run.py`, `verify_test.py` | compare `run` and `test` with the real ones, on small projects |
| `verify_talk.cs` | a test program that says what it is told to, for `verify_test.py` |
| `adopt.blood` | the shelf, and taking over a build from it |
| `caches.blood` | MSBuild's and NuGet's files under `obj`, in another place |
| `relocate.blood` | moves an assembly and its debug file |
| `heaps.blood` | the texts inside an assembly that knows its path |
| `points.blood` | columns of statements that come after a path |
| `assets.blood` | the SDK's lists of static web assets, made again |
| `keys.blood`, `key.c` | a key for each web project, made by .NET's own library |
| `compress.blood`, `deflate.c` | .NET's own compressor |
| `sign.blood` | strong names |
| `movecheck.blood`, `movecheck.sh` | moves every assembly of one real build, and compares with another |
| `verify_adopt.py` | takes over a build, and compares all that is there with a real one |
| `verify_shelf.py` | takes over a build in worktrees that differ in 47 ways, commits in them, and damages, kills and races it |
| `verify_mixed.py` | lets `build`, `test` and `run` take turns, with edits, commits and errors between them |
| `verify_sources.py` | adds, renames and removes sources where that means more than one more file to compile |
| `verify_copies.sh` | edits a file that is copied only if newer, and loses its copy, after builds in which it was not copied; edits each of two files that are copied to one place |
| `verify_fsharp.py`, `verify_protos.py` | run `verify.py` and `verify_adopt.py` on a small repository with F#, and on one with gRPC |
| `verify_packages.py`, `verify_versions.py`, `verify_links.py` | the same with packages made with every build, with versions from Nerdbank.GitVersioning, and with hard links |
| `verify_web.py` | the same with web projects that have static files, and a library of components |
| `verify_quotes.py` | the same with documents that MarkdownSnippets keeps up |
| `verify_check.py` | builds that are checked by the real `dotnet`, right and wrong ones |
| `verify_csc.py` | our own compiler in builds: used, refused, wrong, and right again |
| `verify_made.py` | what those with a small repository of their own share |
| `verify_zip.py` | what is in a package but for the times, for the others to compare |
| `verify.py` | makes the same edits for `dotnet` and the stand-in, and compares all they leave |

## Checking it

    accel/verify.py ~/some/folder CLONE src/A/B.cs|B.fs|B.proto|B.css|B.md [build arguments | run ... | test ...]

makes 26 kinds of change to a clone, one after another: edits, an error and its repair, lost output,
files that come and go, settings, project files, the environment, commits and branches. After each it
builds the same tree with `dotnet` and with the stand-in, and compares every file, the text printed
and the exit code.

    accel/verify_run.py ~/some/folder [SDK version ...] [--only name] [-v]
    accel/verify_test.py ~/some/folder [SDK version ...] [--only vstest|mtp|talk|pipe|terminal] [--no-pipe] [--no-terminal] [--signals] [-v]

make small projects and do the same things to them with both: text on a pipe and on a terminal, exit
codes, and what the program or the tests see. A program that prints times differs from itself in
`verify.py`.

    accel/verify_adopt.py ~/some/folder CLONE WORK [build arguments | test ... | run ...]

builds a worktree with the stand-in, has another one take that over, after which `dotnet build` has to find nothing
to compile. Then it compares every file, its permissions, the text and the exit code with a real build in the same place. That one is given
the keys that we made for web projects, and the times of files in the SDK's lists are not compared. `EDIT=file` puts the second worktree one commit further.

    accel/verify_shelf.py ~/some/folder CLONE WORK [build arguments | test ... | run ...]

changes worktrees in 47 ways before or after they take over a build, commits among them, and compares each with
a real build at the same path, after which `dotnet build` has to find nothing to do. Then it damages what is on
the shelf, kills take-overs, and has several made at once. `ONLY=name,name` limits it. Each build leaves
processes behind; `MSBUILDDISABLENODEREUSE=1` keeps the memory down.

    accel/verify_mixed.py ~/some/folder WORK [mtp|vstest] [NAME ...]

goes through 43 sequences of `build`, `test` and `run`, with changes between them, in worktrees of a small repository.
After every command the files, the text and the exit code have to be those of the real one, and the build has to be taken
over, replayed or recorded as the sequence says. At the end `dotnet` must not make anything else of it.

    accel/verify_sources.py ~/some/folder WORK [NAME ...]

makes a small repository for each of 74 cases, and builds it before and after each change with `dotnet` and with the
stand-in. It also has to be replayed or recorded as the case says. With `TAKEN=1` a worktree with the change takes over
the build. `SDK` and `TFM` choose another SDK.

    accel/verify_fsharp.py ~/some/folder WORK
    accel/verify_protos.py ~/some/folder WORK
    accel/verify_packages.py ~/some/folder WORK

make a small repository, with F# and C# that refer to each other, with gRPC or with packages, and run `verify.py` and `verify_adopt.py`
on clones of it, several at the same time. Each takes less than a minute. `SDK` chooses another SDK.

## Good to know

- A file that was only touched is not compiled again, so its warnings are not repeated either.
  MSBuild compiles it.
- When a project has errors, MSBuild leaves out others that name it only to be built after it. The
  stand-in still builds those.
- A few caches of MSBuild's own under `obj` are not kept up, and not taken over: `*.AssemblyReference.cache`,
  `*.dswa.cache.json` and `*.GenerateResource.cache`. They hold the times of files, and MSBuild makes them again when it next runs.
- The first recording of a build compiles everything, to see every command. So it takes about as
  long as a build after `dotnet clean`.
- A few tools look for the SDK in the folder of the first `dotnet` on the PATH. They need `DOTNET_ROOT`
  to be set.
- `dotnet test` prints nothing until the build has ended. The first time, that takes as long as a
  recording does. All projects are built before the first is tested, so VSTest's lines come in another order.
- With VSTest the real command does it again when there are errors, as it tests the other projects all the same. In
  a new checkout it then says that all projects are up to date for restore, instead of naming those it restored.
- After SIGTERM to the whole process group, `dotnet run` of version 11 usually returns 0. The stand-in
  returns the program's own code, as version 10 does.
- Where the SDK breaks down over what a test program says, the stand-in prints the error without the stack
  trace of .NET. Ctrl-C twice on version 11 always returns 3; the real one returns 3 or 137.
- Linux only so far.
