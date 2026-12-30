"""Moves a compiled assembly and its portable PDB from one checkout to another, without compiling.
   `move` is a function from a path to the new path, with `root`, the old checkout, and `key`, from key(snk) or None.
   move_all is the way in. What it cannot move it names, with the reason: that has to be compiled."""
import struct,hashlib,zlib,re
import deflate as D
U=struct.unpack_from
def al(x,n): return (x+n-1)//n*n
def rd(b,i):
    c=b[i]
    if c<0x80: return c,i+1
    if c<0xC0: return (c&0x3f)<<8|b[i+1],i+2
    return (c&0x1f)<<24|b[i+1]<<16|b[i+2]<<8|b[i+3],i+4
def wr(v): return bytes([v]) if v<0x80 else struct.pack(">H",v|0x8000) if v<0x4000 else struct.pack(">I",v|0xC0000000)
def cid(h):
    r=bytearray(h[:20]); r[7]=r[7]&15|0x40; r[8]=r[8]&0x3f|0x80; r[19]|=0x80; return bytes(r)
def streams(b,at=0):
    n,=U("<I",b,at+12); p=at+16+n; k,=U("<H",b,p+2); p+=4; s={}
    for _ in range(k):
        o,z=U("<II",b,p); e=b.index(0,p+8); s[b[p+8:e].decode()]=(at+o,z); p=al(e+1-at,4)+at
    return s
class Heap:
    def __init__(s): s.at={b"":0}; s.out=bytearray(1)
    def add(s,x):
        if x not in s.at: s.at[x]=len(s.out); s.out+=wr(len(x))+x
        return s.at[x]
# columns of tables 0x30..0x37: 2, 4, s(tring) g(uid) b(lob) m(ethod) p(arent) or a table's number
COL=["bgbg","Db","mIVC44","22s","sb","Ib","mm","pgb"]
def pdb(b,move):
    S=streams(b); hp,_=S["#Pdb"]; tp,_=S["#~"]; bp,bz=S["#Blob"]; blob=b[bp:bp+bz]
    ref,=U("<Q",b,hp+24); rows=[0]*64; q=hp+32
    for i in range(64):
        if ref>>i&1: rows[i],=U("<I",b,q); q+=4
    hs=b[tp+6]; val,=U("<Q",b,tp+8); q=tp+24
    for i in range(64):
        if val>>i&1: rows[i],=U("<I",b,q); q+=4
    par=max(rows[i] for i in [0,1,2,4,6,8,9,10,14,17,20,23,26,27,32,35,38,39,40,42,43,44,0x30,0x32,0x33,0x34,0x35])
    T={"D":0x30,"I":0x35,"V":0x33,"C":0x34}
    def w(c,wb):
        if c in "2g": return 2
        if c=="4": return 4
        if c=="s": return 4 if hs&1 else 2
        if c=="b": return 4 if wb else 2
        if c=="m": return 4 if rows[6]>0xffff else 2
        if c=="p": return 4 if par>=0x800 else 2
        return 4 if rows[T[c]]>0xffff else 2
    cells=[]
    for t in range(8):
        for _ in range(rows[0x30+t]):
            r=[]
            for c in COL[t]:
                z=w(c,hs&4); r.append(U("<I" if z==4 else "<H",b,q)[0]); q+=z
            cells.append((t,r))
    get=lambda o:(lambda n,i:blob[i:i+n])(*rd(blob,o))
    names,imports,links=set(),set(),set()
    for t,r in cells:
        if t==0: names.add(r[0])
        if t==5: imports.add(r[1])
        if t==7: links.add(r[2])
    H=Heap(); new={0:0}
    def docname(x):
        sep=x[:1]; i=1; parts=[]
        while i<len(x): o,i=rd(x,i); parts.append(get(o))
        p=move(sep.join(parts).decode()).encode()
        return sep+b"".join(wr(H.add(k)) for k in p.split(sep))
    partrefs=set()
    for o in names:
        x=get(o); i=1
        while i<len(x): k,i=rd(x,i); partrefs.add(k)
    def scope(x):
        i=0; o=b""
        while i<len(x):
            k,i=rd(x,i); o+=wr(k)
            for f in {1:"b",2:"nb",3:"t",4:"bb",5:"b",6:"bn",7:"bb",8:"bnb",9:"bt"}[k]:
                v,i=rd(x,i); o+=wr((new[v] if new.get(v) is not None else H.add(get(v))) if f=="b" else v)
        return o
    i=1
    while i<bz:
        o=i; n,j=rd(blob,i); x=blob[j:j+n]; i=j+n
        if n==0: continue            # padding
        if o in names: x=docname(x)
        elif o in imports: x=scope(x)
        elif o in links and x[:1]==b"{" and x[-1:]==b"}" and b'"documents"' in x: x=move(x.decode()).encode()
        elif o in links and n>24 and getattr(move,"ids",None):
            for u in move.ids:
                if u in x: x=x.replace(u,move.ids[u])
        elif o in partrefs and o not in new: new[o]=None; continue   # added again by the name that needs it
        new[o]=H.add(x)
    for o in partrefs:
        if new.get(o) is None and get(o) in H.at: new[o]=H.at[get(o)]
    hb=bytes(H.out); wb=len(hb)>0xffff
    s=bytearray(b[tp:tp+24]); s[6]=hs&~4|(4 if wb else 0)
    for i in range(64):
        if val>>i&1: s+=struct.pack("<I",rows[i])
    for t,r in cells:
        for c,v in zip(COL[t],r):
            if c=="b": v=new[v]
            s+=struct.pack("<I" if w(c,wb)==4 else "<H",v)
    s+=b"\0"; s+=bytes(-len(s)%4); hb+=bytes(-len(hb)%4)
    body={"#~":bytes(s),"#Blob":hb}
    first=min(o for o,_ in S.values()); out=bytearray(b[:first]); at=first; n,=U("<I",b,12); p=16+n+4
    for k,(o,z) in S.items():
        d=body.get(k,b[o:o+z]); struct.pack_into("<II",out,p,at,len(d)); p=al(p+8+len(k)+1,4); out+=d; at+=len(d)
    out[hp:hp+20]=bytes(20); h=hashlib.sha256(out).digest(); out[hp:hp+20]=cid(h); return bytes(out)
