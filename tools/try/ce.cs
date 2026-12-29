using System; using System.Collections.Generic; using System.Threading.Tasks;
class R<T> where T : class {
  readonly Func<string, T> d; volatile bool x;
  public R(T d) => this.d = _ => d;
  public R(Func<string, T> d) => this.d = d;
}
class R2 { Func<int, string> d; public R2(string d) => this.d = _ => d; public R2(int d) { this.d = _ => d.ToString(); } R2(long q) { this.d = d => d.ToString(); } }
class U {
  static T Id<T>(T x) => x; bool Is() => true; object Make(object c, int t, object[] p) => null; void W(Func<object, object> f) { }
  static Task<bool> IsA() => null; Task WA(Func<object, object> f) => null; Task<T> Load<T>(Func<object, T, Task<T>> f) => null;
  void A<T>(T c, int t) where T : class { var q = 1; try { var p = new object[2]; if (Is()) { p = [.. p, c]; } W(z => Make(z, t, p)); } finally { q = 2; } }
  async Task B<T>(T c, int t) where T : class { try { var p = new object[2]; if (await IsA()) { p = [.. p, c]; } await WA(z => Make(z, t, p)); } finally { t = 2; } }
  void Go<T>(T a, int b) { }
  async Task C<T>(T c, int t) where T : class { var k = 2; { var p = new object[2]; await Load<T>(async (o, v) => { Go(v, t + p.Length); await IsA(); return c; }); } }
}
