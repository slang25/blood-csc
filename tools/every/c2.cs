using System; using System.Collections.Generic;
static class X { public static void Foo<T>(this List<T> l) { } public static void Goo<T>(this List<T> l, out T x) { x = default; } public static void Hoo(this string s) { } }
class C
{
    void F(C c) { c.Foo(); c.Goo(out int z); c.Hoo(); 5.Deconstruct(out int a, out int b); c.Deconstruct(out var d, out var e); }
    static void G(int x) { }
    static object Test1(out int x) { x = 1; return null; }
    static void Test2(object y, out int x) { x = 1; }
    static int A() { int x1 = 0; Test1(out int x1); return x1; }
    static int B() { int x1 = 0; Test1(out x1); { int x1 = 2; } return 0; }
    static void D() { int x3 = 0; int x3 = 1; int x4 = 0; var x4 = 1; }
    static void E() { string s = nameof(foo); s = nameof(C.Bar); s = nameof(G); s = nameof(C.F); s = nameof(System.Foo); s = nameof(List<int>.Bar); s = nameof(s.Zip); s = nameof(s.Length); s = nameof(f1.f1); s = nameof(f1); }
    C f1; void H() { new Action(); new Action(G, G); new Action(1); }
}
