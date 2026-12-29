using System; using System.Threading.Tasks; using System.Collections.Generic;
struct OB { public static bool operator true(OB a) => true; public static bool operator false(OB a) => false; }
struct IB { public static implicit operator bool(IB a) => true; }
class E1 { public static OB operator ==(E1 a, E1 b) => default; public static OB operator !=(E1 a, E1 b) => default; public override bool Equals(object o) => false; public override int GetHashCode() => 0; }
class E2 { public static IB operator ==(E2 a, E2 b) => default; public static IB operator !=(E2 a, E2 b) => default; public override bool Equals(object o) => false; public override int GetHashCode() => 0; }
struct V { public int v; public static implicit operator V(int x) => new V { v = x }; public static implicit operator int(V x) => x.v; public static bool operator ==(V a, V b) => a.v == b.v; public static bool operator !=(V a, V b) => a.v != b.v; public override bool Equals(object o) => false; public override int GetHashCode() => 0; }
class U { static int F() => 1; static (int, int)? N() => null; static (int, (int, string)?) K() => default; static V W() => default; int f;
 bool A(E1 a, E1 b, E2 c, E2 d) => (a, c) == (b, d);
 bool B(E1 a, E1 b, E2 c, E2 d) => (a, c) != (b, d);
 bool C(V a, V b, int c) => (a, c) == (b, a) && (a, 1) != (c, W());
 bool D((int, int)? x, (int, int)? y) => x == y;
 bool E((int, int)? x, (long, int)? y) => x != y;
 bool G((int, int)? x) => x == (F(), F()) || (1, F()) == x;
 bool H() => N() == N();
 bool I((int, int)? x) => x == null || null != x;
 bool J() => K() == (1, (2, "a")) || K() != K();
 bool L(int? a, int? b) => (a, b) == (b, 1) && (a, null) == (null, b);
 bool M((int, int) x) => x == default || default != x;
 bool O(int a, int b) { if ((a, b) == (0, 0)) return true; while ((a++, b--) != (3, f)) { } return (a > 3 ? (1, 2) : (2, 1)) == (b, a); }
 bool P(DayOfWeek a, decimal b, double c, string s) => (a, b, c, s) == (DayOfWeek.Friday, 1.5m, 2, "x");
 bool Q((V, int) x, (int, V) y) => x == y;
 bool R((int, int) x) => ((short, short))x == (1, 2) && ((long, long))x == ((byte)1, F());
 bool S((int a, (int b, int c) d) x) { Func<bool> g = () => x == (1, (f, 3)); return g() && x.d == (x.a, x.a) && (x.d, 1) == ((1, 2), x.a); }
 async Task<bool> T(Task<int> t) => (await t, 1) == (2, await t);
 bool X<TT>(TT a, TT b) where TT : class => (a, 1) == (b, 1);
 bool Y(Action a, Type t) => (a, t) == (null, typeof(int)) || (a, 1) == (U.Z, 1);
 static void Z() {}
 bool AA(object o, IntPtr p) => (o, p) != ("s", IntPtr.Zero);
 IEnumerable<bool> AB(int[] a) { for (int i = 0; i < a.Length; i++) yield return (a[i], i) == (i, a[0]); }
 bool AC((int, int)? x) => x == ((int, int)?)(1, 2) || new (int, int)?((1, 2)) == x;
 bool AD((byte, byte)? x, (int, int) y) => x == y || y != x;
}
class U2 { static (V, int) K() => default; static (V, V)? KN() => default;
 (V, V) A((V, int) x) => x; (int, V)? B((V, V)? x) => x; (int, (V, long)) C((V, (int, int)) x) => x; (V, V) D((int, int)? x) => ((V, V))x;
 bool E() => ((V, V))K() == K() && KN() == K(); void F() { (int a, V b) = K(); (V, V) z = K(); System.Console.WriteLine(z.Item1.v + a + b.v); }
 bool G((int, int)? x, (V, V)? y) => x == y; bool H(((int, V), int) x, ((V, int), V) y) => x != y && y == x;
}
class U3 { static (int, int) K() => default;
 bool A((int, int)? x, (int, int) y) => ((long, long))y == (1, 2) && ((long, long))K() == ((long, long))y;
 bool B((int, int)? x) => new (int, int)?(K()) == x;
}
