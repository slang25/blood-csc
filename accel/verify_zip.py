"""For the scripts that compare files: what is in one, where a NuGet package has times in it that no two builds share."""
import os, struct


def contents(path):
    """The bytes of a file; those of a package with every time in it blank, but compressed as they are and in their order."""
    data = open(path, "rb").read()
    if not path.endswith((".nupkg", ".snupkg")) or data[-22:-18] != b"PK\5\6":
        return data
    data = bytearray(data)
    count, _, at = struct.unpack_from("<HII", data, len(data) - 12)
    for _ in range(count):
        name, extra, comment = struct.unpack_from("<HHH", data, at + 28)
        local, = struct.unpack_from("<I", data, at + 42)
        data[at + 12:at + 16] = data[local + 10:local + 14] = bytes(4)
        at += 46 + name + extra + comment
    return bytes(data)


def linked(root, files, outside=False):
    """`files`, which are given by their paths in `root`, with a note of which are names of one file. `outside`: also of
    those that have another name elsewhere."""
    names = {}
    for p in sorted(files):
        if p.endswith("/") or os.path.islink(f"{root}/{p}"): continue
        s = os.stat(f"{root}/{p}")
        if s.st_nlink > 1: names.setdefault((s.st_dev, s.st_ino), (s.st_nlink, []))[1].append(p)
    for count, same in names.values():
        note = (f" is {same[0]}" if len(same) > 1 else "") + (" and more" if outside and count > len(same) else "")
        for p in same: files[p] += note
    return files
