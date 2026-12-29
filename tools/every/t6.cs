#nullable enable
using System.Collections.Generic;
public interface I<T> where T : class? { public static T operator +(I<T> x, I<T> y) => throw null!; }
class A<T> { }
class B<T> : A<T> { }
class B2 { public static implicit operator B2(A<object> a) => throw null!; }
class B3<T> { public static implicit operator A<T>(B3<T> b) => throw null!; }
class Pair<T, U> { }
static class E
{
    internal static void Deconstruct(this Pair<object?, object>? p, out object x, out object? y) => throw null!;
    public static void F1A(this (string?, string?)? t) { }
    public static void F2A(this (I<object>, I<object>) t) { }
    public static void F2B(this (I<object?>, I<object?>) t) { }
    public static void F3A(this A<object> t) { }
}
class C {
    static void Main(I<object> x, I<object?> y) { var z = x + y; z = y + x; }
    static void M(B<object>? x, B<object?> y) { var c = new List<A<object>> { x, y, }; 
       y.F3A(); }
    static void M(string x, string? y) { var c = new List<(string, string?)> { (x, x), (x, y), (y, x), (y, y), }; }
    static void F(B2 b) { }
    static void F(A<object> b) { }
    static void F(Pair<object, object?>? p, A<object?> a, B3<object?> b3)
    {
        (object? x, object? y) = p;
        F(a);
        B2 q = a;
        F(b3); 
        A<object> r = b3;
    }
    static void F1((string, string)? t1) { t1.F1A(); }
    static void F2(I<object> x, I<object?> y) { (x, y).F2A(); (x, y).F2B(); }
    static void M(object[] a, bool b) { _ = ref a[0]; }
}
