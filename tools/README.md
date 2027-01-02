# Checking against Roslyn

Working copies, oracles and the Roslyn checkout are in `~/.cache/blood-csc`.

**Run `regress.sh` after every change.** It builds and checks that all 16 assemblies and every file in `try/`
are still byte-identical. `crash` and `crash2` always differ: Roslyn itself crashes on them. `ci`, `cl` and `co`
differ too, and are not fixed yet. It runs the copies in `~/.cache/blood-csc/try`, so **copy a new file from `tools/try` there**.

The reference compiler is `microsoft.net.compilers.toolset/5.16.0-1.26618.5` from the NuGet cache, run with
`DOTNET_ROLL_FORWARD=LatestMajor`. Decimal constants depend on the .NET version it runs on.

- `fast.sh`: check and build. `pe.sh [TABLE [N]]`: compile Roslyn's C# project and compare the files table by
  table; `X=name` compiles `try/name.cs` instead, `NOBUILD=1` skips the build. `corpus.sh DIR DLL`: the same for another response file.
- `whole.sh [names]`: every try file, whole assemblies.
- `pe.py OURS THEIRS [TABLE [N]]`, `rows.py FILE TABLE_HEX`, `ca.py DLL`, `cadiff.sh`: look into a difference.
- `pdb/all.sh`: the same check with and without `/debug:portable`, then `#line`, line ends and the forms of the options
  (`pdb/options.sh`: 26 of them, with `/embed`, `/sourcelink`, `/refout`, `/doc`, resources, signing, manifests and rule sets). Run it
  after every change to what debuggers are told or to what else is written. Its files are in `~/.cache/blood-csc-pdb`. Besides `crash` and `crash2`, it reports
  `ci` and `cl`, whose assemblies differ without a PDB too, and `co`, which is refused.
- `pdb/d.sh try|real NAME [N]`: the methods whose debug points, scopes or names differ, with the source of each point.
  `pdb.py FILE.pdb`: all that is in a PDB. `pdb.py OURS THEIRS [N]`: where two differ.
- `debug/all.sh [debug|plus]`: the same check for what `dotnet build` passes in Debug (`debug`), and for `/debug+ /optimize+` (`plus`). Run it after every
  change to the lowering or the emitter. Its files are in `~/.cache/blood-csc-debug`. `ci` and `cl` differ and `co` is refused, as in Release; `crash` and `crash2` have no reference.
  `debug/one.sh debug|plus KIND NAME`: one of them. `debug/d.sh debug|plus KIND NAME`: the bodies and the methods of its PDB that differ.
- `exe/all.sh`: the same check for programs, with the forms of `Main` and top-level statements. `exe/intercept.sh`: calls that
  `[InterceptsLocation]` takes over.
- `ca_diff.py OURS THEIRS`: the custom attributes that only one of two assemblies has, with what they are on.
- `debug/snip.py [COUNT] [SEED]`: random snippets of Roslyn's tests through both compilers, whole files. It finds what no try file has: with a new
  SEED, expect differences. `MODE=release` for Release.
- `probe/mk.sh NAME REPO PROJECT [TFM]`: get a real project and its response file. `probe/wave.sh NAMES`: one line
  for each. `probe/cmp.sh`, `il.sh`, `ca.sh`: its file, its bodies, its attributes.

- `gen_kinds.py ROSLYN syntax`: writes `kinds.blood` (tokens, operator tables, token sets) and
  `nodes.blood` (node kinds) from Roslyn's own sources.
- `compare_tokens.py ORACLE MINE`: compares `csc dump` with Roslyn's tokens, file by file.
- `compare_trees.py ORACLE MINE ERRORS NODES_BLOOD [SHOW]`: compares `csc trees` with Roslyn's trees.
- `compare_snippets.py ORACLE_DIR MINE NODES_BLOOD [SHOW] [-a]`: compares `csc snippets` with Roslyn on
  the C# found in the strings of Roslyn's own tests, valid and invalid. `-a` lists invalid code that
  was accepted, by error id.
- `gen_opcodes.py > emit/opcodes.blood`: writes the opcodes.
- `compare_symbols.py`: compares what `csc` reads from references with Roslyn's symbols.
- `compare_source.py MINE GOLD [SHOW] [NAME]`: compares `csc declare` with the built assembly.
- `compare_il.py MINE GOLD [--groups N --show N --only TEXT]`: compares `csc bodies` with `csc il`
  of an assembly that Roslyn built. `run.sh` and `cmp.sh` do this for Roslyn's own C# project;
  `try.sh FILE.cs` does it for one small file, such as those in `try/`.
- `gate.sh` and `oracle/Gate`: the speed comparison. Bodies we give up on are first replaced by
  `throw null`, so both sides compile the same source.
- `render_design.py`: turns `DESIGN.md` into one self-contained HTML page.
- `oracle/*.cs.txt`: the C# programs that write the oracles. `Tokens` also times each Roslyn phase.

## The compilations of real builds

- `real/record.sh NAME CLONE [what to build]`: builds a copy of a repository with the real `dotnet`, and keeps each command line that it gives
  to `csc`. Needs the stand-in in `~/.cache/blood-csc-real/bin`, for its recorder.
