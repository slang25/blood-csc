using System;
using System.Collections.Generic;
static class St { }
class T<U> { static bool F(U u, T<U> t) => u is int && u is string s && t is IDisposable && u is null && u is 5 && t is 5; static bool G<V>(V v) where V : struct => v is null; }
class S { enum E { A, B, C } struct P { public int X; } class Q { public int Y; public void Deconstruct(out int a, out int b) { a = b = 0; } public static int Z; private int W; public int V { set { } } } sealed class Se { }
  unsafe void M(int i, string s, object o, char c, E e, bool b, double dd, int? n, (int, string) t, Q q, P p, Se se, dynamic dy, int* ptr, IDisposable di, List<int> li, int[] ar) {
    if (i is string) { } if (i is string x1) { } if (s is int x2) { } if (o is int? x3) { } if (o is St x4) { } if (o is dynamic x5) { } if (o is string? x6) { }
    if (i is "a") { } if (s is 5) { } if (i is 5.0) { } if (c is 5) { } if (e is 1) { } if (e is 0) { } if (i is null) { } if (n is null) { } if (n is "x") { } if (p is null) { } if (i is i) { } if (o is i) { } if (s is s) { }
    if (i is long) { } if (i is long x7) { } if (se is IDisposable x8) { } if (di is Se x9) { } if (ptr is null) { } if (ptr is int y1) { }
    if (t is (1, 2)) { } if (t is (1, "a", 3)) { } if (t is (1, null)) { } if (q is (1, 2, 3)) { } if (q is ("a", 2)) { } if (q is { Nope: 1 }) { } if (q is { Y: "a" }) { } if (q is { Z: 1 }) { } if (q is { W: 1 }) { } if (q is { V: 1 }) { } if (q is { 1 }) { }
    if (t is (string, int)) { } if (i is (1, 2)) { } if (t is (int a1, int a2)) { } if (t is var (b1, b2, b3)) { } if (i is > "a") { } if (s is > "a") { } if (i is > 1.5) { } if (dd is > 1) { } if (dd is > double.NaN) { } if (b is > true) { } if (n is > null) { }
    if (i is [1]) { } if (li is [1, .., 2]) { } if (li is ["a"]) { } if (ar is [.., 1, ..]) { } if (li is [1] or string) { } if (q is [1]) { } if (i is int j1 or 5) { } if (i is not int j2) { } if (o is (int j3) or string) { } if (i is default(int)) { }
    switch (i) { case "a": break; case 1.5: break; case string z1: break; case i: break; case 5: break; } switch (s) { case 1: break; case 'a': break; case null: break; } switch (e) { case 1: break; case E.D: break; case E.A: break; }
    switch (o) { case int k1: Foo(); break; case Nope k2: Bar(); break; case string k3: Baz(); break; }
    var r1 = i switch { "a" => 1, 1 => Foo(), string => 3, _ => Bar() }; var r2 = o switch { Nope => 1, int and string => 2, _ => 4 }; var r3 = i switch { 1 => "a", _ => 5 }; int r4 = i switch { 1 => "a", _ => 5 }; var r5 = i switch { 1 when i => 5, _ => 6 }; var r6 = i switch { }; var r7 = null switch { _ => 1 }; var r8 = M switch { _ => 1 };
    if (M is int) { } if (M is null) { } if ((() => 1) is null) { } if (dy is int) { } if (dy is 5) { } if (dy is string q1) { } if (dy is { X: 1 }) { }
  } }
