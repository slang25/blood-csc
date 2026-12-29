using System; using System.Runtime.CompilerServices; using System.Text;
[InterpolatedStringHandler] ref struct H { public H(int a, int b) {} public void AppendLiteral(string s) {} public void AppendFormatted<T>(T t) {} public void AppendFormatted(object o, int alignment = 0, string format = null) {} }
[InterpolatedStringHandler] struct G { public G(int a, int b, int c = 5) {} public bool AppendLiteral(string s) => true; public bool AppendFormatted(int t) => false; }
class C {
  string s; int i; object o; const string K = "k";
  string A() => $"";
  string B() => $"a{{b}}\n";
  string C1() => $"{s}";
  string D() => $"{s}{K}x";
  string E() => $"{s}{K}x{s}y";
  string F() => $"{i}";
  string G1() => $"{i,5}{i:x2}{i,-3:d}{o}{o,4}{s,3}{s:q}";
  string H1() => $@"a\{i}""{{{o}}}";
  string I(char c) => $"{c}{s}";
  string J() => $"{s}a" + $"b{s}";
  string K1() => $"{s}a" + $"b{i}";
  string L() => $"{s}" + s + $"b{i}";
  FormattableString M() => $"a{{{i,3:x}b{o}{s}{i}";
  IFormattable N() => $"a{i}";
  void O(H h) {} void P() { O($"a{i}{o,3}{o:x}"); H h = $"{s}"; O($"" ); }
  void Q(G g) {} void R() { Q($"a{i}{i}"); G g = $"x"; }
  string S(ReadOnlySpan<char> x, int? q) => $"{x}{q}{null}{default(int)}{(i > 3 ? "a" : null)}";
  string T() => $"""
      a{i}
        b {o} "x"
      c
      """;
  string U() => $$"""{a{{i}}}""";
  string V() => $"{$"{s}"}";
  string W() => $"{$"{i}"}" + 1;
  int X() => $"{i}".Length + $"a{s}".Length;
  string Y<T>(T t) where T : class => $"{t} {t?.ToString()} {typeof(T)}";
  void Z() { s = $"x{i}"; s += $"y{o}"; Console.WriteLine($"{i} {s}"); var z = $"{i}{i}"; s = z ?? $"{i}"; }
  bool AA() => $"{i}" == s && $"{s}{o}" != null;
  string BB(bool b) => b ? $"{i}" : $"{s}!";
  string CC(int k) => k switch { 1 => $"one{i}", _ => $"{k}" };
  string DD() => $"{K}{K}" + $"{K}";
  string EE() { const string q = $"{K}!"; return q; }
}
