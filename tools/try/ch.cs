#nullable enable
using System; using System.Collections.Generic; using System.Threading.Tasks;
class U {
  string a = "", b = ""; static void V(ReadOnlySpan<char> s) { }
  void A(ReadOnlySpan<char> w) { var p = w[..^a.Length]; var q = p[..^b.Length]; V(p); V(q); }
  void B(ReadOnlySpan<char> w) { ReadOnlySpan<char> p = w[..^a.Length]; var q = p[..^b.Length]; V(p); V(q); }
  void C(ReadOnlySpan<char> w) { var p = w[..^a.Length]; var q = w[..^b.Length]; V(p); V(q); }
  void D(ReadOnlySpan<string> w) { var p = w[..^a.Length]; var q = p[..^b.Length]; V(p[0]); V(q[0]); }
  void D2(ReadOnlySpan<string?> w, ReadOnlySpan<string> x) { var p = w[..^a.Length]; var q = x[..^b.Length]; V(p[0]); V(q[0]); }
  (string?, bool) T(int i) => default; (string? e, bool b) T1(int i) => default; (string, bool) T2(int i) => default; (string f, bool b) T3(int i) => default; (E?, bool) T4<E>(E e) => default; (dynamic, bool) T5(int i) => default; (object, bool) T6(int i) => default;
  void E(string? s, bool k) { (s, k) = T(1); V(s); (s, k) = T1(1); V(s); (s, k) = T2(1); V(s); (s, k) = T3(1); V(s); (s, k) = T4("a"); V(s); }
  void F(string? s, bool k) { (s, k) = T(1); V(s); (s, k) = T2(1); V(s); (s, k) = T4<string>("a"); V(s); (s, k) = T4<string?>("a"); V(s); }
  void G(string? s, bool k) { (s, k) = T1(1); V(s); (s, k) = T3(1); V(s);  (s, k) = T1(1); V(s); }
  void H(object s, bool k) { (s, k) = T5(1); V(s.ToString()); (s, k) = T6(1); V(s.ToString()); }
  void I(List<string?> x, List<string> y) { foreach (var i in x) V(i); foreach (var i in y) V(i); }
  void J(List<(int a, int b)> x, List<(int, int)> y) { foreach (var i in x) Console.Write(i.a); foreach (var i in y) Console.Write(i.Item1); }
}
