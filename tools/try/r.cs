using System; using System.Collections.Generic;
class C {
  int[] f; List<int> l; string s;
  int A() => f[^1];
  int B(int i) => l[^i];
  char D(int i) => s[^(i+1)];
  string E(int i, int j) => s[i..j];
  string F(int i) => s[i..];
  string G(int i) => s[..^i];
  string H(int i) => s[^i..^1];
  string I() => s[1..^1];
  string J() => s[1..3];
  ReadOnlySpan<char> K(ReadOnlySpan<char> x, int i) => x[i..^i];
  Span<int> L(Span<int> x, Index i) => x[i..];
  Span<int> M(Span<int> x, Index i, Index j) => x[i..j];
  void N(int i) { l[^i] = 5; f[^2] = 6; l[^1] += 3; f[^1]++; }
  Range O(int i) => i..;
  Range P(int i) => ..i;
  Range Q(int i, int j) => i..j;
  Range R() => ..;
  Range S(Index i) => i..^2;
  Index T(int i) => ^i;
  int U(Index i) => f[i] + l[i];
  (int, string) V() { var (a, b) = (1, "x"); (a, b) = (a + 1, b + "y"); return (a, b); }
  void W(ref int q, (int a, (long b, string c)) t) { long z; (q, (z, s)) = t; (l[0], f[q]) = (f[q], l[0]); }
  int X(Dictionary<string,int> m) { int r = 0; foreach (var (k, v) in m) r += v + k.Length; return r; }
  int Y(int a, int b) { (a, b) = (b, a); return a - b; }
  (int, int) Z(int a, int b) => (a, b) = (b, a);
  void AA(bool c, int a, int b) { long x; int y; (x, y) = c ? (a, b) : (b, a); s = x + "" + y; }
}
