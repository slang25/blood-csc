#nullable enable
using System;
using System.Diagnostics.CodeAnalysis;
public class Base
{
    public string? field1;
    public string? field2;
    [MemberNotNull(nameof(field1), nameof(field2))]
    public virtual int Init => throw null!;
    [MemberNotNull(nameof(field1), nameof(field2))]
    public virtual void Init2() => throw null!;
}
public class Derived : Base
{
    public string? field4;
    [MemberNotNull(nameof(field4))]
    public override int Init => throw null!;
    [MemberNotNull(nameof(field4))]
    public override void Init2() => throw null!;
}
public class Derived2 : Base
{
    public override int Init => throw null!;
    public override void Init2() => throw null!;
}
public class C 
{
    void M(Derived d, Derived d2, Derived2 d3, Derived2 d4)
    {
        _ = d.Init; d.field2.ToString(); d.field4.ToString();
        d2.Init2(); d2.field2.ToString(); d2.field4.ToString();
        _ = d3.Init; d3.field2.ToString();
        d4.Init2(); d4.field2.ToString();
    }
    static void F<T>(T a, T b) { }
    static void G(object? x, dynamic y, dynamic? z)
    {
        F2(x, y); F2(z, "");
        F2(y, z);
    }
    static void F2(object x, object y) { }
    static void V(bool b) { }
    static void H(int? x)
    {
        x = 1;
        V(x.HasValue);
        V(x.Value == 1);
        long? y = x;
        V(y.HasValue);
        V(y.Value == 1);
    }
    static void Q<T>(T? t) where T : struct
    {
        if (t.HasValue) { if (t.HasValue) _ = t.Value; else _ = t.Value; }
        else _ = t.Value;
    }
}
public struct S { public static explicit operator K(S s) => throw null!; public static explicit operator S(K s) => throw null!; }
public class K {
    void M(S? s, S t, K? k, A? a) { var x = (K)s; x.ToString(); var y = (K)t; y.ToString(); S? z = (S)k; }
    void N(A? a, B? b) { if ((B)a == b) a.ToString(); B c = (B)a; c.ToString(); }
}
public class A { public static explicit operator B(A? a) => new B(); }
public class B { }
