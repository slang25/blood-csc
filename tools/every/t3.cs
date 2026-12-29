#nullable enable
using System;
[assembly: System.Reflection.AssemblyTitle(null)]
[A(null, null, P = null, F = null)]
public class A : Attribute
{
    public A(object[] a, int[] b) { }
    public object[] P { get; set; } = null!;
    public int[] F = null!;
    [A(new object[] { new string[] { null } }, new int[0])] void M<T>(T t = default) { }
}
