using System;
using System.Collections.Generic;
namespace N.M { public enum F { X = 1, Y = 2 } public record R(int A, string B); public class P { public int V; public bool W { get; set; } public P Next; public void Deconstruct(out bool a, out int b) { a = b = 0; } public void Deconstruct(out bool a) { a = false; } }
class S {
  void M(int i, string s, object o, char c, F e, bool b, double dd, int? n, F? f, P p, R r, (int, bool) t, int[] arr, List<int> li, nint ni, nuint nu, uint ui, long l, ulong ul, byte by, decimal m, float fl, sbyte sb) {
    var a1 = n switch { > 3 => 2 };
    var a2 = f switch { F.X => 2 };
    var a3 = f switch { F.X => 2, null => 3 };
    var a4 = p switch { { V: 1 } => 2 };
    var a5 = p switch { { V: 1, W: true } => 2, { W: false } => 3 };
    var a6 = p switch { { Next: { W: true } } => 2, { Next: { W: false } } => 3 };
    var a7 = p switch { (true, 0) => 2, (false, _) => 3 };
    var a8 = r switch { (1, "a") => 2, (2, _) => 3, (_, "b") => 5 };
    var a9 = t switch { (1, true) => 2, (_, false) => 3 };
    var b1 = arr switch { [] => 1, [1] => 2 };
    var b2 = arr switch { [] => 1, [1, ..] => 2 };
    var b3 = li switch { [_, 2, ..] => 1, { Count: 0 } => 2 };
    var b4 = ni switch { 0 => 1 };
    var b5 = ni switch { >= 0 and <= int.MaxValue => 1, < 0 => 5 };
    var b6 = nu switch { <= uint.MaxValue => 1 };
    var b7 = ui switch { 0 => 1 };
    var b8 = l switch { 0 => 1 };
    var b9 = ul switch { 0 => 1 };
    var c1 = by switch { 0 => 1, 1 => 2 };
    var c2 = m switch { 0 => 1 };
    var c3 = m switch { < 0 => 1 };
    var c4 = fl switch { < 0 => 1 };
    var c5 = dd switch { < 0 => 1, >= 0 => 2 };
    var c6 = dd switch { < 0 => 1, 0 => 2 };
    var c7 = sb switch { 0 => 1, 1 => 2 };
    var c8 = o switch { int x when x > 5 => 1, int => 2, string { Length: > 3 } => 4 };
    var c9 = o switch { int and > 5 => 1, string => 2 };
    var d1 = o switch { byte and 0 => 1, null => 2 };
    var d2 = o switch { P { V: 1 } => 1, not P => 2 };
    var d3 = s switch { "" => 1, "A" => 2, "B" => 3 };
    var d4 = s switch { not null when b => 1 };
    var d5 = c switch { <= 'z' => 1 };
    var d6 = c switch { <= '\n' => 1 };
    var d7 = e switch { F.X or F.Y => 1 };
    var d8 = e switch { F.X => 1, F.Y when b => 2 };
    var d9 = b switch { true when i > 1 => 1, false => 2 };
    var e1 = (e, b) switch { (F.X, true) => 1, (F.Y, _) => 2 };
    var e2 = (s, o) switch { (null, _) => 1, (_, null) => 2 };
    var e3 = (o, o) switch { (string, _) => 1, (_, int) => 2 };
    var e4 = p switch { (true) { } => 1 };
    if (i is not int) { } if (i is > 5 and < 3) { } if (i is > 5 or <= 5) { } if (s is null or not null) { } if (o is not (string and int)) { } if (i is not 5 or 6) { } if (o is string and not object) { }
    if (i is (> 5 and < 3) or 4) { } if (i is var z) { } if (i is int y) { } if (e is F.X or not F.X) { } if (b is true or false) { }
  } } }
