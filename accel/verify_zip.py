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


def linked(root, files, known=()):
    """`files`, which are given by their paths in `root`, with a note of which are names of one file, and which have
    another name outside of it, where its number says which that is: it is the same for every build, as it is a file of a
    package. `known`: other files in `root`, which are only looked at for being the same as these."""
    names = {}
    for p in sorted({*files, *known}):
        if not os.path.isfile(f"{root}/{p}") or os.path.islink(f"{root}/{p}"): continue
        s = os.stat(f"{root}/{p}")
        if s.st_nlink > 1: names.setdefault((s.st_dev, s.st_ino), (s.st_nlink, []))[1].append(p)
    for (_, number), (count, same) in names.items():
        also = same * (len(same) > 1) + [f"{number} elsewhere"] * (count > len(same))
        for p in same:
            if p in files: files[p] += " is " + " and ".join(also)
    return files
