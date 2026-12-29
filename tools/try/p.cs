using System;
#nullable disable
public class B { public B(int x, Func<int> f = null) {} public B(out int q) { q = 1; } }
public class P1(int a, string b) : B(a) { int x = a + 1; public string Y { get; } = b; static int z = 5; }
public struct S1(int a) { int x = a; int y; public int Z { get; set; } }
public class P2(int a) { public P2() : this(3) { Console.WriteLine(); } int q = a; }
public class C3 : B { public C3(string s) : base(int.TryParse(s, out var n) ? n : 1) { Console.WriteLine(n); int k = n + 1; Console.WriteLine(k * k); } int r = 3;
  public C3(object o) : base(o is string t ? t.Length : 0) { } public C3(long o) : base(o is > 5 and < 9 ? 1 : 0) { } }
public struct S2 { int a; string b; public int C { get; set; } long d; S1 e; public S1 F;
  public S2(int x) { a = x; }
  public S2(int x, int y) : this(x) { b = ""; }
  public S2(string x) { if (x == null) { a = 1; b = x; } else { a = 2; d = 3; } }
  public S2(string x, int k) { Use(); a = 1; }
  public S2(string x, long k) { a = 1; b = ""; C = 5; d = 7; F = default; e = new S1(3); Use(); }
  public S2(string x, short k) { a = 1; b = ""; C = 5; d = 7; F = default; if (k > 3) return; e = new S1(3); }
  public S2(string x, byte k) { this = default; a = 1; }
  public S2(string x, uint k) { int.TryParse(x, out a); b = a.ToString(); d = a; while (k > 3) { k--; C = 3; } }
  public S2(string x, ulong k) { try { a = 1; b = ""; } catch (Exception) { a = 2; } finally { d = 5; } C = 1; F = default; e = F; }
  public S2(string x, ushort k) { switch (k) { case 1: a = 5; break; case 2: a = 7; b = ""; break; default: throw null; } C = d > 5 ? 1 : 2; }
  public S2(string x, char k) { F.Z = 5; a = k == 1 && (b = "x") != null ? 1 : 2; }
  void Use() {}
}
public struct S3 { public int A, B; public int C; public S3(int x) { A = x; B = 0; C = 0; } public static S3 W(S3 s, int x) => s with { A = x, C = 3 }; public S3 V => this with { B = 5 }; public S3 U() { var q = this with { A = 1 }; return q with { B = q.C }; } }
public enum En { A = 1, B = A | 4, C = ~B, D = (A + 3) << 2 }
public class Q1 { static readonly object o = null; static int x; static bool y = false; }
public class Q2 { static readonly object o = null; static Q2() {} int j = 0; string s = null; En e = En.D; const En f = En.C; public En g() => f; }
