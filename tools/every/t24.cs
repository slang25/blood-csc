#nullable enable
using System; using System.Collections.Generic; using System.Linq;
record A; record B<T> : A; record C : B<int>; record D(string? S) : IComparable<D> { public int CompareTo(D? o) => 0; } sealed record E<T>(T V); record struct R1(int X); record G : B<string?>;
class P { static void F<T>(IEquatable<T> t) { }
 static void M() { F<A>(new C()); F<B<int>>(new C()); F<C>(new C()); F<D>(new D("")); F<D?>(new D("")); F<E<string>>(new E<string>("")); F<E<string?>>(new E<string>("")); F<R1>(new R1(1)); F<B<string?>>(new G()); F<B<string>>(new G()); F(new E<int>(1)); IEquatable<D?> q = new D(""); IEquatable<D> q2 = new D(""); }
 static V Go<K, V>(Dictionary<K, V> d, K k, Func<K, V> f) where K : notnull => throw null!;
 static V Go2<V>(List<V> d, V k) => throw null!; static V Go3<V>(IEnumerable<V> d, V k) => throw null!; static V Go4<V>(IEnumerable<V> d, Func<V> k) => throw null!;
 static void N(bool b) { var m = new Dictionary<string, string>(); Go(m, "", _ => default); Go(m, "", _ => null); Go(m, "", _ => b ? null : ""); Go(m, "", _ => { if (b) return null; return ""; }); Go(m, null, _ => ""); var l = new List<string>(); Go2(l, null); Go2(l, default); Go3(l, null); Go4(l, () => null); Go4(l, () => default); Go4(l, () => b ? null : "").ToString(); }
}
