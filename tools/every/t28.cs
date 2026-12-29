#nullable enable
using System; using System.Collections.Generic; using System.Linq;
class JT { public string N = ""; public void F(string s) { } } class C { public JT V = new(); public JT P { get; } = new(); } struct S { public JT V; public JT P { get; set; } }
class P {
 static void T1(JT o, IEnumerable<KeyValuePair<string, JT>> l) { foreach (KeyValuePair<string, JT> c in l) { c.Value.F(""); if (c.Value != null) { } } }
 static void T2(JT o, IEnumerable<KeyValuePair<string, JT>> l) { foreach (var c in l) { c.Value.F(""); if (c.Value != null) { } } }
 static void T3(JT o, IEnumerable<C> l) { foreach (var c in l) { c.V.F(""); if (c.V != null) { } } }
 static void T4(JT o, IEnumerable<C> l) { foreach (C c in l) { c.P.F(""); if (c.P != null) { } } }
 static void T5(JT o, IEnumerable<S> l) { foreach (var c in l) { c.V.F(""); if (c.V != null) { } } }
 static void T6(JT o, IEnumerable<S> l) { foreach (S c in l) { c.P.F(""); if (c.P == null) { } } }
 static void T7(JT o, S[] l) { foreach (S c in l) { c.P.F(""); if (c.P == null) { continue; } } }
 static void T8(JT o, IEnumerable<(JT, int)> l) { foreach (var c in l) { c.Item1.F(""); if (c.Item1 == null) { continue; } } }
 static void T9(JT o, S[] l) { for (int i = 0; i < 3; i++) { S c = l[i]; c.P.F(""); if (c.P == null) { continue; } } }
 static void Ta(JT o, S[] l) { foreach (ref S c in l.AsSpan()) { c.P.F(""); if (c.P == null) { continue; } } }
 static void Tb(JT o, IEnumerable<KeyValuePair<string, JT>> l) { foreach (var (k, v) in l) { v.F(""); if (v != null) { } } }
 static void Tc(JT o, IEnumerable<S?> l) { foreach (var c in l) { c?.P.F(""); c!.Value.P.F(""); if (c?.P != null) { } } }
 static void Td(JT o, IEnumerable<KeyValuePair<string, JT>> l) { foreach (var c in l) { o.F(c.Value.N); if (c.Value == null) { throw null!; } } }
 static void Te(JT o, Dictionary<string, JT> l) { foreach (var c in l) { if (o == null) o!.F(c.Value.N); else if (c.Value != null) { } else o.F("");  } }
}
