/// <summary>C</summary>
/// <param name="a">none here</param>
/// <typeparam name="T">t</typeparam><typeparam name="T">t</typeparam>
/// <typeparam name="V">none</typeparam>
public class C<T, U>
{
    /// <summary>M <paramref name="zz"/> <paramref name="a"/> <typeparamref name="U"/> <typeparamref name="Q"/></summary>
    /// <param name="a">a</param>
    /// <param name='a'>again</param>
    /// <param name="c">none</param>
    public void M(int a, string b) { /// in a body
    }
    /// <param name="value">v</param>
    public int P { get; set; }
    /// <param name="value">v</param>
    public int Q => 1;
    public int R; /// <summary>for what comes next</summary>
    protected int S;
    protected internal void W() { }
    /// <summary>lost</summary>
    // between
    /// <summary>kept</summary>
    ~C() { }
    internal class I { public int X; }
    public class J { public int X; public J(int a) { } public int this[int a] => a; public event System.Action Y { add { } remove { } } }
#pragma warning disable 1591
    public int Quiet;
#pragma warning restore 1591
    public static C<T, U> operator +(C<T, U> a, int b) => a;
}
public enum E { A }
public record D(int A);
/// <param name="B">b</param>
public record F(int A, int B);
