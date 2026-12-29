#!/usr/bin/env python3
"""Compare our method bodies with Roslyn's, method by method.

compare_il.py OURS GOLD [--show N] [--only TEXT] [--by-first]

Both files hold one method after another: a header line that starts with `M `, then lines that start
with a space. A body counts as identical only when every line is.
"""
import collections
import difflib
import sys


def bodies(path):
    r, name, lines = {}, None, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("M "):
                if name is not None:
                    r.setdefault(name, []).append(lines)
                name, lines = line.rstrip("\n"), []
            else:
                lines.append(line.rstrip("\n"))
    if name is not None:
        r.setdefault(name, []).append(lines)
    return r


def option(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def shape(line):
    """An instruction without its operand and offset, for grouping."""
    parts = line.split()
    return " ".join(parts[1:2]) if parts and parts[0] not in ("max", "locals") else line.split()[0] if parts else ""


def main():
    ours, gold = bodies(sys.argv[1]), bodies(sys.argv[2])
    show, only = int(option("--show", "0")), option("--only", None)
    same, wrong, extra = 0, [], []
    for name, all_ in ours.items():
        if name not in gold:
            extra.append(name)
            continue
        for mine, theirs in zip(all_, gold[name]):
            if mine == theirs:
                same += 1
            else:
                wrong.append((name, mine, theirs))
    total = sum(len(v) for v in gold.values())
    done = same + len(wrong)
    print(f"{same} of {total} bodies identical ({100 * same / total:.1f}%); {done} compiled, {100 * same / max(done, 1):.1f}% of those right; {len(extra)} not in gold")
    for n in extra[:5]:
        print("  extra", n)
    groups = collections.defaultdict(list)
    for w in wrong:
        a, b = w[1][1:], w[2][1:]
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        key = (shape(a[k]) if k < len(a) else "end", shape(b[k]) if k < len(b) else "end") if a != b else ("header", "header")
        groups[key].append(w)
    for key, ws in sorted(groups.items(), key=lambda g: -len(g[1]))[:int(option("--groups", "30"))]:
        ws.sort(key=lambda w: len(w[2]))
        print(f"{len(ws):6}  ours {key[0]:<14} gold {key[1]:<14} {ws[0][0][:150]}")
    picked = [w for w in wrong if only is None or only in w[0]]
    kind = option("--kind", None)
    if kind:
        a, b = kind.split(",")
        picked = groups.get((a, b), [])
    picked.sort(key=lambda w: len(w[2]))
    skip = int(option("--skip", "0"))
    for name, mine, theirs in picked[skip:skip + show]:
        print("\n" + name)
        for line in difflib.unified_diff(theirs, mine, "gold", "ours", lineterm="", n=3):
            if not line.startswith(("---", "+++", "@@")):
                print("  " + line[:200])


main()
