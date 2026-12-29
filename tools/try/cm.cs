#nullable disable
using System; using System.Collections.Generic; using System.Linq;
class D { public long Id; } interface IL { D Load(int a); }
class OR { public IEnumerable<R> Follow<S, R>(IEnumerable<S> s, Func<S, long> a, Func<S, R> l, Func<long, R> re) => null;  public IEnumerable<R> F1<S, R>(IEnumerable<S> s, Func<S, R> l) => null; public IEnumerable<R> F2<S, R>(IEnumerable<S> s, Func<S, R> l) => null; public IEnumerable<S> F3<S>(IEnumerable<S> s) => null; public IEnumerable<R> F4<R>(R r) => null; }
class U { OR O; IL L; D Get(long a) => null; IEnumerable<D> Ld(IEnumerable<int> n) => null;
 IEnumerable<D> A(IEnumerable<int> n) => O == null ? Ld(n) : O.Follow(n, x => 1, L.Load, Get);
 IEnumerable<D> A1(IEnumerable<D> n) => O == null ? n : O.Follow(n, x => 1, x => x, Get);
 IEnumerable<D> A2(IEnumerable<D> n) => O == null ? n : O.F1(n, x => x);
 IEnumerable<D> A3(IEnumerable<D> n) => O == null ? n : O.F3(n);
 IEnumerable<D> A4(IEnumerable<D> n) => O == null ? n : O.F4(new D());
 IEnumerable<D> A5(IEnumerable<D> n) => O == null ? n : O.F4(Get(1));
 IEnumerable<D> A6(IEnumerable<int> n) => O == null ? Ld(n) : O.F1(n, L.Load);
 IEnumerable<D> A7(IEnumerable<int> n) => O == null ? Ld(n) : O.F1(n, x => Get(x));
}
