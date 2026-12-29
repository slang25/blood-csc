using System; using System.Collections.Generic; using System.Diagnostics; using System.ComponentModel;
struct Big { public int A; }
interface I { void M(in Big b); int P(in Big b, string? s = null, int k = 3); T G<T>(in Big b, T t); ref readonly int R(ref readonly Big b); int this[in Big b] { get; set; } }
interface J<T> { T Get(in T t, Dictionary<string?, T> d); event Action E; static abstract int S(in T t); static abstract int Q { get; } }
class A : I, J<int>, J<string> {
    int f; public void M(in Big b) { } public int P(in Big b, string? s, int k) => k; public T G<T>(in Big b, T t) => t; public ref readonly int R(ref readonly Big b) => ref f;
    public int this[in Big b] { get => 1; set { } }
    public int Get(in int t, Dictionary<string?, int> d) => t; public string Get(in string t, Dictionary<string?, string> d) => t; public event Action E = null!;
    public static int S(in int t) => t; public static int S(in string t) => 1; public static int Q => 2;
}
class V : I { int f; public virtual void M(in Big b) { } public virtual int P(in Big b, string? s, int k) => k; public T G<T>(in Big b, T t) => t; public ref readonly int R(ref readonly Big b) => ref f; public virtual int this[in Big b] { get => 1; set { } } }
struct St : I { static int f; public void M(in Big b) { } public int P(in Big b, string? s, int k) => k; public T G<T>(in Big b, T t) => t; public ref readonly int R(ref readonly Big b) => ref f; public int this[in Big b] { get => 1; set { } } }
interface K { int Count { get; } string ToString(); Type GetType(); object? Target { get; } }
class L : List<int>, K { public object? Target => null; }
interface N { void X(); } class N0 { public void X() { } } class N1 : N0, N { } class N2 : N0, N { public new void X() { } } class N3 : N2 { public new void X() { } } class N4 : N3, N { }
class B0 { public static int S(in int t) => t; public static int Q => 1; public int Get(in int t, Dictionary<string?, int> d) => t; public event Action E = null!; } class B1 : B0, J<int> { }
class Gen<T> : J<T> where T : class { public T Get(in T t, Dictionary<string?, T> d) => t; public event Action E = null!; public static int S(in T t) => 1; public static int Q => 1; class Inner : J<List<T>> { public List<T> Get(in List<T> t, Dictionary<string?, List<T>> d) => t; public event Action E = null!; public static int S(in List<T> t) => 1; public static int Q => 1; } }
[EditorBrowsable(EditorBrowsableState.Never)] [DebuggerDisplay("{A}")] record Rc(int A, string B); [EditorBrowsable(EditorBrowsableState.Never)] record struct Rs(int A, int B) { public int C => A; } record struct Rt(int A, int B) { public int A { get => 1; set { } } }
class Use { void F(A a, N4 n, L l, St s) { Big b = default; a.M(b); a.M(in b); n.X(); ((N)n).X(); _ = ((K)l).Count; s.M(b); a.G<int>(b, 1); } }
abstract class Ab { public abstract int this[in Big b] { get; } public abstract event Action E; protected virtual int this[in Big b, int c] => 1; } class Ac : Ab { public override int this[in Big b] => 2; public override event Action E { add { } remove { } } }
class Ex : I { int f; void I.M(in Big b) { } int I.P(in Big b, string? s, int k) => k; T I.G<T>(in Big b, T t) => t; ref readonly int I.R(ref readonly Big b) => ref f; int I.this[in Big b] { get => 1; set { } } }
class Es : J<int> { int J<int>.Get(in int t, Dictionary<string?, int> d) => 1; event Action J<int>.E { add { } remove { } } static int J<int>.S(in int t) => 1; static int J<int>.Q => 1; }
class Sup { protected virtual int P1 { get => 1; set { } } public virtual int P2 { get => 1; set { } } } class Sub : Sup { protected sealed override int P1 { get => 2; } public sealed override int P2 { set { } } }
class Go<T> { class A1<U> { U? u; T? t; } class A2<V> { A1<V>? a; A2<V>? b; V? M(A1<V> q) => default; void N<W>(W w, V v) { Action f = () => { W x = w; Action g = () => { w = x; x = w; }; g(); }; f(); } } }
