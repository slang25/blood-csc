using System; using System.Numerics;
interface IS<T> where T : IS<T> { static abstract T Make(int i); static abstract int P { get; set; } static virtual int V() => 1; static abstract T operator +(T a, T b); static abstract event Action E; static abstract explicit operator int(T a); }
struct A : IS<A> { public static A Make(int i) => default; public static int P { get; set; } public static A operator +(A a, A b) => a; public static event Action? E; public static explicit operator int(A a) => 0; }
class B : IS<B> { public static B Make(int i) => null!; static int IS<B>.P { get; set; } public static B operator +(B a, B b) => a; static event Action IS<B>.E { add { } remove { } } public static int V() => 2; static explicit IS<B>.operator int(B a) => 0; }
class C : B { }
struct N : IAdditionOperators<N, N, N>, IAdditiveIdentity<N, N>, IMinMaxValue<N>, IComparisonOperators<N, N, bool>, IParsable<N>, IEquatable<N> {
  public static N operator +(N a, N b) => a; public static N operator checked +(N a, N b) => a; public static N AdditiveIdentity => default; public static N MaxValue => default; public static N MinValue => default;
  public static bool operator <(N a, N b) => true; public static bool operator >(N a, N b) => true; public static bool operator <=(N a, N b) => true; public static bool operator >=(N a, N b) => true;
  public static bool operator ==(N a, N b) => true; public static bool operator !=(N a, N b) => true; public override bool Equals(object? o) => false; public bool Equals(N n) => false; public override int GetHashCode() => 0;
  public static N Parse(string s, IFormatProvider? p) => default; public static bool TryParse(string? s, IFormatProvider? p, out N r) { r = default; return true; }
}
struct W { public static W operator checked +(W a, W b) => a; public static W operator +(W a, W b) => b; public static W operator checked -(W a) => a; public static W operator -(W a) => a; public static W operator checked ++(W a) => a; public static W operator ++(W a) => a;
  public static explicit operator checked int(W a) => 1; public static explicit operator int(W a) => 2; public static W operator >>(W a, int b) => a; public static W operator >>>(W a, int b) => a; public static W operator <<(W a, int b) => a;
  void T(W a, W? n) { var x = checked(a + a); x = a + a; x = checked(-a); x = -a; checked { x++; ++x; int i = (int)x; var m = n + a; x += a; x = a >> 1; } x++; int j = (int)a; x >>= 2; x >>>= 3; } }
class V { public void operator +=(V a) { } public void operator checked +=(V a) { } public void operator ++() { } public void operator >>=(int i) { } public void operator >>>=(int i) { } }
