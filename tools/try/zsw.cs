using System;
using System.Collections.Generic;
public class D : IDisposable { public void Dispose() { } }
public class E {
  readonly Dictionary<string, int[]> m = new();
  int P => 3;
  int A(int i) { using var a = new D(); switch (P) { case 1: return 2; case 2: return 5; case 9: return 7; case 4: return 8; } return 3; }
  int B(int i) { switch (P) { case 1: return 2; case 2: return 5; case 9: return 7; case 4: return 8; } return 3; }
  int C(int i) { try { switch (P) { case 1: return 2; case 2: return 5; case 9: return 7; case 4: return 8; } } finally { Console.WriteLine(); } return 3; }
  int F(int i) { switch (P) { case 1: return 2; } return 3; }
  int G(int i) { switch (P) { case 1: return 2; case 2: return 5; } return 3; }
  int H(int i) { switch (P) { case 1: return 2; case 2: return 5; case 3: return 9; case 5: return 5; default: break; } return 3; }
  void I(int i) { switch (P) { case 1: Console.WriteLine(1); break; case 2: { Console.WriteLine(2); break; } case 3: case 4: Console.WriteLine(3); break; } }
  void J(int i) { if (i == 3) { using var a = new D(); switch (P) { case 1: Console.WriteLine(1); break; case 2: { Console.WriteLine(2); break; } case 3: case 4: Console.WriteLine(3); break; } } }
  void K(string i) { switch (i) { case "a": Console.WriteLine(1); break; case "b": { Console.WriteLine(2); break; } case "c": case "d": Console.WriteLine(3); break; } }
}
