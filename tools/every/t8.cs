#nullable enable
using System;
using System.Threading;
using System.Diagnostics.CodeAnalysis;
interface I { }
class A : I { }
class B : I { }
class C
{
    static void M(I i, A a, B? b, bool c) { M1(i, c ? a : b).ToString(); M1(i, c switch { true => a, false => b }).ToString(); }
    static T M1<T>(T t1, T t2) => t1;
    static void F<T>(T x, T? y) where T : class
    {
        new { y, x }.x.ToString();
        new { y, x }.y.ToString(); // 2
    }
    static void F2(string x, string? y)
    {
        new { x, y }.x.ToString();
        new { y, x }.x.ToString();
        new { y, x }.y.ToString(); // 2
        new { x = y, y = x }.x.ToString(); // 4
        new { x = y, y = x }.y.ToString();
    }
    static void G(string s, object o) {
        var e = new[] { new object(), (string)null! };
        e[0].ToString();
        var f = new[] { (object)null!, s };
        f[0].ToString();
    }
    static void F1(object? x1) { void f1() { x1.ToString(); } }
    static void F3(object? x3)
    {
        object? y3 = x3;
        void f3() { y3.ToString(); }
        if (y3 == null) return;
        void g3() { y3.ToString(); }
    }
    void M1(object? x) {
        _ = (x != null ? true : false) ? x.ToString() : x.ToString(); // 1
    }
    public static T Is<T>([NotNullWhen(false)] string? s, T t) => throw null!;
    void M5(string? s) { if (Is(s, true)) { s.ToString(); } else { s.ToString(); } }
    public int this[int x, [NotNull] string? s] => throw null!;
    public bool this[[NotNullWhen(false)] string? s, int x] => throw null!;
    void M6(string? s, string? t) { _ = this[42, s]; s.ToString(); if (this[t, 1]) { t.ToString(); } else t.ToString(); }
    static void M(object[] a, bool b) { _ = ref a[0]; }
    void M7() { string? f = null; ref string r = ref f; }
}
public class D
{
    public string field1;
    public string? field2;
    public D()
    {
        init();
        field1.ToString();
        field2.ToString();
        [MemberNotNull(nameof(field1), nameof(field2))]
        void init() => throw null!;
    }
    public string? field3;
    void M() {
        if (init()) field3.ToString(); else field3.ToString();
        [MemberNotNullWhen(false, nameof(field3))]
        bool init() => throw null!;
    }
}
class P
{
    public P(bool ignored) { Prop = "a"; }
    public P() : this(false) { Prop.ToString(); }
    public string Prop { get => field!; }
}
