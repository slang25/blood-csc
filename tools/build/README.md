# Experiments for a fast `dotnet build`

Throwaway code behind the first numbers in [BUILD.md](../../BUILD.md). It checks far less than a real tool must;
[accel](../../accel/README.md) is that tool.

- `Plan.cs.txt`: binary log to `plan.json` (compiles, copies, imports, environment variables, tasks). Needs the
  package `MSBuild.StructuredLogger`. Record with `dotnet build -t:Rebuild -bl:x.binlog`.
- `replay.py PLAN STATE [--record]`: does what the recorded build would do, through Roslyn's compiler server.
  `--record` takes the present files as built. It starts its own servers, which stop after ten idle minutes.
- `parity.py DIR PLAN FILE [MSBUILD ARGS]`: the same edit by MSBuild and by replay, then compares every output.
  `EDITS=1` leaves out the public edit. It edits `FILE` and puts it back, unless it is killed.
- `timing.py SCRATCH`: the timings. The three projects and their paths are written into it.
- `gens.py SCRATCH`: which compiles have a generator that writes something, and which options they use.
- `Evaluations.cs.txt`: binary log to every evaluation's imports, properties and items.
- `evaluate.py FILE [-i] [-v N]`: a small MSBuild evaluator, scored against that. `-v` shows N differences.
- `survey.py`: which MSBuild features the projects in `~/repos` use.
- `uptodate.blood.txt`: the native up-to-date check.
- `adopt.sh WORK REPO SOLUTION`: builds two worktrees, gives one the output of the other with `adopt.py`, and compares.
- `adopt.py DONOR TARGET`: the above without the builds. Both must be at the same commit, on a file system with reflinks.
- `reloc.py`: rewrites a compiled assembly and its PDB for another folder, byte for byte as Roslyn would have, or says why not.
- `deflate.py`: compresses as .NET does, with the runtime's own library.
- `scenarios.py REPO FILE SOLUTION`: times the everyday changes, by `dotnet` and by the stand-in.
- `compare.py A B`: which files differ between two trees, by kind.
