#nullable disable
using System.Diagnostics.CodeAnalysis;
class Base1<S> { public S X; }
abstract partial class Flow<S, F> where S : Flow<S, F>.ILocal where F : Flow<S, F>.AL {
 public interface ILocal { S Clone(); }
 public abstract class AL { public S Top; public bool Visited; public AL(S s) { Top = s; } }
 protected S State;
#nullable enable
 bool TryC(object? node, [NotNullWhen(true)] out S? s) { if (node is not null) { VisC(node, out s); return true; } s = default; return false; }
 bool TryD(object? node, [NotNullWhen(true)] out S? s) { s = State; return true; }
 void VisC(object node, out S s) { s = State.Clone(); }
}
abstract partial class Flow<S, F> {
 abstract protected F Get(int x); protected abstract bool Join(ref S a, ref S b); protected abstract F Start(F f);
 protected virtual bool End(F a, F b, ref S s) => false;
 void M() { var fs = Get(1); var saved = Start(fs); var at = this.State; if (Rec(saved, fs, ref at) && fs.Visited) { fs.Visited = false; } at.Clone(); }
 bool Rec(F saved, F cur, ref S at) { bool any = End(saved, cur, ref at); any |= Join(ref cur.Top, ref at); return any; }
}
#nullable disable
partial class P1<T, U, V, W, X> where T : class where U : Base1<U> where V : T where W : notnull where X : Base1<X> {
#nullable enable
 void M1(T t, U u, V v, W w) { t.ToString(); u.ToString(); v.ToString(); w.ToString(); }
 T? R1() => default; U R2() => default; V R3() => default; W R4() => default;
 class In<A> where A : X { void M(A a) { a.ToString(); } A R() => default; }
}
partial class P1<T, U, V, W, X> { void M2(T t, U u, V v, W w, X x) { t.ToString(); u.ToString(); v.ToString(); w.ToString(); x.X.ToString(); } }
partial class P2<T, U> where T : class? where U : T { void M(T t, U u) { t.ToString(); u.ToString(); } }
partial class P2<T, U> { void M1(T t, U u) { t.ToString(); u.ToString(); } }
partial class P3<T, U> { void M(T t, U u) { t.ToString(); u.ToString(); } }
partial class P3<T, U> where T : class? where U : T { void M1(T t, U u) { t.ToString(); u.ToString(); } }
