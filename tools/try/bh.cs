using System; using System.Runtime.CompilerServices;
unsafe class C { struct S { public long a, b; }
 static int A(int* p, long* q, S* s, char* c, uint u, long l, ulong m) { p[2] = p[1] + p[-1]; q[3u] = q[2L]; s[2] = s[1]; *(p + 2) = 4; *(p - 1) = *(p + 5L); c[7]++; s += 3; s--; c -= 2; return (int)(q - q + 1) + p[u] + p[l] + p[m]; }
 static int B(int* p) { checked { return p[2] + *(p + 3) + *(p + p[0]); } }
}
class T { (int, string) f; (int a, long b)? n; static (int, long) M() => default; int P => 1;
 bool A((int, string) x, (int, string) y) => x == y;
 bool B(int a, int b, long c) => (a, b) == (c, 3);
 bool D() => (P, M()) != (2, (3, 4L));
 bool E() => f == (1, "a") && f != default((int, string));
 bool F() => n == (1, 2) || n != null;
 bool G() { var t = M(); if ((t.Item1, t.Item2) != M()) return true; return M() == M(); }
 bool H((int, (string, DateTime)) x, (byte, (string, DateTime)) y) => x == y;
 bool I(object a, string b) => (a, b) == (null, null);
}
class Q { static void Chk(bool b, [CallerArgumentExpression("b")] string s = null, [CallerArgumentExpression(nameof(b))] string t = "") {}
 static void V(int a, params int[] r) { ArgumentOutOfRangeException.ThrowIfNegative(a); ArgumentNullException.ThrowIfNull(r); Chk(a > 3 && r . Length == 2); Chk ( ( a==1 ) ); Chk(s: "x", b: a /* c */ == 2); }
}
