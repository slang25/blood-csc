#nullable enable
using System; using System.Collections.Generic; using System.Linq;
abstract class A1<T> { public abstract IEnumerable<T> J(T r); public abstract T K(T r); public abstract IEnumerable<T> P { get; } }
abstract class A2<Q, T> : A1<T> where Q : class {
 object a(T r) => r;
 object b(T r) => K(r);
 object c(T r) { foreach (var item in J(r)) { return item; } return ""; }
 object d(T r) { foreach (var item in P) { return item; } return ""; }
 object e(IEnumerable<T> r) { foreach (var item in r) { return item; } return ""; }
 object f(IEnumerable<T> r) { var z = J(r.First()); foreach (var item in z) { return item; } return ""; }
 object g(T r) { var z = J(r).First(); return z; }
 object h(IEnumerable<T> r) { foreach (T item in r) { return item; } return ""; }
}
abstract class A3<Q, T> where Q : class {
 object e(IEnumerable<T> r) { foreach (var item in r) { return item; } return ""; }
 object a(T r) => r;
 object e2(List<T> r) { foreach (var item in r) { return item; } return ""; }
 object e3(T[] r) { foreach (var item in r) { return item; } return ""; }
 object e4(IEnumerator<T> r) { return r.Current; }
 object e5(List<T>.Enumerator r) { return r.Current; }
}
