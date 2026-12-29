#!/usr/bin/env python3
"""Takes .NET assemblies apart to compare them.

pe.py FILE              sections, streams and row counts
pe.py FILE TABLE        the rows of one table, with names and blobs filled in
pe.py OURS THEIRS       which parts are equal, table by table
pe.py OURS THEIRS TABLE [N]   the first N rows that differ
"""
import struct, sys, collections, difflib

TABLES = {0:'Module',1:'TypeRef',2:'TypeDef',4:'Field',6:'MethodDef',8:'Param',9:'InterfaceImpl',10:'MemberRef',11:'Constant',12:'CustomAttribute',13:'FieldMarshal',14:'DeclSecurity',15:'ClassLayout',16:'FieldLayout',17:'StandAloneSig',18:'EventMap',20:'Event',21:'PropertyMap',23:'Property',24:'MethodSemantics',25:'MethodImpl',26:'ModuleRef',27:'TypeSpec',28:'ImplMap',29:'FieldRva',32:'Assembly',35:'AssemblyRef',38:'File',39:'ExportedType',40:'ManifestResource',41:'NestedClass',42:'GenericParam',43:'MethodSpec',44:'GenericParamConstraint'}
CODED = {
 'TypeDefOrRef':(2,[2,1,27]),'HasConstant':(2,[4,8,23]),
 'HasCustomAttribute':(5,[6,4,1,2,8,9,10,0,14,23,20,17,26,27,32,35,38,39,40,42,44,43]),
 'HasFieldMarshal':(1,[4,8]),'HasDeclSecurity':(2,[2,6,32]),'MemberRefParent':(3,[2,1,26,6,27]),
 'HasSemantics':(1,[20,23]),'MethodDefOrRef':(1,[6,10]),'MemberForwarded':(1,[4,6]),
 'Implementation':(2,[38,35,39]),'CustomAttributeType':(3,[None,None,6,10]),'ResolutionScope':(2,[0,26,35,1]),'TypeOrMethodDef':(1,[2,6])}
S,G,B='S','G','B'
ROWS = {
 0:[2,S,G,G,G],1:['ResolutionScope',S,S],2:[4,S,S,'TypeDefOrRef',(4,),(6,)],4:[2,S,B],6:[4,2,2,S,B,(8,)],8:[2,2,S],9:[(2,),'TypeDefOrRef'],
 10:['MemberRefParent',S,B],11:[2,'HasConstant',B],12:['HasCustomAttribute','CustomAttributeType',B],13:['HasFieldMarshal',B],14:[2,'HasDeclSecurity',B],
 15:[2,4,(2,)],16:[4,(4,)],17:[B],18:[(2,),(20,)],20:[2,S,'TypeDefOrRef'],21:[(2,),(23,)],23:[2,S,B],24:[2,(6,),'HasSemantics'],
 25:[(2,),'MethodDefOrRef','MethodDefOrRef'],26:[S],27:[B],28:[2,'MemberForwarded',S,(26,)],29:[4,(4,)],
 32:[4,2,2,2,2,4,B,S,S],35:[2,2,2,2,4,B,S,S,B],38:[4,S,B],39:[4,4,S,S,'Implementation'],40:[4,4,S,'Implementation'],41:[(2,),(2,)],
 42:[2,2,'TypeOrMethodDef',S],43:['MethodDefOrRef',B],44:[(42,),'TypeDefOrRef']}

