#nullable enable
using System; using System.Collections.Generic;
struct S { public string T; public int I; public int F() => 1; } class C { public S G() => default; }
class P {
 static void A(S s) { var x = s?.T; }
 static void B(S s) { var x = s?.I ?? 1; }
 static void C1(S s) { S q = s ?? default; }
 static void D(int s) { int q = s ?? 1; }
 static void E(C c) { S e = c.G(); if (!e.HasValue) { } }
 static void F(C c, List<S> l) { S e = c.G(); l.Add(e.Value); }
 static void G(C c) { var e = c.G() ?? c.G(); }
 static void H(S s, List<string> l) { l.Add(s?.T); }
 static void I(C c) { if (c.G()?.F() != 1) { } }
 static void J(int? c) { c?.ToString(); 5?.ToString(); }
 static void K<T>(T c) where T : struct { c?.ToString(); }
 static object L(C c) => c.G()?.T ?? "";
 static void M(S s) { s?.F(); }
 static void N(C c) { S s = c switch { null => c!.G(), _ => null }; }
 static void O(bool b, S t) { S s = b ? t : null; }
}
