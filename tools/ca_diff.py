#!/usr/bin/env python3
"""ca_diff.py OURS THEIRS: the custom attributes that only one of two assemblies has, with what they are on."""
import collections, sys
import pe


def who(p, s):
    table, i = s.split(":")
    i = int(i)
    if table == "MemberRef":
        a = p.row(10, i - 1).split(" | ")
        return f"{who(p, a[0])}::{a[1]}"
    if table == "TypeRef":
        return p.row(1, i - 1).split(" | ", 1)[1].replace(" | ", "@")
    if table == "TypeDef":
        return p.row(2, i - 1).split(" | ")[1]
    if table in ("MethodDef", "Field"):
        t, column, name = (6, 5, 3) if table == "MethodDef" else (4, 4, 1)
        owner = [k for k in range(p.count[2]) if p.raw(2, k)[column] <= i][-1]
        return f"{who(p, f'TypeDef:{owner + 1}')}.{p.row(t, i - 1).split(' | ')[name]}"
    if table == "Param":
        owner = [k for k in range(p.count[6]) if p.raw(6, k)[5] <= i][-1]
        return f"{who(p, f'MethodDef:{owner + 1}')}({p.row(8, i - 1)})"
    return s


def all_of(p):
    return collections.Counter("%s <- %s %s" % (who(p, a[0]), who(p, a[1]), a[2][:80]) for a in (r.split(" | ") for r in p.rows(12)))


x, y = (all_of(pe.Pe(f)) for f in sys.argv[1:3])
for k in y - x: print(" theirs", k)
for k in x - y: print(" ours  ", k)