- `real/all.py ours sdk [NAME...]`: does all of those with our compiler and with the SDK's own Roslyn, at the same path, and compares the
  assembly, PDB, reference assembly and documentation. `random` is one that Roslyn does not write the same twice itself, because of a generator. `says`: the files are the same, but not the messages. **Run it after every change
  that can change the output:** it is what the stand-in gives `csc`. With a version such as `5.16.0-1.26618.5` in place of `sdk`, that one.

**Which Roslyn:** a real build has that of its SDK, which is older than the one we copy, and differs in places. `/roslyn:FOLDER` says which it
is, and the code asks `d.roslyn` (`code.V5_12`, `V5_14`, `V5_16`) where it matters. So it does with `d.language`, for `/langversion` from 12.
When you find such a place, `git log -S` in Roslyn says in which version it came.

## Analyzers and generators

`FOLDER` is what `host/build.sh FOLDER` made. Results are kept in it, Roslyn's too, so that they are only made once.

- `host/cases/run.sh FOLDER [CASE…]`: 36 small sources with awkward analyzers and generators: that throw, suppress, report errors, read
  other files, are not there. Exit code, messages, assembly and PDB have to be Roslyn's, in this process and through the server. **Run it
  after every change in `host/` or to how messages are printed.** `ROSLYN=folder` for another Roslyn. A server
  that has had a few hundred of them differs in `throws`: it has inlined a method that Roslyn's stack trace has.
- `host/all.sh FOLDER [OPTION…]`: the 14 real projects with their own analyzers and generators. `OURS=/shared` for the server. Run it with
  `job run NAME --mem 10G`, as Humanizer's analyzers take 5 GB. `host/one.sh NAME FOLDER`: one of them.
- **With a library made ahead of time:** `OURS=/aot+` for any of these, or `OURS="/aot+ /shared"`. `/aot+` refuses to run anything
  without one, so that nothing is checked by mistake that .NET did. For the cases, `host/cases/run.sh` once, then
  `../host/aot/build.py FOLDER FOLDER/cases/aot.rsp`; the two without an analyzer in them (`not-an-assembly`, `no-analyzers-in`) are then refused, so 2 differ.
- `host/times.py FOLDER ROUNDS NAME…`: what .NET, a library and a server of either take for these projects, by turns.
- **Serilog, Brighter and Humanizer always differ**: their generators write something else in each run, with Roslyn too. For
  those, Roslyn compiles the files that ours generated, and `host/alike.py` compares all but the ids.

## Errors and warnings

- `said.sh`: after `regress.sh`, our messages for the 14 projects against Roslyn's. `missed {'': 1}` is CS2023 and expected.
- `score.sh [-n COUNT] [-s STAGES] [-v KIND] [-k N] [-w CODE]`: messages for the snippets of Roslyn's tests. Stages, by
  where Roslyn stopped: `P` syntax errors, `D` errors in declarations, `B` bodies were compiled, correct or not. Kinds: `crash false missed moved text accepted refused`. All of `B` is
  `-n 34781`, about 30 s. A crash without a trap is a timeout: look for something slow.
- `show.py CODE [N]`: snippets where Roslyn says CODE and we do not. `show2.py CODE [N]`: the other way round. `falses.py [N]`: what
  we say about correct code, by frequency. `snip.py ID` (`LEN=99999` for all of it): one snippet.
- `every/one.sh FILE` (absolute path): messages for one file, `<` Roslyn's, `>` ours. `every/*.cs` are files of everyday mistakes.
  `refs.cs`, `scopes.cs` and `targets.cs` are for ref safety, and every message in them is the same; `try/refs*.cs` is what is allowed.
- `syntax_score.py`: the same for syntax errors. `gen_errors.py ROSLYN > report/errors.blood`: writes the
  codes and texts from Roslyn's sources.
- `one.sh KIND NAME`: one project or file of `regress.sh`.

## Nullable warnings

- `nullreal.sh`: Roslyn's own two projects. Both compilers must say nothing.
- `mutate.py '!'|'?' [NAME…]`: both compilers on real projects without any `!`, or without the `?` of reference types. NAME is `core`, `gold`
  (both if left out) or a project in `probe/`. Differences go to `every/mutate-*.txt`; `KEEP=1` leaves the changed source in `/dev/shm/mutate`.
  **The best test there is for this**: when a difference shows up, make it small in a new `every/tN.cs`.
- `null.py run`: the snippets of Roslyn's tests with `/nullable`. `null.py CODE[,CODE] missed|false|text [K] [SKIP] [LEN]`: examples. `gold.py ID…`: all
  messages for a snippet, `=` both, `R` Roslyn's, `o` ours.
- `every/t*.cs`: small files for one thing each. Those from `t24.cs` to `t33.cs` are the same but for one line of `t32.cs` (a `null` arm for a struct).

## Time

- `times.py [RUNS]`: `bin/csc-before` (or `bin/$BASE`) against `bin/csc` in turns, so that both see the same load. `/times` prints the phases.
- `profile/sample.c`, `profile/read.py`: a sampling profiler for where `perf` is not allowed. Build with `gcc -O1 -shared -fPIC`, run
  with `LD_PRELOAD` and `PROF_OUT`, then `read.py EXE OUT [FUNCTION]`; with a function, who calls it.
