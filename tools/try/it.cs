using System;
using System.Runtime.CompilerServices;
class Own : ITuple { int ITuple.Length => 2; object ITuple.this[int i] => i + 10; public string this[int i] => "no"; public int Length => 7; }
struct Two : ITuple { public int Length => 2; public object this[int i] => i * 3; }
class P
{
    static bool A(object o) => o is (int x, string y) && x == y.Length;
    static string B(object o) => o switch { (1, 2) => "12", (1, _) => "1_", (int x, int y, int z) => "xyz" + (x + y + z), (_, _) => "two", ITuple t => "t" + t.Length, null => "null", _ => "other" };
    static int C(ITuple o) { if (o is var (a, b)) return a.GetHashCode() + b.GetHashCode(); return o is (_, _, 3) ? 5 : -1; }
    static string D(Own o) { if (o is (10, var b)) return "own" + b; return "no"; }
    static string E(Two t) { return t is (0, int b) ? "two" + b : "no"; }
    static int F(object o) { switch (o) { case ((1, 2), (var x, 4)): return (int)x; case (string s, (_, _)): return s.Length; case (): return 0; default: return -1; } }
    static bool G<T>(T t) where T : class, ITuple => t is ("a", "b");
    static bool H(object o) => o is not (1, 2);
    static void Main()
    {
        Console.WriteLine(A((3, "abc"))); Console.WriteLine(A("q"));
        foreach (object o in new object[] { (1, 2), (1, 3), (1, 2, 3), ("a", "b"), (1, 2, 3, 4), null, 5, Tuple.Create(1, 2) }) Console.WriteLine(B(o));
        Console.WriteLine(C((1, 2))); Console.WriteLine(C((1, 2, 3))); Console.WriteLine(D(new Own())); Console.WriteLine(E(new Two()));
        Console.WriteLine(F(((1, 2), (3, 4)))); Console.WriteLine(F(("abc", (3, 4)))); Console.WriteLine(F(ValueTuple.Create())); Console.WriteLine(F(1));
        Console.WriteLine(G(Tuple.Create("a", "b"))); Console.WriteLine(H((1, 2)));
    }
}
