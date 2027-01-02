#!/usr/bin/env python3
"""What the stand-in for `dotnet` did with the commands it was given, and why, from the log that it keeps.

    accel/used.py [DAYS] [FOLDER]

DAYS: how far to look back (30). FOLDER: only commands started in or below it. The log is in ~/.cache/blood-dotnet and
stays on this machine.

replayed    without MSBuild                      recorded   by the real `dotnet`, with our logger in it
took over   another checkout's build, or commit  left       to the real `dotnet`; how long that took is not known

Our own C# compiler does builds without a compiler server (`csc N` there); Roslyn checks some of them behind the build.
A build of ours that the real `dotnet` did again (`check N` in ~/.config/blood-dotnet, or BLOOD_DOTNET=check) was right or wrong.
"""
import collections, os, re, statistics, sys, time

days = float(sys.argv[1]) if len(sys.argv) > 1 else 30
below = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else ""
log = os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")) + "/blood-dotnet/log"
WAYS = ("replayed", "took over", "recorded", "left")

commands, refused, unshelved, checks, own, wrong = {}, {}, collections.Counter(), collections.Counter(), collections.Counter(), []
for f in (log + ".old", log):
    if not os.path.exists(f): continue
    for l in open(f, encoding="utf-8", errors="replace"):
        x = l.rstrip("\n").split("\t")
        if len(x) != 7: continue
        at, t0, command, what, ms, folder, why = x
        if int(at) < time.time() - days * 86400 or below and folder != below and not folder.startswith(below + "/"): continue
        if what == "not shelved": unshelved[why] += 1
        elif what == "refused": refused[t0, folder] = why
        elif what == "csc": done, of = (int(x) for x in re.findall(r"\d+", why)[:2]); own["done"] += done; own["of"] += of
        elif what.startswith("csc "):
            own[what] += 1
            if what == "csc wrong": wrong.append((time.strftime("%d %b %H:%M", time.localtime(int(at))), folder, "our C# compiler: " + why))
        elif what in ("checked", "not checked", "wrong"):
            checks[what] += 1
            if what == "wrong": wrong.append((time.strftime("%d %b %H:%M", time.localtime(int(at))), folder, why))
        # the last word counts: a test can be recorded and then left to the real one after all
        else: commands[t0, folder] = (command, what, int(ms), folder, why)


def kind(why):
    """The reason without what is only true of one project."""
    why = re.sub(r"(?<![\w.])/?(?:[\w.@+~-]+/)+([\w.@+~-]+)", lambda m: re.sub(r"^.*(\.\w+)$", r"*\1", m[1]), why)
    return re.sub(r"\d+", "N", why)[:110]


def top(title, reasons):
    if not reasons: return
    print(f"\n{title}")
    folders = collections.defaultdict(set)
    count = collections.Counter()
    for why, folder in reasons: count[kind(why)] += 1; folders[kind(why)].add(folder)
    for why, n in count.most_common(8): print(f"  {n:5}  in {len(folders[why]):2} folders  {why}")


if not commands: sys.exit(f"nothing in {log} for this")
print(f"{'':8}{'all':>6}" + "".join(f"{w:>18}" for w in WAYS))
for c in ("build", "run", "test"):
    these = [x for x in commands.values() if x[0] == c]
    if not these: continue
    cells = []
    for w in WAYS:
        ms = [x[2] for x in these if x[1] == w]
        cells.append(f"{len(ms)} {100 * len(ms) // len(these):3}%" + (f" {statistics.median(ms) / 1000:6.2f}s" if ms and w != "left" else " " * 8))
    print(f"{c:8}{len(these):6}" + "".join(f"{x:>18}" for x in cells))
print("(share, and the median time until the build was done)")
ours = sum(1 for x in commands.values() if x[1] in ("replayed", "took over"))
print(f"{100 * ours // len(commands)}% without MSBuild. Checked by the real dotnet: {checks['checked']} right, {checks['wrong']} WRONG, {checks['not checked']} changed meanwhile")
if own["of"]: print(f"Our C# compiler did {own['done']} of {own['of']} compilations without a server. Checked by Roslyn: {own['csc right']} right, {own['csc wrong']} WRONG, {own['csc not checked']} changed meanwhile or random")
for at, folder, why in wrong: print(f"  WRONG  {at}  {folder}  {why[:300]}")
top("Recorded, because", [(x[4], x[3]) for x in commands.values() if x[1] == "recorded"])
top("Left to the real dotnet, because", [(x[4], x[3]) for x in commands.values() if x[1] == "left"])
top("Will be left from now on, because", [(why, f) for (_, f), why in refused.items()])
top("Cannot be taken over by another worktree, because", [(why, "") for why in unshelved.elements()])