class Pe:
    def __init__(self, path):
        d = self.d = open(path,'rb').read()
        u16=lambda o:struct.unpack_from('<H',d,o)[0]; u32=lambda o:struct.unpack_from('<I',d,o)[0]
        self.u16,self.u32=u16,u32
        pe=u32(0x3c); n=u16(pe+6); opt=pe+24; self.pe=pe
        self.plus=u16(opt)==0x20b
        dirs=opt+(112 if self.plus else 96)
        self.dirs=[(u32(dirs+i*8),u32(dirs+i*8+4)) for i in range(16)]
        at=opt+u16(pe+20)
        self.sections=[]
        for i in range(n):
            o=at+i*40
            self.sections.append((d[o:o+8].rstrip(b'\0').decode(),u32(o+12),u32(o+8),u32(o+20),u32(o+16)))
        self.headers=d[:self.sections[0][3]]
        c=self.off(self.dirs[14][0]); self.cor=d[c:c+72]; self.cor_rva=self.dirs[14][0]
        self.meta_rva,self.meta_size=u32(c+8),u32(c+12)
        self.resources=(u32(c+24),u32(c+28)); self.strong=(u32(c+32),u32(c+36))
        m=self.meta=self.off(self.meta_rva)
        o=m+16+u32(m+12)+2; k=u16(o); o+=2; self.streams={}
        for _ in range(k):
            a,z=u32(o),u32(o+4); e=d.index(b'\0',o+8); name=d[o+8:e].decode(); o=o+8+((e-(o+8))//4+1)*4
            self.streams[name]=(m+a,z)
        t=self.streams['#~'][0]; heaps=d[t+6]; self.valid=struct.unpack_from('<Q',d,t+8)[0]; self.sorted=struct.unpack_from('<Q',d,t+16)[0]
        p=t+24; self.count={}
        for i in range(64):
            if self.valid>>i&1: self.count[i]=u32(p); p+=4
        c=lambda i:self.count.get(i,0)
        self.at={}; self.size={}
        def width(x):
            if isinstance(x,int): return x
            if x=='S': return 4 if heaps&1 else 2
            if x=='G': return 4 if heaps&2 else 2
            if x=='B': return 4 if heaps&4 else 2
            if isinstance(x,tuple): return 4 if c(x[0])>65535 else 2
            b,ts=CODED[x]; return 4 if max(c(q) for q in ts if q is not None)>=1<<(16-b) else 2
        self.width={i:[width(x) for x in ROWS[i]] for i in ROWS}
        for i in sorted(self.count): self.at[i]=p; p+=sum(self.width[i])*self.count[i]
        self.tables_end=p
    def off(self,rva):
        for n,va,vs,raw,rs in self.sections:
            if va<=rva<va+max(vs,rs): return rva-va+raw
        return None
    def raw(self,t,i):
        o=self.at[t]+sum(self.width[t])*i; r=[]
        for w in self.width[t]: r.append(int.from_bytes(self.d[o:o+w],'little')); o+=w
        return r
    def string(self,i):
        o=self.streams['#Strings'][0]+i; return self.d[o:self.d.index(b'\0',o)].decode('utf8','replace')
    def blob(self,i):
        o=self.streams['#Blob'][0]+i; b=self.d[o]
        if b<0x80: n=b;o+=1
        elif b<0xc0: n=(b&0x3f)<<8|self.d[o+1];o+=2
        else: n=(b&0x1f)<<24|self.d[o+1]<<16|self.d[o+2]<<8|self.d[o+3];o+=4
        return self.d[o:o+n].hex()
    def show(self,x,v):
        if isinstance(x,int): return '%x'%v
        if x=='S': return self.string(v)
        if x=='G': return '#%d'%v
        if x=='B': return self.blob(v) if v else '-'
        if isinstance(x,tuple): return '%s:%d'%(TABLES[x[0]],v)
        b,ts=CODED[x]; t=ts[v&(1<<b)-1]; return '%s:%d'%(TABLES.get(t),v>>b)
    def row(self,t,i): return ' | '.join(self.show(x,v) for x,v in zip(ROWS[t],self.raw(t,i)))
    def rows(self,t): return [self.row(t,i) for i in range(self.count.get(t,0))]
    def part(self,name): a,z=self.streams.get(name,(0,0)); return self.d[a:a+z]

def main():
    a=sys.argv[1:]
    num={v:k for k,v in TABLES.items()}
    p=Pe(a[0])
    if len(a)==1 or a[1] in num:
        if len(a)>1:
            for i,r in enumerate(p.rows(num[a[1]])): print(i+1,r)
            return
        print('sections',[(s[0],hex(s[1]),s[2],s[3],s[4]) for s in p.sections])
        print('dirs',[(i,hex(x),y) for i,(x,y) in enumerate(p.dirs) if y])
        print('cor',p.cor.hex()); print('metadata',hex(p.meta_rva),p.meta_size,'resources',p.resources,'strong',p.strong)
        print('streams',{k:v[1] for k,v in p.streams.items()}); print('sorted %x'%p.sorted)
        print({TABLES[k]:v for k,v in p.count.items()}); return
    q=Pe(a[1])
    if len(a)>2:
        t=num[a[2]]; n=int(a[3]) if len(a)>3 else 20; x,y=p.rows(t),q.rows(t); k=0
        for l in difflib.unified_diff(y,x,'theirs','ours',n=0,lineterm='') if len(x)+len(y)<4000 else ('%d\n  - %s\n  + %s'%(i+1,y[i] if i<len(y) else '',x[i] if i<len(x) else '') for i in range(max(len(x),len(y))) if (x[i:i+1]!=y[i:i+1])):
            print(l[:400]); k+=1
            if k>=n: break
        return
    same='identical' if p.d==q.d else 'DIFFERENT'
    print('files',same,len(p.d),len(q.d))
    for t in sorted(set(p.count)|set(q.count)):
        x,y=p.rows(t),q.rows(t); eq=sum(i==j for i,j in zip(x,y)); both=sum((collections.Counter(x)&collections.Counter(y)).values())
        print('%-24s ours %6d theirs %6d  equal in place %6d  equal anywhere %6d%s'%(TABLES[t],len(x),len(y),eq,both,'' if x==y else '   <--'))
    for s in ['#Strings','#US','#GUID','#Blob','#~']: print('%-10s ours %8d theirs %8d %s'%(s,len(p.part(s)),len(q.part(s)),'identical' if p.part(s)==q.part(s) else '<--'))
    print('headers', 'identical' if p.headers==q.headers else '<--', 'cor', 'identical' if p.cor==q.cor else '<--')
if __name__=='__main__': main()
