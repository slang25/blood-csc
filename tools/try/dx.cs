using System; using System.Collections.Generic; using System.Linq;
interface I { private static object T1() => new object(); static object T2() { T1(); return T1().ToString(); } static int P { get => 3; } static event Action E { add { } remove { } } }
class P1 { public int X, Y; } class P2 : P1 { } struct S { public int A; }
class G<A, B> { public A a; public B b; public void Deconstruct(out A x) { x = a; } }
static class Ex {
  public static void Deconstruct(this P1 p, out int x, out int y) { x = p.X; y = p.Y; }
  public static void Deconstruct(this S p, out int x, out string y) { x = p.A; y = null; }
  public static void Deconstruct<A, B>(this G<A, B> g, out A x, out B y) { x = g.a; y = g.b; }
  public static void Deconstruct<T>(this IEnumerable<T> s, out T first, out List<T> rest) { first = s.First(); rest = null; }
  public static void Deconstruct(this in DateTime d, out int year, out int month, out int day) { year = d.Year; month = 1; day = 2; }
}
class C {
  static int M(P1 p, P2 q, S s, G<string, int?> g, int[] a, DateTime t, Tuple<int, string> u, KeyValuePair<int, string> k) {
    var (x, y) = p; (int x2, long y2) = q; var (_, n) = s; (var f, var h) = g; var (i, (j, r)) = a; var (y3, m3, d3) = t; (x, y) = q; var (u1, u2) = u; var (k1, k2) = k;
    foreach (var (o, w) in new[] { g }) { Func<string> l = () => o; Console.WriteLine(l() + w); }
    Func<object> c = () => (f, h, r, u2);
    return x + y + x2 + (int)y2 + i + j + y3 + m3 + d3 + u1 + k1 + n.Length;
  }
  static bool Pat(object o, P2 q, S s, G<string, int> g, DateTime t) => o is P1 (1, var z) && z > 2 || q is (3, 4) || s is (1, "a") || g is ("x", > 3) or (null, 2) || t is (2000, _, 4);
  static int Sw(G<string, int> g) => g switch { ("a", 1) => 1, ("a", 2) => 2, (null, _) => 3, _ => 4 };
  static bool Const(object o) => o is IEnumerable<int> (1, _);
  static Func<I2> Tester(int a) => a > 0 ? (() => new A1()) : a == -1 ? (Func<I2>)(() => new B1()) : (() => new C1());
}
interface I2 { } class A1 : I2 { } class B1 : I2 { } class C1 : I2 { }
