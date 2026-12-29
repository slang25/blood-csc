using System;
class S { enum E { A, B, C }
  void M(int i, string s, object o, char c, E e, bool b, double dd, int? n) {
    switch (i) { case 1: break; case 2: case 1: break; case > 5: break; case 7: break; case int j: break; case 9: break; }
    switch (s) { case "a": break; case "b": case "a": break; case null: break; case null: break; default: break; }
    switch (o) { case string x: break; case string y when y.Length > 1: break; case IDisposable: break; case E.A: break; case "q": break; case E.A: break; }
    switch (c) { case 'a': break; case 'a': break; } switch (e) { case E.A: break; case (E)0: break; case E.B: goto case E.C; case E.C: break; } switch (b) { case true: break; case false: break; case true: break; } switch (dd) { case 1.5: break; case 1.5: break; }
    var r = i switch { 1 => 1, > 0 => 2, 5 => 3, _ => 4 }; var r2 = o switch { object => 1, string => 2, null => 3 }; var r3 = e switch { E.A => 1, E.B => 2 }; var r4 = b switch { true => 1 }; var r5 = (b, b) switch { (true, _) => 1, (false, true) => 2 };
    var r6 = n switch { null => 1, > 3 => 2 }; var r7 = s switch { "a" => 1 }; var r8 = i switch { > 0 when b => 1 }; var r9 = o switch { string => 1 }; var r10 = i switch { <0 => 1, >0 => 2 }; var r11 = e switch { E.A => 1, E.B => 2, E.C => 3 }; var r12 = c switch { 'a' => 1 }; var r13 = o switch { string { Length: 1 } => 1, null => 3 };
    if (o is string or string) { } if (i is 1 and 2) { } if (i is int) { } if (s is { Length: 1 } or null or "a") { } switch (5) { case 5: break; case 6: break; }
  } }
