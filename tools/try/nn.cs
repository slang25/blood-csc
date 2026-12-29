using System;
class A { static string nameof(string s) => "mine " + s; class B { public static string M(string t) => nameof(t); } static void Main() { string q = "x"; Console.WriteLine(nameof(q)); Console.WriteLine(B.M("y")); Console.WriteLine(C.N()); } }
class C { public static string N() { int z = 0; return nameof(z) + z; } public static string O() { string nameof(int i) => "local"; return nameof(3); } }
