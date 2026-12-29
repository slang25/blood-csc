#!/usr/bin/env python3
"""Takes portable PDBs apart to compare them.

pdb.py FILE.pdb [DLL]           everything in it, method by method
pdb.py OURS.pdb THEIRS.pdb [N]  what is equal, and the first N methods that differ (20)
The DLL next to a PDB, of the same name, gives the names of the methods.
"""
import struct, sys, os, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pe

T = {0x30:'Document',0x31:'MethodDebugInformation',0x32:'LocalScope',0x33:'LocalVariable',0x34:'LocalConstant',0x35:'ImportScope',0x36:'StateMachineMethod',0x37:'CustomDebugInformation'}
CDI = [6,4,1,2,8,9,10,0,14,23,20,17,26,27,32,35,38,39,40,42,44,43,0x30,0x32,0x33,0x34,0x35]
class Pdb:
    def __init__(self, path):
        d = self.d = open(path, 'rb').read(); m = 0
        assert d[:4] == b'BSJB', path
        u32 = lambda o: struct.unpack_from('<I', d, o)[0]
        o = 16 + u32(12) + 2; k = struct.unpack_from('<H', d, o)[0]; o += 2; self.streams = {}; self.order = []
        for _ in range(k):
            a, z = u32(o), u32(o+4); e = d.index(b'\0', o+8); name = d[o+8:e].decode(); o = o+8+((e-(o+8))//4+1)*4
            self.streams[name] = (a, z); self.order.append((name, a, z))
        p = self.streams['#Pdb'][0]
        self.id = d[p:p+20].hex(); self.entry = u32(p+20); self.referenced = struct.unpack_from('<Q', d, p+24)[0]
        o = p + 32; self.theirs = {}
        for i in range(64):
            if self.referenced >> i & 1: self.theirs[i] = u32(o); o += 4
        t = self.streams['#~'][0]; heaps = d[t+6]; self.valid = struct.unpack_from('<Q', d, t+8)[0]; self.sorted = struct.unpack_from('<Q', d, t+16)[0]
        p = t + 24; self.count = {}
        for i in range(64):
            if self.valid >> i & 1: self.count[i] = u32(p); p += 4
        c = lambda i: self.count.get(i, self.theirs.get(i, 0))
        ix = lambda i: 4 if c(i) > 65535 else 2
        S, G, B = [4 if heaps & b else 2 for b in (1, 2, 4)]
        coded = 4 if max(c(q) for q in CDI) >= 1 << 11 else 2
        width = {0x30:[B,G,B,G],0x31:[ix(0x30),B],0x32:[ix(6),ix(0x35),ix(0x33),ix(0x34),4,4],0x33:[2,2,S],0x34:[S,B],0x35:[ix(0x35),B],0x36:[ix(6),ix(6)],0x37:[coded,G,B]}
        self.rows = {i: [] for i in width}
        for i in sorted(self.count):
            for _ in range(self.count[i]):
                r = []
                for w in width[i]: r.append(int.from_bytes(d[p:p+w], 'little')); p += w
                self.rows[i].append(r)
        self.widths = width
    def string(self, i):
        o = self.streams['#Strings'][0]+i; return self.d[o:self.d.index(b'\0', o)].decode('utf8', 'replace')
    def blob(self, i):
        o = self.streams['#Blob'][0]+i; n, o = number(self.d, o); return self.d[o:o+n]
    def guid(self, i):
        if i == 0: return '-'
        o = self.streams['#GUID'][0]+(i-1)*16; h = self.d[o:o+16].hex(); return h
    def document(self, i):
        if i == 0: return '-'
        b = self.blob(self.rows[0x30][i-1][0])
        if not b: return ''
        o = 1; parts = []
        while o < len(b):
            n, o = number(b, o); parts.append(self.blob(n).decode('utf8', 'replace') if n else '')
        return chr(b[0]).join(parts)
    def points(self, r):
        doc, at = self.rows[0x31][r]
        if at == 0: return None
        b = self.blob(at); out = []; sig, o = number(b, 0)
        if doc == 0: doc, o = number(b, o); out.append('doc %s' % self.document(doc))
        off = 0; line = col = None; first = True
        while o < len(b):
            n, o = number(b, o)
            if not first and n == 0:
                doc, o = number(b, o); out.append('doc %s' % self.document(doc)); continue
            off = off + n; first = False
            dl, o = number(b, o)
            dc, o = number(b, o) if dl == 0 else signed(b, o)
            if dl == 0 and dc == 0: out.append('%04x hidden' % off); continue
            if line is None: line, o = number(b, o); col, o = number(b, o)
            else:
                x, o = signed(b, o); y, o = signed(b, o); line += x; col += y
            out.append('%04x (%d,%d)-(%d,%d)' % (off, line, col, line+dl, col+dc))
        return sig, out
    def imports(self, i):
        out = []
        while i:
            parent, at = self.rows[0x35][i-1]; b = self.blob(at) if at else b''; o = 0; l = []
            while o < len(b):
                k, o = number(b, o); a = []
                for part in {1:'n', 2:'an', 3:'t', 4:'nn', 5:'n', 6:'na', 7:'nn', 8:'nan', 9:'nt'}[k]:
                    v, o = number(b, o); a.append('T%x' % v if part == 't' else 'A%d' % v if part == 'a' else repr(self.blob(v))[2:-1])
                l.append('%d:%s' % (k, ','.join(a)))
            out.append('[' + ' '.join(l) + ']'); i = parent
        return ' < '.join(out)
    def scopes(self):
        by = {}; r = self.rows[0x32]; v = self.rows[0x33]; c = self.rows[0x34]
        for k, (m, imp, var, con, a, n) in enumerate(r):
            to = r[k+1][2] if k+1 < len(r) else len(v)+1; con_to = r[k+1][3] if k+1 < len(r) else len(c)+1
            l = by.setdefault(m, []); l.append('scope %04x-%04x %s' % (a, a+n, self.imports(imp)))
            for q in range(var, to): l.append('    [%d] %s%s%s' % (v[q-1][1], self.string(v[q-1][2]), ' hidden' if v[q-1][0] else '', self.custom(24, q)))
            for q in range(con, con_to): l.append('    const %s %s%s' % (self.string(c[q-1][0]), self.blob(c[q-1][1]).hex(), self.custom(25, q)))
        return by
    def custom(self, tag, row):
        if not hasattr(self, 'by'):
            self.by = {}
            for p, g, b in self.rows[0x37]: self.by.setdefault((p & 31, p >> 5), []).append((self.guid(g), self.blob(b)))
        return ''.join('\n        %s %s' % (g[:8], show(g, b)) for g, b in self.by.get((tag, row), []))
    def method(self, r, scopes, machines):
        l = []; p = self.points(r)
        if p: l.append('locals %d doc %s' % (p[0], self.document(self.rows[0x31][r][0]))); l += p[1]
        l += scopes.get(r+1, [])
        if r+1 in machines: l.append('kickoff %x' % machines[r+1])
        c = self.custom(0, r+1)
        if c: l += [x.strip() for x in c.strip().split('\n')]
        return l
    def methods(self):
        s = self.scopes(); k = dict(self.rows[0x36])
        return [self.method(r, s, k) for r in range(len(self.rows[0x31]))]
    def head(self):
        l = ['entry %x' % self.entry, 'sorted %x' % self.sorted, 'referenced %x' % self.referenced, 'counts %s' % self.theirs]
        for i, (n, a, h, g) in enumerate(self.rows[0x30]): l.append('document %d %s %s %s %s%s' % (i+1, self.document(i+1), self.guid(a)[:8], self.blob(h).hex(), self.guid(g)[:8], self.custom(22, i+1)))
        l += self.custom(7, 1).strip('\n').split('\n')
        for (tag, row) in getattr(self, 'by'):
            if tag not in (0, 7, 22, 24, 25): l.append('custom on %d:%d%s' % (tag, row, self.custom(tag, row)))
        return l

def show(g, b):
    if g.startswith('05ecfeb5'): return ' '.join(x.decode('utf8', 'replace') for x in b.split(b'\0'))
    return b.hex() if len(b) < 400 else '%d bytes %s' % (len(b), b.hex()[:400])
def number(d, o):
    b = d[o]
    if b < 0x80: return b, o+1
    if b < 0xc0: return (b & 0x3f) << 8 | d[o+1], o+2
    return (b & 0x1f) << 24 | d[o+1] << 16 | d[o+2] << 8 | d[o+3], o+4
def signed(d, o):
    n, e = number(d, o); w = {1:6, 2:13, 4:28}[e-o]; v = n >> 1
    return (v - (1 << w) if n & 1 else v), e

def names(dll):
    if not os.path.exists(dll): return []
    p = pe.Pe(dll); own = {}
    types = [p.raw(2, i) for i in range(p.count[2])]
    for i, t in enumerate(types):
        to = types[i+1][5] if i+1 < len(types) else p.count.get(6, 0)+1
        for m in range(t[5], to): own[m] = (p.string(t[2])+'.' if t[2] else '')+p.string(t[1])
    return ['%s::%s' % (own.get(i+1), p.string(p.raw(6, i)[3])) for i in range(p.count.get(6, 0))]

def main():
    a = sys.argv[1:]; x = Pdb(a[0]); n = names(a[1] if len(a) > 1 and a[1].endswith('.dll') else a[0][:-4]+'.dll')
    name = lambda i: n[i] if i < len(n) else '?'
    if len(a) < 2 or a[1].endswith('.dll'):
        print('id', x.id, 'streams', x.order); print('\n'.join(x.head()))
        for i, l in enumerate(x.methods()):
            if l: print('%d %s' % (i+1, name(i))); print('\n'.join('  '+q for q in l))
        return
    y = Pdb(a[1]); most = int(a[2]) if len(a) > 2 else 20
    if x.d == y.d: print('IDENTICAL', len(x.d)); return
    n = n or names(a[1][:-4]+'.dll')
    p, q = x.methods(), y.methods(); same = sum(i == j for i, j in zip(p, q))
    print('DIFFERENT ours %d theirs %d bytes; methods ours %d theirs %d, equal %d' % (len(x.d), len(y.d), len(p), len(q), same))
    for t in T:
        u, v = x.rows[t], y.rows[t]
        if u != v: print('  %-24s ours %6d theirs %6d first difference in row %d' % (T[t], len(u), len(v), next((i+1 for i, (r, s) in enumerate(zip(u, v)) if r != s), min(len(u), len(v))+1)))
    for s in ('#Strings', '#US', '#GUID', '#Blob', '#~', '#Pdb'):
        i, j = [z.d[z.streams[s][0]:sum(z.streams[s])] if s in z.streams else b'' for z in (x, y)]
        if i != j: print('  %-24s ours %6d theirs %6d first difference at %d' % (s, len(i), len(j), next((k for k, (r, s) in enumerate(zip(i, j)) if r != s), min(len(i), len(j)))))
    for l in difflib.unified_diff(y.head(), x.head(), 'theirs', 'ours', n=0, lineterm=''): print(l[:300])
    k = 0
    for i, (u, v) in enumerate(zip(p, q)):
        if u == v: continue
        k += 1
        if k > most: break
        print('%d %s' % (i+1, name(i)))
        for l in list(difflib.unified_diff(v, u, n=0, lineterm=''))[2:24]:
            if not l.startswith('@@'): print('   ', l[:200])
if __name__ == '__main__': main()
