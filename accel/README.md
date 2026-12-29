# A stand-in for `dotnet` that builds by replay

Put it before the real `dotnet` on the PATH and go on typing `dotnet build`.

The first time, the real `dotnet` does the build with a small logger in it. From what the logger
writes down comes a plan: which compilers ran with which arguments, what was copied where, and every
file, folder, environment variable and commit that the answer depended on. The next time that all of
that still holds, the stand-in compiles what is out of date, copies what has changed, prints what
`dotnet build` prints, and is done. MSBuild is not started.

`dotnet run` and `dotnet test` build in the same way. `run` then starts the program itself, and `test`
runs test programs of Microsoft.Testing.Platform itself. VSTest is handed to the real `dotnet test --no-build`.

Whenever something does not hold, or was never understood, the real `dotnet` does the build, and is
recorded again if that is worth it. All other commands go straight to the real `dotnet`, which takes
the place of the stand-in's process.

    accel/build.sh ~/some/folder            # builds `dotnet` and the logger into it
    PATH=~/some/folder:$PATH dotnet build

    BLOOD_DOTNET=explain dotnet build       # says what was decided, and why
    BLOOD_DOTNET=off dotnet build           # the real one

Plans are kept in `~/.cache/blood-dotnet`, and may be deleted at any time.

## What it takes on

`dotnet build` of a project, a solution or a folder, with `-c`, `-f`, `-r`, `-o`, `-p`, `-a`, `--os`,
`--version-suffix`, `--no-restore`, `--nologo` and `-v` `q` or `m`. Compiling is done by the SDK's own
compiler server, so the assemblies are Roslyn's.

`dotnet run` of a project, with its launch profile. The first start with a given profile is made by the
real `dotnet run --no-build`, and only if it starts exactly what we expected do we start the program
ourselves the next time. Projects that hook into `run`, such as Aspire's, are built by us and always
started by the real one. `dotnet run file.cs` is passed on.

`dotnet test` of a project or solution, with VSTest or Microsoft.Testing.Platform. An option that is
not known, coverlet.msbuild, or a VSTest build with errors goes to the real command altogether.

On 10.0.4xx and 11.0.1xx we run the programs of Microsoft.Testing.Platform ourselves. The first time, the
real `dotnet test --no-build` does it while we look on, and only if it starts what we expected do we do it
the next time. Results of several programs that version 11 would merge are left to the real command.

Both follow versions 10.0.1xx, 10.0.3xx, 10.0.4xx and 11.0.1xx of the SDK, in English only.

A build is recorded again after

- a change to a project file, or to anything it imports or reads
- a source file that was added or removed
- a change to a file that is copied as it is, such as `appsettings.json`
- another value of an environment variable that a project file mentions
- a commit or a switch of branch, where the commit is written into the assemblies
- code that makes an assembly refer to an assembly it did not refer to before, or gives it another version

A build is left to MSBuild altogether if it runs a task that is not in `tasks.blood`, another program,
or a target with inputs of its own. `explain` names the reason.

## Files

| | |
|---|---|
| `main.blood` | finds the real `dotnet`, reads the arguments, and decides |
| `recorder/` | the logger, in C# |
| `facts.blood` | reads what the logger wrote |
| `tasks.blood` | what is known about each MSBuild task |
| `scan.blood` | what project files ask about beyond what a build shows |
| `compile.blood` | reads a compiler's command line |
| `plan.blood` | makes a plan, and says whether it still holds |
| `watch.blood` | looks at files, folders and the commit |
| `replay.blood` | carries out a plan |
| `server.blood` | talks to the compiler server |
| `console.blood` | prints what `dotnet build` prints |
| `run.blood` | `dotnet run`: options, launch profiles, and starting the program |
| `test.blood` | `dotnet test`: options, and handing over |
| `platform.blood` | whether we can run the tests ourselves, and looking on the first time |
| `conduct.blood` | starts the test programs and speaks the SDK's pipe protocol with them |
| `report.blood`, `page.blood`, `bar.blood` | what is said about the tests, how it is written, and the progress lines of a terminal |
| `verify_run.py`, `verify_test.py` | compare `run` and `test` with the real ones, on small projects |
| `verify_talk.cs` | a test program that says what it is told to, for `verify_test.py` |
| `verify.py` | makes the same edits for `dotnet` and the stand-in, and compares all they leave |

## Checking it

    accel/verify.py ~/some/folder CLONE src/A/B.cs [build arguments | run ... | test ...]

makes 23 kinds of change to a clone, one after another: edits, an error and its repair, lost output,
files that come and go, settings, project files, the environment, commits and branches. After each it
builds the same tree with `dotnet` and with the stand-in, and compares every file, the text printed
and the exit code.

    accel/verify_run.py ~/some/folder [SDK version ...] [--only name] [-v]
    accel/verify_test.py ~/some/folder [SDK version ...] [--only vstest|mtp|talk|pipe|terminal] [--no-pipe] [--no-terminal] [--signals] [-v]

make small projects and do the same things to them with both: text on a pipe and on a terminal, exit
codes, and what the program or the tests see. A program that prints times differs from itself in
`verify.py`.

## Good to know

- A file that was only touched is not compiled again, so its warnings are not repeated either.
  MSBuild compiles it.
- When a project has errors, MSBuild leaves out others that name it only to be built after it. The
  stand-in still builds those.
- Two caches of MSBuild's own under `obj` are not kept up: `*.AssemblyReference.cache` and
  `*.dswa.cache.json`. They hold the times of files, and MSBuild makes them again when it next runs.
- The first recording of a build compiles everything, to see every command. So it takes about as
  long as a build after `dotnet clean`.
- A few tools look for the SDK in the folder of the first `dotnet` on the PATH. They need `DOTNET_ROOT`
  to be set.
- `dotnet test` prints nothing until the build has ended. The first time, that takes as long as a
  recording does. All projects are built before the first is tested, so VSTest's lines come in another order.
- After SIGTERM to the whole process group, `dotnet run` of version 11 usually returns 0. The stand-in
  returns the program's own code, as version 10 does.
- Where the SDK breaks down over what a test program says, the stand-in prints the error without the stack
  trace of .NET. Ctrl-C twice on version 11 always returns 3; the real one returns 3 or 137.
- Linux only so far.
