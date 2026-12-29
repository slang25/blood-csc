using System;
unsafe class C { byte[] f; int[,] m; int x; struct P { public int a; public ref readonly int GetPinnableReference() => throw null; }
 int A(byte[] a, string s, Span<int> q, ReadOnlySpan<byte> r) { fixed (byte* p = a) fixed (char* c = s) fixed (int* k = q) fixed (byte* z = r) return p[0] + c[1] + k[2] + z[3]; }
 int B() { fixed (byte* p = f, q = &f[3]) { return *p + *q; } }
 void E() { fixed (void* p = f) { Use(p); } fixed (int* z = &x) Use(z); fixed (int* w = &m[1, 2]) Use(w); }
 static void Use(void* p) { }
 void G() { while (true) { fixed (byte* p = f) { if (*p == 3) break; Use(p); } } Use(null); }
 void H() { try { fixed (byte* p = f) { Use(p); } } catch { fixed (byte* p = f) { Use(p); } } finally { fixed (byte* p = f) { Use(p); } } }
 void I(P p, string t) { fixed (int* a = p) { Action b = () => Use(null); b(); Use(a); } fixed (char* c = "abc") Use(c); fixed (char* c = t + t) Use(c); }
 void J() { foreach (var b in f) fixed (byte* p = f) Use(p); lock (this) fixed (byte* p = f) Use(p); Action z = () => { fixed (byte* p = f) Use(p); }; z(); }
 void K(int** pp) { int*[] arr = null; fixed (int** p = arr) Use(p); fixed (int* p = new int[3]) { p[2] = 3; } }
}
