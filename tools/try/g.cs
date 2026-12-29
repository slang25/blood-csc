using System;
using System.Collections.Generic;
using System.Linq;
using X.Inner;
namespace X.Inner
{
    public static class More
    {
        extension(string s)
        {
            public bool IsLong => s.Length > 10;
            public string Twice() => s + s;
            public string With(int n, string t = "z") { Func<int, string> f = k => s + k + t; return f(n); }
            public static string Nothing => "";
            public static string Join2(string a, string b) => a + b;
            public int Total { get { int r = 0; foreach (var c in s) r += c; return r; } }
        }
        extension<T>(List<T> list)
        {
            public T Head { get => list[0]; set => list[0] = value; }
            public T Pick(int i) => list[i];
            public U To<U>(Func<T, U> f) => f(list[0]);
            public static List<T> Of(T a, T b) => new List<T> { a, b };
            public static int Size => typeof(T).Name.Length;
        }
        extension(ref int x) { public void Bump() { x++; } }
        extension(Math) { public static int Cube(int a) => a * a * a; public static double Tau2 => 2 * Math.Tau; }
        extension<T>(IEnumerable<T> e) where T : class { public bool None => !e.Any(); }
    }
}
public class T
{
    static bool A1(string a) => a.IsLong;
    static string A2(string a) => a.Twice().Twice() + a.With(3) + a.With(4, "q");
    static string A3() => string.Nothing + string.Join2("a", "b");
    static int A4(string a) => a.Total + (a?.Total ?? 0);
    static int B1(List<int> a) => a.Head;
    static void B2(List<int> a) { a.Head = 5; a.Head += 2; a.Head++; }
    static int B3(List<int> a) => a.Pick(2);
    static string B4(List<int> a) => a.To(x => x.ToString());
    static List<string> B5(string s) => List<string>.Of(s, "b");
    static int B6() => List<int>.Size;
    static int C1(int a) { a.Bump(); return a; }
    static int C2(int a) => Math.Cube(a);
    static double C3() => Math.Tau2;
    static bool D1(string[] a) => a.None;
    static bool D2(List<string> a) => a.None && More.get_IsLong("x");
    static Func<string> D3(string a) => () => a.IsLong ? a.Twice() : string.Nothing;
    static Func<string> D4(string a) => a.Twice;
    static bool E1(string a) => a is { IsLong: true };
}
