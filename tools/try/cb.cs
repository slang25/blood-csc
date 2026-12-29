using System; using System.Threading.Tasks; using System.Threading; using System.IO; using System.Numerics; using System.Diagnostics.CodeAnalysis;
struct Out<T> { public T R; public Exception E; public Out<T> With(int c) => this; public T Value { get; set; } }
class Ex<T> { public Out<T> Outcome; public bool Handled; }
class Req { public Action<int> Delivery { get; set; } }
class U<T> {
  Task<Out<T>?> Load() => null; Task<Ex<T>> Next() => null; Task Done() => null;
  async Task<Out<T>> A(int c) {
    try {
    while (true) {
      var l = await Load();
      if (l is Out<T> outcome) { return outcome.With(c); }
      var x = await Next();
      if (x is null) { continue; }
      outcome = x.Outcome;
      if (!x.Handled) { return outcome.With(c); }
    }
    } finally { await Done(); }
  }
  async Task<Out<T>> B(int c) {
    try {
      var l = await Load();
      if (l is Out<T> outcome) { return outcome.With(c); }
      await Next(); return default;
    } finally { await Done(); }
  }
  object Context;
  async Task C(string id) {
    await Done();
    using var s = new MemoryStream();
    await Done();
    if (Context is Req { Delivery: { } delivery }) delivery(1); else await Done();
    id = null;
  }
  async Task D(string id) {
    if (Context is Req { Delivery: { } delivery }) delivery(1); else await Done();
    id = null;
  }
  Task<(string, bool)> Pair() => null; (string, bool) Two() => default;
  async Task<string> E(string id) {
    string a = null; bool v = false;
    try {
      await Done();
      if (id != null) (a, v) = Two();
      if (a is not null) { (a, v) = await Pair(); }
      if (v) return a;
    } finally { await Done(); }
    return a;
  }
  async Task<string> F(string id) {
    string a = null; bool v = false;
    try {
      await Done();
      if (a is not null) { (a, v) = await Pair(); }
      if (v) return a;
    } catch (Exception) { throw; }
    return a;
  }
}
interface IMake<TSelf> where TSelf : IMake<TSelf> { static abstract TSelf Make(int x); static virtual int Num => 3; static abstract int Set { get; set; } static abstract event Action Ev; static abstract implicit operator TSelf(string s); static virtual bool operator true(TSelf s) => true; static virtual bool operator false(TSelf s) => true; }
class N<T> where T : IMake<T>, new() {
  static T A() => T.Make(T.Num); static Func<int, T> B() => T.Make; static Func<T> C() => () => T.Make(1);
  static void D() { T.Set = 3; T.Set++; T.Set += 4; T.Ev += null; }
  static T E(string s) => s; static int F(T t) { if (t) return 1; return t ? 2 : 3; }
  static async Task<T> G() { await Task.Yield(); return T.Make(T.Set); }
  static TNum H<TNum>(string s) where TNum : INumberBase<TNum>, IParsable<TNum> { if (TNum.TryParse(s, null, out var r)) return r; return TNum.CreateChecked(5) + TNum.One; }
  static bool I<X>(X a, X b) where X : struct, IComparisonOperators<X, X, bool> => a < b && a != b;
  static bool J<X>(X? a, X b) where X : struct, IComparisonOperators<X, X, bool> => a < b;
}
