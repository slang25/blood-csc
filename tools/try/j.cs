using System; using System.Diagnostics; using System.Runtime.CompilerServices; using System.Text; using System.Globalization;
[InterpolatedStringHandler] ref struct L { public L(int a, int b, C me, bool on, out bool ok) { ok = on; } public void AppendLiteral(string s) {} public void AppendFormatted<T>(T t) {} }
[InterpolatedStringHandler] struct M { public M(int a, int b, ref int q, string s, out bool ok) { ok = true; } public bool AppendLiteral(string s) => true; public bool AppendFormatted<T>(T t) => false; }
[InterpolatedStringHandler] struct N { public N(int a, int b) { } public bool AppendLiteral(string s) => true; public bool AppendFormatted<T>(T t) => false; }
struct V { public void Go([InterpolatedStringHandlerArgument("")] VH h) {} }
[InterpolatedStringHandler] struct VH { public VH(int a, int b, V v) { } public void AppendLiteral(string s) {} public void AppendFormatted<T>(T t) {} }
class C {
  V v; int i; string s; StringBuilder sb; C me;
  C Me() => me; int I() => i;
  void Log(bool on, [InterpolatedStringHandlerArgument("", "on")] L h) {}
  static void Two(ref int q, string s, [InterpolatedStringHandlerArgument("q", "s")] ref M h, int z) {}
  static void Nn(N n) {}
  void A() { sb.Append($"a{i}{s}"); }
  void B() { sb.Append($"a{i}").Append($"{s}").AppendLine($"b"); }
  void C1(StringBuilder b) => b.AppendLine($"{i}");
  void D() => Log(true, $"a{i}{s}b");
  void E(bool b) => Me().Log(b, $"a{i}{s}b");
  void F() => Log(I() > 3, $"");
  void G(int k) { Two(ref k, "x", $"a{k}{s}", I()); Two(ref i, s, $"", 3); }
  void H() { Nn($"a{i}b"); Nn($""); }
  void J() { v.Go($"a{i}"); V w = v; w.Go($"{w}"); }
  string K(IFormatProvider p) => string.Create(p, $"a{i}{s}");
  string K2() => string.Create(CultureInfo.InvariantCulture, $"a{i}{s}");
  bool O(Span<char> x, out int n) => x.TryWrite($"a{i}{s}", out n);
  void P(int k) { for (int j = 0; j < k; j++) sb.Append($"{j},"); }
  void Q() { Debug.Assert(i > 0, $"bad {i}"); }
}
