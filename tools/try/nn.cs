#nullable enable
using System; using System.Collections.Generic; using System.Linq;
class Pool<T> where T : class { public delegate T Factory(); public Pool(Factory f) { } public Pool(Func<T> f, int k) { } }
class A {
  static readonly Pool<List<string>> s_a = new Pool<List<string>>(() => new List<string>());
  static readonly Pool<List<string?>> s_b = new(() => new List<string?>(), 3);
  static Pool<List<string>> Create() { Pool<List<string>>? p = null; p = new Pool<List<string>>(() => { Console.WriteLine(p); return new(); }); return p; }
  static void M(List<string> xs, Dictionary<string, List<string?>> ys) {
    var q = xs.Select(x => x.Length).ToList(); var z = ys["a"]; var (k, v) = ys.First();
    if (ys is { Count: 1, Keys: var ks } && ys.TryGetValue("k", out var w)) { Action a = () => Console.WriteLine(ks.Count + w.Count + z.Count + v.Count + k); a(); }
    foreach (var kv in ys) { Func<int> g = () => kv.Value.Count; g(); }
    Func<string, List<string?>>? h = s => ys[s]; h("x");
    var l = ys?.Values.ToArray(); Action b = () => Console.WriteLine(l?.Length); b();
    var t = (xs, ys["b"]); Action c = () => Console.WriteLine(t.Item1.Count); c();
    Use(first: 1, f: static (List<string> a, string? b) => a, g: Named); Use(1, Named, (a, b) => a);
  }
  static List<string> Named(List<string> a, string? b) => a;
  static void Use(int first, Func<List<string>, string?, List<string>> f, Func<List<string>, string?, List<string>> g) { }
}
