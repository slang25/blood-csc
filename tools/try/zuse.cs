using System;
using System.Collections.Generic;
using System.Threading.Tasks;
public struct S1 { int x = 1; static int y = 4; readonly int z; public S1(string s) { int k = s.Length; Console.WriteLine(k); z = k * k; } static S1() { const string c = "a"; int j = y; Console.WriteLine(c + j + j); } public S1(int q) : this("a") { int w = q; Console.WriteLine(w * w); }
  public S1(long l) { using var d = new D(); Console.WriteLine(l); } public S1(byte l) => x = l; }
public struct S2 { static int y = 4; static S2() { using var d = new D(); Console.WriteLine(y); } }
public class C0 { static int y = 4; int b = 5; static C0() { const string c = "a"; int j = y; Console.WriteLine(c + j + j); } public C0() { int j = y; using var d = new D(); Console.WriteLine(j + j); } }
public class D : IDisposable { public void Dispose() { } }
public class E {
  readonly Dictionary<string, int[]> m = new();
  void F(string k, bool a) { Console.WriteLine(k); foreach (var x in m.TryGetValue(k, out var v) ? v : []) { if (x == 2) return; Console.WriteLine(x); } Console.WriteLine(1); }
  void G(string k) { foreach (var x in Get(out var v)!) { Console.WriteLine(x + v); } }
  void H(string k) { foreach (var x in (Get(out var v))) Console.WriteLine(x + v); }
  List<int>? Get(out int z) { z = 1; return new(); }
  int I(object o) => o switch { int i => unchecked((int)(i + 1)), long l => checked((int)l), string s => (s.Length), null => 1!, _ => (2) };
  int J() => (m.Count);
  string K(string? s) => s!;
  void L() { using var a = new D(); using (var b = new D()) { Console.WriteLine(2); } }
  void M(int i) { using var a = new D(); switch (i) { case 1: Console.WriteLine(2); return; default: return; } }
  int N(int i) { if (i == 3) { using var a = new D(); switch (this.m.Count) { case 1: return 2; case 2: { return 5; } case 9: return 7; case 4: return 8; default: break; } } return 3; }
  async Task O(object o) { switch (o) { case string s: if (o != null) { foreach (var q in m) { await P(s, q.Key); } } break; case int i when i > 3: Console.WriteLine(i); break; } return; Task P(string a, string b) => Task.CompletedTask; }
  async Task Q() { try { await Task.Yield(); } finally { if (m != null) await Task.Yield(); } }
  async Task R() { await using var a = A(); Console.WriteLine(3); }
  async Task S() { using var a = new D(); await Task.Yield(); Console.WriteLine(3); }
  IAsyncDisposable A() => null!;
  IEnumerable<int> T() { using var a = new D(); yield return 1; Console.WriteLine(3); }
  void U() { using var a = new D(); for (int i = 0; (i < 3)!; i++) Console.WriteLine(i); while (true) { if (m == null) break; return; } }
  void V() { try { Console.WriteLine(); } catch { return; } finally { Console.WriteLine(3); } }
  int W() { using (var a = new D()) { return a.GetHashCode(); } }
  Func<int> X() => () => { using (var a = new D()) { return a.GetHashCode(); } };
  Action Y() => () => { using var a = new D(); Console.WriteLine(3); };
  int Z() { static int z() { using (var a = new D()) { return a.GetHashCode(); } } return z() + z(); }
}
public class G {
  IAsyncDisposable A() => null!;
  void A1() { Func<Task> f = async () => { await using var a = A(); Console.WriteLine(3); }; f(); }
  Task A2(Func<Func<Task>, Task> q) => q(async () => { await using var a = A(); Console.WriteLine(3); });
  Task A3() { return g(); async Task g() { try { Console.WriteLine(3); } finally { await Task.Yield(); } } }
  static Func<Task> F1 = async () => { try { Console.WriteLine(3); } finally { await Task.Yield(); } };
  Func<Task> F2 = async () => { try { Console.WriteLine(3); } finally { await Task.Yield(); } };
  public G() { Func<Task> f = async () => { try { Console.WriteLine(3); } finally { await Task.Yield(); } }; f(); }
  static G() { Func<Task> f = async () => { try { Console.WriteLine(3); } finally { await Task.Yield(); } }; f(); }
  int A4 { get { Func<Task<int>> f = async () => { try { return 3; } finally { await Task.Yield(); } }; return f().Result; } }
}
public struct G2 { public G2(int x) { Func<Task> f = async () => { try { Console.WriteLine(3); } finally { await Task.Yield(); } }; f(); } }
