#nullable enable
using System; using System.Collections.Generic; using System.Collections.Immutable; using System.Threading; using System.Runtime.CompilerServices; using System.Diagnostics.CodeAnalysis;
class Nd { public Nd? Up; public Nd Down = null!; public string N = ""; public IEnumerable<Nd> All() => throw null!; public bool As([NotNullWhen(true)] out Nd? n) { n = Up; return n != null; } }
class J {
 public void Write(string v) { } public void Write(int v) { } public void Write(bool v) { }
 public void Write<T>(T value) where T : struct, Enum { Write(value.ToString()); Write(value.GetHashCode().ToString()); }
 public void W2<T>(T value) where T : struct { Write(value.ToString()); } public void W3<T>(T value) where T : Enum { Write(value.ToString()); } public void W4(DayOfWeek d, int i, Guid g, DayOfWeek? e, ValueTuple<int> v) { Write(d.ToString()); Write(i.ToString()); Write(g.ToString()); Write(e.ToString()); Write(v.ToString()); Write(new S2().ToString()); }
 public void W5<T>(T value) where T : unmanaged { Write(value.ToString()); } struct S2 { }
}
class B {
 static string F1(Nd node, int k) {
 again:
  if (k > 0) { foreach (var e in node.All()) { if (e.As(out var x)) { node = x; goto again; } else { foreach (var t in e.All()) { if (k < 3) { if (t.N == "") { node = t.Up; goto again; } return ""; } } } } }
  return ""; }
 static string F2(Nd node, int k) {
 again:
  node.ToString();
  if (k > 0) { node = node.Up; goto again; }
  return ""; }
 static string F3(Nd? node, int k) { again: if (node == null) return ""; node.ToString(); if (k > 0) { node = node.Up; goto again; } return ""; }
#nullable disable
 static void G1(object dest, int k) {
#nullable enable
   if (dest == null) { } var b = new StrongBox<object>(dest); H(dest); new List<object>().Add(dest); object[] a = { dest }; object z = dest; }
 static void H(object o) { }
 void G2(string? label, Nd target) { target?.ToString(); foreach (var q in new int[1]) { H(target); } while (label == null) { H(target); } }
 void G3(string? label, Nd target) { target?.ToString(); bool f = false; foreach (var q in new List<Nd>()) { H2(q, target, ref f); } }
 void H2(Nd a, Nd b, ref bool r) { }
 void G4(ImmutableArray<De> all, Nd n) { bool first = true; foreach (var d in all) { if (d.Node != n) { if (H3(n, d.Sym)) { if (!first) break; first = false; continue; } H(d.Sym); } first = false; } }
 bool H3(Nd a, Nd b) => true;
 Sc? lazy = Er.U; Im? Bind() => null;
 Sc? P { get { if (ReferenceEquals(lazy, Er.U)) { Interlocked.CompareExchange(ref lazy, Bind(), Er.U); } return lazy; } }
 Sc? P2 { get { Interlocked.CompareExchange(ref lazy, Bind(), Er.U); return lazy; } }
 Sc? P3 { get { Interlocked.CompareExchange(ref lazy, Bind(), null); return lazy; } }
}
class Sc { } class Im : Sc { } class Er : Sc { public static readonly Er U = new Er(); }
readonly struct De { public readonly Nd Node; public Nd? Sym { get; } public De(Nd a) { Node = a; Sym = null; } }
class Eq1 : IEquatable<Nd?> { bool IEquatable<Nd>.Equals(Nd other) => true; }
class Eq2 : IEquatable<Nd> { bool IEquatable<Nd?>.Equals(Nd? other) => true; }
interface IG<T> { T P { get; set; } void M(T t); event Action<T> E; T this[int i] { get; } }
class Eq3 : IG<string?> { string IG<string>.P { get; set; } = ""; void IG<string>.M(string t) { } event Action<string> IG<string>.E { add { } remove { } } string IG<string>.this[int i] => ""; }
class Kw { void M(string @else, string @default) { } void N(string? x) { M(x, x); Action<string?> a = (string @if) => { }; Action<string?> b = P; } void P(string @while) { } }
class Kb { public virtual void M(string? @else) { } } class Kd : Kb { public override void M(string @else) { } }
class Eb : IG<string> { string IG<string>.P { get; set; } = ""; void IG<string>.M(string t) { } event Action<string?>? IG<string>.E { add { } remove { } } string IG<string>.this[int i] => ""; }
class Ed : IG<string?> { string? IG<string>.P { get; set; } = ""; void IG<string?>.M(string? t) { } event Action<string?>? IG<string>.E { add { } remove { } } string? IG<string?>.this[int i] => ""; }
#nullable disable
class Ee : IG<string> { string IG<string>.P { get; set; } = ""; void IG<string>.M(string t) { } event Action<string> IG<string>.E { add { } remove { } } string IG<string>.this[int i] => ""; }
