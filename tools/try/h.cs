using System;
public struct P { public int X, Y; }
public unsafe class T
{
    static void G(ReadOnlySpan<int> x) { }
    static int A1(int n) { Span<int> a = stackalloc int[n]; return a.Length; }
    static int A2() { Span<byte> a = stackalloc byte[16]; return a[3]; }
    static int A3() { int* p = stackalloc int[3]; p[1] = 4; return *p; }
    static int A4() { var p = stackalloc long[] { 1, 2, 3 }; return (int)p[1]; }
    static int A5(int k) { Span<int> p = stackalloc[] { 1, k, 3, 4, 5, 6, 7 }; return p[1]; }
    static int A6(int k) { Span<int> p = stackalloc int[2] { 1, k }; return p[1]; }
    static int A7(int k) { ReadOnlySpan<char> p = stackalloc char[] { 'a', 'b', 'c' }; return p.Length; }
    static int A8(int k) { Span<byte> p = stackalloc byte[] { 1, 1, 1, 1 }; Span<byte> q = stackalloc byte[] { 1, 2, 3 }; return p.Length + q[k]; }
    static void A9(int k) { G(stackalloc int[k]); G(stackalloc[] { 1, 2, 3 }); }
    static int B1(int k) { Span<char> a = k < 256 ? stackalloc char[k] : new char[k]; return a.Length; }
    static int B2(int k) { Span<P> a = stackalloc P[4]; P* b = stackalloc P[k]; return a.Length + b->X; }
    static int B3(int k) { Span<P> a = stackalloc P[] { new P(), new P { X = k }, default }; return a.Length; }
    static int B4(int k) { return k + F(stackalloc byte[k + 1]); }
    static int F(Span<byte> a) => a.Length;
    static int B5<U>(int k) where U : unmanaged { Span<U> a = stackalloc U[k]; U* b = stackalloc U[2]; return a.Length; }
    static int B6(long k) { Span<int> a = stackalloc int[0]; Span<int> c = stackalloc int[(int)k]; const int N = 8; Span<double> e = stackalloc double[N * 2]; return a.Length; }
    static void B7(decimal m) { Span<decimal> a = stackalloc decimal[] { m, 2, 3 }; Span<short> b = stackalloc short[] { 1, 2, 3, 4 }; F(stackalloc byte[2]); }
}
