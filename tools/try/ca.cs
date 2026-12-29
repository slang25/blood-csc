using System; using System.Threading.Tasks; using System.Threading;
struct Out<T> { public T R; public Exception E; public Out<T> With(int c) => this; public T Value { get; set; } }
class Ex<T> { public Out<T> Outcome; public bool Handled; }
class U<T> {
  Task<Out<T>?> Load() => null; Task<Ex<T>> Next() => null; void M(object o) {}
  async Task<Out<T>> A(int c) {
    while (true) {
      var l = await Load();
      if (l is Out<T> outcome) { return outcome.With(c); }
      var x = await Next();
      if (x is null) { continue; }
      outcome = x.Outcome;
      if (!x.Handled) { return outcome.With(c); }
    }
  }
  async Task<Out<T>> B(int c) {
    while (true) {
      var l = await Load();
      if (l is Out<T> outcome) { return outcome.With(c); }
      var x = await Next();
    }
  }
  async Task<Out<T>> C(int c) {
    var l = await Load();
    if (l is Out<T> outcome) { return outcome.With(c); }
    var x = await Next();
    outcome = x.Outcome;
    if (!x.Handled) { return outcome.With(c); }
    return default;
  }
  async Task<Out<T>> D(int c) {
    var l = await Load();
    if (l is Out<T> outcome) { return outcome.With(c); }
    outcome = l.Value;
    var x = await Next();
    return default;
  }
}
class L { readonly Lock l = new(); int x; static Lock S = new();
  int A() { lock (l) { return x; } }
  void B() { lock (l) x++; }
  static void C() { lock (S) { } }
  Lock P => l;
  void D() { lock (P) { lock (this) x++; } }
}
class K { DateTimeOffset? d;
  static void G<T>(Func<T> f) {}
  void A<T>(K k) { G(() => k.d?.UtcTicks); G(() => k?.d?.UtcTicks); G(() => { var q = k; return q.d?.UtcTicks; }); }
}
class M {
  static T Add<T>(T a, T b) where T : System.Numerics.INumber<T> { a += b; a++; var c = -a * b; return c > a ? c : a == b ? a : b / a; }
  static T Mul<T>(T a, decimal b) where T : System.Numerics.IMultiplyOperators<T, decimal, T> => a * b;
  static T? Lift<T>(T? a, T b) where T : struct, System.Numerics.IAdditionOperators<T, T, T> => a + b;
  static T Sum<T>(T[] a) where T : System.Numerics.INumber<T> { var s = T.Zero; foreach (var x in a) s += x; Func<T> f = () => s * s; return f(); }
}
class Bg { public static int Set(object e, Bg g = default) => 1; public int Set(object e) => 2; static int Z() => Bg.Set("a"); int Y() => Bg.Set("a") + Set("b") + this.Set("c"); static int X(Bg Bg) => Bg.Set("d"); }
class LL { public System.Collections.Generic.List<string> N; static async Task<LL> F() { await Task.Yield(); return new LL { N = ["a"] }; } static LL G() => new LL { N = ["a"] };
  static Func<Task<LL>> H() => async () => { await Task.Yield(); return new LL { N = ["a", "b"] }; }; static async Task<Func<LL>> I() { await Task.Yield(); return () => new LL { N = ["a"] }; } }
