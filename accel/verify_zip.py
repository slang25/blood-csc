"""For the scripts that compare files: what is in one, where a NuGet package has times in it that no two builds share."""
import struct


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
