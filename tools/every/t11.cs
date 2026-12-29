#nullable enable
using System.Diagnostics.CodeAnalysis;
public class Base
{
    public string? field1;
    public string? field2;
    [MemberNotNull(nameof(field1), nameof(field2))]
    public virtual void Init2() => throw null!;
    [MemberNotNull(nameof(field2))]
    public virtual void Init3() => throw null!;
    [MemberNotNull("field2")]
    public virtual void Init4() => throw null!;
}
public class Derived : Base
{
    public string? field4;
    [MemberNotNull(nameof(field4))]
    public override void Init2() => throw null!;
    [MemberNotNull(nameof(field4))]
    public override void Init3() => throw null!;
    [MemberNotNull(nameof(field4))]
    public override void Init4() => throw null!;
}
public class C 
{
    void M(Derived a, Derived b, Derived c, Base e)
    {
        a.Init2(); a.field2.ToString();
        b.Init3(); b.field2.ToString();
        c.Init4(); c.field2.ToString();
        e.Init3(); e.field2.ToString();
    }
}
