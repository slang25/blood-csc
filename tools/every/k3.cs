using System;
class K { const int A = F(); static int F() => 1; const object O = "s"; const object O2 = null; const DateTime D = default; const string S = "a" + A2; const string A2 = null; const int Q = Nope; const int Q2 = "s"; const int W = W2; const int W2 = W; const int R = (int)DateTime.MaxValue; enum E { A = F(), B = "s", C = Nope, D = 1L, X }
  void M(int a = F(), string s = 1, object o = "s", object o2 = 1, DateTime? d = default(DateTime), DateTime e = default, DateTime e2 = new DateTime(), DateTime e3 = new(), int? i = 1, byte b = 300, byte b2 = 3, ref int r = 1) { }
  void M2(params int[] x = null) { } void M3(int x = Nope, long l = 1, int y = 1L, E z = 0, E z2 = 1, float f = 1.0, Action q = () => {}) { }
}
static class X { static void M(this int x = 1) { } }
