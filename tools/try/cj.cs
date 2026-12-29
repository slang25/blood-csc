using System; using System.Threading; using System.Threading.Tasks;
class Ctx { public CancellationToken T; } class H<Q> where Q : class {
  static class P { public static R E<R>(Func<Ctx, R> f, Ctx c) => f(c); public static R E<R>(Func<R> f) => f(); public static ValueTask<R> A<R>(Func<Ctx, ValueTask<R>> f, Ctx c) => f(c); }
  public Q M(Q q, Ctx? c) { Q r; r = c != null ? P.E(_ => G(), c) : P.E(G); return r; Q G() { return q; } }
  public Q M2(Q q, Ctx c) { return P.E(_ => G(), c); Q G() { return q; } }
  public Q M3(Q q, Ctx c) { return P.E(_ => q, c); }
  public async Task<Q> M4(Q q, Ctx c) { return await P.A(x => G(x.T), c); async ValueTask<Q> G(CancellationToken t) { await Task.Yield(); return q; } }
}
interface I { event Action<Ctx> E; event Func<Ctx, Task> F; } interface J : I { bool B { get; } } 
class K { Task Z(Ctx c, Ctx d) => null!; void A(object o, Ctx d) { if (o is J { B: true } z) { z.F += r => Z(r, d); return; } if (o is I y) { y.E += r => _ = Z(r, d); } } 
  void B(I y, Ctx d) { y.E += r => _ = Z(r, d); y.F += r => Z(r, d); } event Action<Ctx> E = null!; void C(Ctx d) { E += r => _ = Z(r, d); } }
interface IR { } class PT<T> { public R E<R>(Func<Ctx, R> f, Ctx c) where R : T => f(c); public R E<R>(Func<R> f) where R : T => f(); public T X<S>(Func<Ctx, S, T> f, S s) => default!; }
class H2<Q> where Q : class, IR { Ctx? C { get; set; } PT<Q> p = new();
  public Q M(Q q) { Q r; r = C != null ? p.E(_ => G(), C) : p.E(G); r = p.X((_, y) => G(), 1); r = p.X((_, y) => y, q); return r; Q G() { return q; } }
}
