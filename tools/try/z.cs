using System;
using System.Collections.Generic;
using System.Text;
public record A0(int X, string Y);
public record B0(int X, string Y, long Z) : A0(X, Y) { public int W { get; set; } = 3; public int F = 4; static int S = 5; int hidden = 6; }
public sealed record C0(int X) : A0(X, "a" + X);
public sealed record D0(string? A, int[] B);
public record struct E0(int A, string B);
public readonly record struct F0(int A, DateTime B) { public int C => A + 1; public readonly int D = 3; }
public record struct G0 { public int A; public int B { get; set; } public int C { get { return B; } } }
public record H0;
public record I0 : H0 { public string S { get; init; } = ""; }
public abstract record J0(int Q) { public abstract int R { get; init; } public sealed override string ToString() => "J"; }
public record K0(int Q, int R) : J0(Q) { public override int GetHashCode() => 1; }
public record L0<T>(T V, List<T> Vs) where T : notnull { public virtual bool Equals(L0<T>? o) => o is not null; public override int GetHashCode() => 2; }
public record L1<T, U>(T V, List<T> Vs, U? N) : L0<T>(V, Vs) where T : notnull where U : struct;
public record M0(int A, int B = 3) { public int A { get; } = A * 2; public void Deconstruct(out int a, out int b) { a = b = 1; } protected virtual bool PrintMembers(StringBuilder b) { b.Append("q"); return true; } }
public record N0(int A) { protected N0(N0 o) { A = o.A + 1; } public N0(string s) : this(s.Length) { } Func<int> F = () => A + 1; }
public record O0(params int[] A) { public event Action? E; public int this[int i] => A[i]; void Fire() => E?.Invoke(); }
public record P0 { public int X; public required string Y { get; init; } public P0() { X = 4; } public object O { get; set; } = null!; private int z; public int Set { set { z = value; } } }
interface IQ { int A { get; } }
public record Q0(int A) : IQ, IComparable<Q0> { int IComparable<Q0>.CompareTo(Q0? o) => A - o!.A; }
class T {
    static A0 M1(A0 a) => a with { X = 3 };
    static B0 M2(B0 a) { var b = a with { X = a.X + 1, Y = "q", W = 4, F = 5 }; return b with { }; }
    static E0 M3(E0 a) => a with { A = 1, B = "x" };
    static bool M4(A0 a, B0 b, E0 e, F0 f) => a == b && a != b && e == default && f != new F0(1, default) && a.Equals(b) && e.Equals((object)f) && b.Equals(a) && f.GetHashCode() == 1;
    static int M5(A0 a, E0 e) { var (x, y) = a; e.Deconstruct(out var p, out var q); (x, _) = e; return x + p + a switch { (1, var z) => z.Length, B0 { Z: 3 } => 4, _ => 5 }; }
    static string M6(E0 e, F0 f, K0 k) => e.ToString() + f + k + $"{e}{k}";
    static L1<int, long> M7(L1<int, long> x) { Func<L1<int, long>> f = () => x with { N = 3 }; return f(); }
    static object M8() { var a = new { A = 1, B = "x", C = 2.0 }; return a with { B = "y" }; }
    static object M9(int q) { var a = new { A = 1, B = "x", C = 2.0 }; return (a with { C = q, A = q + 1 }).A; }
}
class Ev { public event Action? A; public static event EventHandler<int>? B; protected virtual event Func<int>? C; ~Ev() { if (A == null) return; A(); } public void F() { A?.Invoke(); B += (o, i) => { }; C += null; B(null, 1); C -= () => 3; } }
class Ev2<T> : Ev { event Action<T> D; ~Ev2() => Console.WriteLine(D); }
struct Ev3 { public event Action? A; public static event Action? B; }
class Ev4 { public event Action A = () => { }; public event Action? B, C; static Ev4 Q(Action? a) => null!; void F() { this.A += B; Q(A).B -= C; if (A != null && this.B is { } b) b(); lock (this) { C = null; } } event Action D { add { A += value; } remove => B -= value; } }
