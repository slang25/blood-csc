"""alike.py OURS THEIRS GENERATED: whether two assemblies, each with its PDB, differ only as they must when one was made from
the files that the generators of the other wrote (in the folder GENERATED): in their ids, and in how those files are
summed and packed in the PDB."""
import hashlib, os, re, struct, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pdb

def show(g, b):
    if not g.startswith('1b578a0e'): return b.hex()
    size = int.from_bytes(b[:4], 'little')
    text = zlib.decompress(b[4:], -15) if size else b[4:]
    return 'embedded ' + hashlib.sha256(text.removeprefix(b'\xef\xbb\xbf')).hexdigest()
pdb.show = show

def inside(path, folder):
    """All that the PDB says, without its id and the sums of files in this folder."""
    x = pdb.Pdb(path)
    sums = r'^(document \d+ %s/.*?\.cs) [0-9a-f]{8} [0-9a-f]+ ' % re.escape(folder)
    return [re.sub(sums, r'\1 ', l) for l in x.head()] + [str(m) for m in x.methods()]

def plain(path):
    """The assembly with zeros for its ids: the stamps, the module's id, what names the PDB, and the signature."""
    d = bytearray(open(path, 'rb').read()); at = lambda f, o: struct.unpack_from('<' + f, d, o)
    head = at('I', 0x3c)[0]; optional = head + 24
    folders = optional + (112 if at('H', optional)[0] == 0x20b else 96)
    first = optional + at('H', head + 20)[0]
    sections = [at('4I', first + 40*i + 8) for i in range(at('H', head + 6)[0])]
    def file(rva):
        for size, start, raw, where in sections:
            if start <= rva < start + max(size, raw): return where + rva - start
    def clear(o, n): d[o:o+n] = bytes(n)
    clear(head + 8, 4); clear(optional + 64, 4)
    rva, size = at('2I', folders + 6*8)
    for o in range(file(rva), file(rva) + size, 28) if rva else []:
        kind, n, _, where = at('4I', o + 12); clear(o + 4, 4)
        if kind == 2: clear(where + 4, 16)
        if kind == 19: clear(where + d[where:where+n].index(0) + 1, n - d[where:where+n].index(0) - 1)
    cli = file(at('I', folders + 14*8)[0]); rva, size = at('2I', cli + 32)
    if rva: clear(file(rva), size)
    root = file(at('I', cli + 8)[0]); o = root + 16 + at('I', root + 12)[0]
    streams = at('H', o + 2)[0]; o += 4
    for _ in range(streams):
        where, size = at('2I', o); end = d.index(0, o + 8)
        if d[o+8:end] == b'#GUID': clear(root + where, 16)
        o = o + 8 + (end - o - 8)//4*4 + 4
    return bytes(d)

def main():
    ours, theirs, folder = sys.argv[1:]; other = lambda p: p[:-4] + '.pdb'
    a, b = plain(ours), plain(theirs); x, y = inside(other(ours), folder), inside(other(theirs), folder)
    wrong = sum(i != j for i, j in zip(a, b)) + abs(len(a) - len(b)); lines = sum(i != j for i, j in zip(x, y)) + abs(len(x) - len(y))
    print('assembly', 'same,' if not wrong else 'DIFFERENT in %d bytes,' % wrong, 'PDB', 'same' if not lines else 'DIFFERENT in %d parts' % lines, '(%d parts)' % len(x))
if __name__ == '__main__': main()