def dll(b,move,pdbb):
    e,=U("<I",b,0x3c); o=e+24; n,=U("<H",b,e+6); assert U("<H",b,o)[0]==0x10b,"PE32+"
    dd=o+96; so=o+U("<H",b,e+20)[0]; vs,va,rs,ra=U("<IIII",b,so+8); f=lambda r:r-va+ra
    drva,dz=U("<II",b,dd+48); irva,=U("<I",b,dd+8); cor=f(U("<I",b,dd+112)[0]); mrva,mz=U("<II",b,cor+8)
    srva,sz=U("<II",b,cor+32); sig=sz and any(b[f(srva):f(srva)+sz]); assert not sig or move.key,"signed"
    out0=bytearray(b)
    if sz: out0[f(srva):f(srva)+sz]=bytes(sz)
    struct.pack_into("<I",out0,o+64,0); b=bytes(out0)
    out=bytearray(b[:f(drva)]); ent=[]; end=drva+dz; h=None
    m17=None
    for k in range(dz//28):
        t,sz_,r_,ptr=struct.unpack_from("<IIII",b,f(drva)+28*k+12)
        if t==17: pdbb=pdb(zlib.decompress(b[ptr+8:ptr+sz_],-15),move); m17=b"MPDB"+struct.pack("<I",len(pdbb))+D.chunked(pdbb,pieces(pdbb))
    if pdbb: z=bytearray(pdbb); hp=streams(z)["#Pdb"][0]; z[hp:hp+20]=bytes(20); h=hashlib.sha256(z).digest(); i=cid(h)
    for k in range(dz//28):
        c,ts,v,t,dn,r,ptr=struct.unpack_from("<IIIIIII",b,f(drva)+28*k); d=b[ptr:ptr+dn]
        if t==2: ts,=U("<I",i,16); d=b"RSDS"+i[:16]+d[20:24]+move(d[24:-1].decode()).encode()+b"\0"
        if t==19: d=b"SHA256\0"+h
        if t==17: d=m17
        ent.append((c,ts,v,t,d))
    x=move.root.encode(); y=move.root.encode("utf-16le") ; ends=[(f(drva),f(irva))]
    assert b.find(x,0,f(drva))<0 and b.find(y)<0,"code knows its path"
    assert not re.search(rb">F[0-9A-F]{64}__",b),"file-local types"
    for c,ts,v,t,d in ent: out+=struct.pack("<IIIIIII",c,ts,v,t,len(d),end if d else 0,f(end) if d else 0); end+=len(d)
    for x in ent: out+=x[4]
    old_entry=al(irva-va+0x50,4)+2; new_entry=al(end-va+0x50,4)+2; sh=end-irva
    imp=bytearray(b[f(irva):f(irva)+0x4f]);
    for k in (0,12,16,40):
        v,=U("<I",imp,k)
        if v>=irva: struct.pack_into("<I",imp,k,v+sh)
    out+=imp; out+=bytes(ra+new_entry-len(out)); out+=b[ra+old_entry:ra+old_entry+6]
    old_data,new_data=al(old_entry+6,8),al(new_entry+6,8)
    if vs>old_data:
        out+=bytes(ra+new_data-len(out)); out+=b[ra+old_data:ra+vs]
        if old_data!=new_data: rva_rows(out,f(mrva),new_data-old_data)
    nvs=len(out)-ra; nrs=al(nvs,512); mvd=al(va+nvs,0x2000)-al(va+vs,0x2000)
    out+=bytes(ra+nrs-len(out)); out+=b[ra+rs:]
    struct.pack_into("<I",out,so+8,nvs); struct.pack_into("<I",out,so+16,nrs); struct.pack_into("<I",out,o+4,nrs)
    for k in range(1,n):
        p,=U("<I",out,so+40*k+20); struct.pack_into("<I",out,so+40*k+20,p+nrs-rs)
        v,=U("<I",out,so+40*k+12); struct.pack_into("<I",out,so+40*k+12,v+mvd)
        if out[so+40*k:so+40*k+5]==b".rsrc" and mvd: res(out,p+nrs-rs,0,mvd)
    if mvd:
        for q in (dd+16,dd+40): 
            v,=U("<I",out,q); struct.pack_into("<I",out,q,v+mvd if v else 0)
        v,=U("<I",out,o+56); struct.pack_into("<I",out,o+56,v+mvd)
    struct.pack_into("<I",out,o+16,va+new_entry); struct.pack_into("<I",out,dd+8,end)
    struct.pack_into("<I",out,f(U("<I",b,dd+96)[0]),va+end-va+52)
    # the relocation block, which says where the entry point's address is
    q=so+40*(n-1); rr,=U("<I",out,q+20); struct.pack_into("<IIH",out,rr,(va+new_entry+2)&~0xfff,12,0x3000|(va+new_entry+2)&0xfff)
    S=streams(out,f(mrva)); g=S["#GUID"][0]; out[g:g+16]=bytes(16); struct.pack_into("<I",out,e+8,0)
    c=cid(hashlib.sha256(out).digest()); out[g:g+16]=c[:16]; out[e+8:e+12]=c[16:20]
    if sig:
        p=f(srva); hd=so+40*n; h=hashlib.sha1(out[:hd]+out[al(hd,512):p]+out[p+sz:]).digest(); N,X=move.key
        em=b"\0\1"+b"\xff"*(sz-38)+b"\0"+bytes.fromhex("3021300906052b0e03021a05000414")+h; out[p:p+sz]=pow(int.from_bytes(em,"big"),X,N).to_bytes(sz,"little")
        s=0
        for (v,) in struct.iter_unpack("<H",out): s+=v
        while s>>16: s=(s&0xffff)+(s>>16)
        struct.pack_into("<I",out,o+64,s+len(out))
    return bytes(out)
def res(b,at,d,m):
    n=sum(U("<HH",b,at+d+12))
    for i in range(n):
        v,=U("<I",b,at+d+16+8*i+4)
        if v>>31: res(b,at,v&0x7fffffff,m)
        else: struct.pack_into("<I",b,at+v,U("<I",b,at+v)[0]+m)
def key(p):
    k=open(p,"rb").read(); n=U("<I",k,12)[0]//8; h=n//2; return int.from_bytes(k[20:20+n],"little"),int.from_bytes(k[20+n+5*h:20+2*n+5*h],"little")
def rva_rows(b,at,d):
    """Adds d to the addresses in FieldRVA."""
    S=streams(b,at); tp=S["#~"][0]; hs=b[tp+6]; val,=U("<Q",b,tp+8); q=tp+24; n=[0]*64
    for i in range(64):
        if val>>i&1: n[i],=U("<I",b,q); q+=4
    s=4 if hs&1 else 2; g=4 if hs&2 else 2; bl=4 if hs&4 else 2
    ix=lambda t:4 if n[t]>0xffff else 2
    cd=lambda bits,*ts:4 if max(n[t] for t in ts)>=1<<(16-bits) else 2
    tdr=cd(2,2,1,0x1b); hc=cd(2,4,8,0x17); hca=cd(5,6,4,1,2,8,9,10,0,14,0x17,0x14,0x11,0x1a,0x1b,0x20,0x23,0x26,0x27,0x28,0x2a,0x2c,0x2b)
    mrp=cd(3,2,1,0x1a,6,0x1b); mdr=cd(1,6,10); cat=cd(3,6,10); rs=cd(2,0,0x1a,0x23,1); hfm=cd(1,4,8); hds=cd(2,2,6,0x20); hsm=cd(1,0x14,0x17); mf=cd(1,4,6)
    w={0:2+s+3*g,1:rs+2*s,2:4+2*s+tdr+ix(4)+ix(6),3:ix(4),4:2+s+bl,5:ix(6),6:8+s+bl+ix(8),7:ix(8),8:4+s,9:ix(2)+tdr,10:mrp+s+bl,11:2+hc+bl,12:hca+cat+bl,13:hfm+bl,14:2+hds+bl,15:6+ix(2),16:4+ix(4),17:bl,18:ix(2)+ix(0x14),19:ix(0x14),20:2+s+tdr,21:ix(2)+ix(0x17),22:ix(0x17),23:2+s+bl,24:2+ix(6)+hsm,25:ix(2)+2*mdr,26:s,27:bl,28:2+mf+s+ix(0x1a)}
    for t in range(29): q+=n[t]*w.get(t,0)
    z=4+ix(4)
    for i in range(n[29]): struct.pack_into("<I",b,q+z*i,U("<I",b,q+z*i)[0]+d)

def pieces(b):
    """Where the pieces end in which .NET hands a PDB to the compressor."""
    S=streams(b); hp,_=S["#Pdb"]; tp,_=S["#~"]; ref,=U("<Q",b,hp+24); rows=[0]*64; q=hp+32; ends=[]
    for i in range(64):
        if ref>>i&1: rows[i],=U("<I",b,q); q+=4
    ends+=range(4,tp+4,4); ends+=[tp+4,tp+5,tp+6,tp+7,tp+8,tp+16,tp+24]
    hs=b[tp+6]; val,=U("<Q",b,tp+8); q=tp+24
    for i in range(64):
        if val>>i&1: rows[i],=U("<I",b,q); q+=4; ends.append(q)
    par=max(rows[i] for i in [0,1,2,4,6,8,9,10,14,17,20,23,26,27,32,35,38,39,40,42,43,44,0x30,0x32,0x33,0x34,0x35])
    T={"D":0x30,"I":0x35,"V":0x33,"C":0x34}
    w=lambda c:{"2":2,"g":2,"4":4,"s":4 if hs&1 else 2,"b":4 if hs&4 else 2,"m":4 if rows[6]>0xffff else 2,"p":4 if par>=0x800 else 2}.get(c) or (4 if rows[T[c]]>0xffff else 2)
    for t in range(8):
        z=[w(c) for c in COL[t]]
        for _ in range(rows[0x30+t]):
            for x in z: q+=x; ends.append(q)
    s=S["#Strings"][0]; cuts=[]; at=0; last=0
    for e in sorted(ends)+[s]:
        if e-at>1024: cuts.append(last); at=last
        last=e
    g,gz=S["#GUID"]; o=S["#Blob"][0]
    return sorted({*cuts,s,S["#US"][0],*range(g,g+gz,16),o,len(b)}-{0})

def ident(b):
    """How a PDB names a reference: time, size and id."""
    e,=U("<I",b,0x3c); o=e+24; dd=o+(96 if U("<H",b,o)[0]==0x10b else 112); so=o+U("<H",b,e+20)[0]; n,=U("<H",b,e+6)
    S=[U("<IIII",b,so+40*i+8) for i in range(n)]; f=lambda r:next(r-va+ra for vs,va,rs,ra in S if va<=r<va+max(vs,rs))
    g=streams(b,f(U("<I",b,f(U("<I",b,dd+112)[0])+8)[0]))["#GUID"][0]; return b[e+8:e+12]+b[o+56:o+60]+b[g:g+16]
def move_all(them,move):
    """them: name -> (dll, pdb or None). Gives the same moved, and why not for those that cannot be."""
    move.ids={}; done={}; no={}; todo=dict(them); old={k:ident(d) for k,(d,_) in them.items()}
    while todo:
        for k,(d,p) in todo.items():
            try: q=pdb(p,move) if p else None; done[k]=(dll(d,move,q),q)
            except Exception as e: no[k]=str(e) or type(e).__name__
        # a new id goes into the PDBs of those that were compiled against the assembly
        new={old[k]:ident(done[k][0]) for k in todo if k in done}; new={u:v for u,v in new.items() if u!=v and move.ids.get(u)!=v}
        move.ids.update(new); todo={}
        for k,(d,p) in them.items():
            if k in no: continue
            if p is None:
                i=d.find(b"MPDB"); t=zlib.decompressobj(-15).decompress(d[i+8:]) if i>0 else b""
            else: t=p
            if any(u in t for u in new): todo[k]=(d,p)
    return done,no
