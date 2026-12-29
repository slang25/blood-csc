using System;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Linq;
using System.Diagnostics;

public enum Shade : ushort { Red, Green, Blue }
public struct Wrap { public string S; public Wrap(string s) { S = s; } public static implicit operator Wrap(string s) => new Wrap(s); public static implicit operator Wrap(Uri u) => new Wrap("u"); public static explicit operator Wrap(int i) => new Wrap("i"); }
public class Node { public Node Next; public List<int> Items; public ImmutableArray<int>? Maybe; [Conditional("NEVER")] public void Omitted() { } public string Kind() => "k"; }
public static class Ext
{
    public static bool Holds(this Node n, int i) => n.Items.Contains(i);
    public static bool HoldsAll(this Node n, IEnumerable<int> all) => all.All(n.Holds);
    public static int Twice(this string s, int i) => s.Length * i;
    public static IEnumerable<int> Many(this string s, int[] a) => a.Select(s.Twice);
    public static Func<int, int> F(this string s) { Func<int, int> f = s.Twice; return f; }
}
public class T
{
    string A(Shade s, Node n) => "x" + s + n.Kind() + (s + 1) + "y";
    string A1(Shade s, string t) => s + t;
    string A2(Shade s, string t) => t + s;
    Shade A3(Shade s, ushort t) => s + t;
    void B(Node n) { n?.Omitted(); n.Next?.Next?.Omitted(); Console.WriteLine(1); }
    void B1(Node n) { if (n != null) n?.Omitted(); }
    Wrap C(bool c, Wrap w, string s) { var x = c ? w : s; return x; }
    Wrap C1(bool c, Wrap w, string s) { var x = c ? s : w; return x; }
    Wrap D(string s, Wrap w) => s ?? w;
    Wrap D1(string s, Uri u) => s ?? (Wrap)u;
    Wrap D2(Node n, Wrap w) => n?.Kind() ?? w;
    Wrap D3(int i, string s, Uri u) => i switch { 1 => s, 2 => new Wrap("z"), _ => s ?? (Wrap)u };
    bool E((Func<int, int, bool> predicate, int arg) a, int b) => a.predicate(a.arg, b);
    int E1((Func<int> a, Action b) t) { t.b(); return t.a(); }
    int F(int[,] a) { int r = 0; foreach (var x in a) { if (x == 3) continue; if (x == 9) break; r += x; } return r; }
    long F1(int[,,] a) { long r = 0; foreach (long x in a) r += x; return r; }
    string F2(string[,] a) { foreach (var s in a) { if (s != null) return s; } return null; }
    int F3((int, int)[,] a) { int r = 0; foreach (var (x, y) in a) r += x * y; return r; }
    void F4(int[,] a, List<Action> l) { foreach (var x in a) l.Add(() => Console.WriteLine(x)); }
    int G(ImmutableArray<int>? a) { int r = 0; foreach (var x in a) r += x; return r; }
    int G1(Node n) { int r = 0; if (n.Maybe != null) foreach (var x in n.Maybe) r += x; return r; }
    string H(float f) => f switch { float.NaN => "n", float.NegativeInfinity => "-", float.PositiveInfinity => "+", var x => x.ToString() };
    string H1(double f) => f switch { double.NaN => "n", 1 => "1", 2.5 => "2", 0 => "0", _ => "x" };
    string H2(double f) => f switch { < 0 => "n", 0 => "0", < 1.5 => "a", >= 1.5 and < 10 => "b", _ => "x" };
    string H3(float f) => f switch { > 0 and < 1 => "a", >= 1 => "b", <= 0 => "c", _ => "nan" };
    bool H4(double d) => d is double.NaN or > 3 and < 4;
    bool H5(double d) => d is not (1 or 2);
    string H6(decimal f) => f switch { 1 => "n", 2.5m => "-", 1.50m => "+", _ => "x" };
    string H7(decimal f) => f switch { 5 => "n", 2.5m => "-", -1.50m => "+", 7 => "7", 1000000000000 => "big", 3 => "3", 0.001m => "small", _ => "x" };
    bool H8(decimal f) => f is 1.5m;
    string H9(nint f) => f switch { 1 => "n", 2 => "-", 3 => "+", 4 => "7", 5 => "big", 7 => "3", _ => "x" };
    string H10(nuint f) => f switch { 1 => "n", 2 => "-", 3 => "+", 4 => "7", 5 => "big", 7 => "3", _ => "x" };
    string H11(nint f) => f switch { < 1 => "n", 1 => "1", > 5 => "-", _ => "x" };
    bool H12(nint f) => f is 1;
    int H13(double d) { switch (d) { case 1.0: return 1; case double.NaN: return 2; case 3: return 3; case 5: return 4; default: return 5; } }
    decimal I() => 1.10m + 2.2m;
    decimal I1() => decimal.MaxValue - 1m;
    decimal I2() => 1m / 3m;
    decimal I3() => 2m / 3m * 3m;
    decimal I4() => 10m / 4m;
    decimal I5() => 1.00m * 2.50m;
    decimal I6() => 7.5m % 2m;
    decimal I7() => -1m + 1m;
    bool I8() => 1.0m == 1m && 2m < 3.5m && -2m < 1m;
    bool I9(decimal v) => (long.MinValue - 1M) < v && v < (ulong.MaxValue + 1M);
    decimal I10() => (decimal)1.5 + (decimal)0.1f;
    int I11() => (int)3.99m;
    decimal I12() => 1.00m / 8m;
    decimal I13() => 100m / 0.03m;
    double I14() => 7.5 % 2 + 1.5f % 1f;
    const decimal K = 0.1m * 3; decimal I15() => K;
    decimal I16() => 79228162514264337593543950335m * 0.5m;
    decimal I17() => (decimal)123456789012345678.0;
    decimal I18() => (decimal)1e-10;
}
