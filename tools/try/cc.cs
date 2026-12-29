using System; using System.Threading.Tasks;
struct Out<T> { public T R; public Exception E; public Out<T> With(int c) => this; public T Value { get; set; } }
struct Info<T> { public Out<T>? Outcome { get; } }
class Req { public Action<int> Delivery { get; set; } public string S; }
class U<T> {
  Task<Info<T>> Load() => null; Task Done() => null; object Context;
  async Task<Out<T>> A(int c) { await Done(); var l = await Load(); if (l.Outcome is Out<T> outcome) return outcome.With(c); await Done(); return default; }
  async Task C(string id) { await Done(); if (Context is Req { Delivery: { } delivery }) delivery(1); else await Done(); id = null; }
  async Task E(string id) { await Done(); if (Context is Req { Delivery: { } delivery }) delivery(1); }
  async Task F(string id) { await Done(); if (Context is Req { S: string s }) id = s; await Done(); }
  async Task G(string id) { await Done(); if (Context is Req { S: string s } && s != null) id = s; await Done(); }
  async Task H(string id) { await Done(); while (Context is Req { S: string s }) { id = s; await Done(); } }
  async Task I(string id) { await Done(); if (!(Context is Req { S: string s })) return; id = s; await Done(); }
  async Task J(string id) { await Done(); id = Context is Req { S: string s } ? s : null; await Done(); }
}
