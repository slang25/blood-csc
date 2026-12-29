"""Deflate as .NET does it: by the same native library, out of the runtime that ran the compiler."""
import ctypes as C,glob,os
class Z(C.Structure): _fields_=[("in_",C.c_void_p),("out",C.c_void_p),("msg",C.c_char_p),("st",C.c_void_p),("ain",C.c_uint32),("aout",C.c_uint32)]
import shutil
ROOT=os.environ.get("DOTNET_ROOT") or os.path.dirname(os.path.realpath(shutil.which("dotnet")))
L=C.CDLL(sorted(glob.glob(ROOT+"/shared/Microsoft.NETCore.App/%s.*/libSystem.IO.Compression.Native.so"%os.environ.get("RT","10.0")))[-1])
def deflate(d,level=6):
    z=Z(); assert L.CompressionNative_DeflateInit2_(C.byref(z),level,8,-15,8,0)==0
    i=C.create_string_buffer(d,len(d)); n=len(d)+len(d)//10+4096; o=C.create_string_buffer(n)
    z.in_=C.cast(i,C.c_void_p); z.ain=len(d); z.out=C.cast(o,C.c_void_p); z.aout=n
    r=L.CompressionNative_Deflate(C.byref(z),4); assert r==1,r
    b=o.raw[:n-z.aout]; L.CompressionNative_DeflateEnd(C.byref(z)); return b
def chunked(d,cuts,level=6):
    """As DeflateStream does: every piece on its own, output taken 8192 bytes at a time."""
    z=Z(); assert L.CompressionNative_DeflateInit2_(C.byref(z),level,8,-15,8,0)==0
    i=C.create_string_buffer(d,len(d)); base=C.addressof(i); o=C.create_string_buffer(8192); out=[]; at=0
    for e in list(cuts)+[None]:
        fl=0
        if e is None: fl=4; z.in_=None; z.ain=0
        else: z.in_=base+at; z.ain=e-at; at=e
        while 1:
            z.out=C.cast(o,C.c_void_p); z.aout=8192; r=L.CompressionNative_Deflate(C.byref(z),fl); g=8192-z.aout; out.append(o.raw[:g])
            if fl==4:
                if r==1: break
            elif g==0 or z.ain==0 and g<8192: break
    L.CompressionNative_DeflateEnd(C.byref(z)); return b"".join(out)
