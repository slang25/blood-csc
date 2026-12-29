#nullable enable
using System;
using System.Collections.Generic;
struct S1 { public int F1; }
static class E {
  extension<T>(T x) {
     public void M() { Console.Write(((S1)(object)x).F1); }
     public int P { get { x.ToString(); return 0; } }
  }
  extension(string? y) { public int Q => y.Length; public int R() { return y.Length; } }
}
class CL0 {
    public static CL1 operator +(CL0 x, CL0? y) => new CL1();
}
class CL1 { 
    public static implicit operator CL0?(CL1 x) => null;
    public static CL1? operator --(CL1? x) => null;
}
class Pair<T, U> { internal void Deconstruct(out T t, out U u) => throw null!; }
class C {
  void M() {
        ((string)null)!.ToString();
        Console.WriteLine("A" + (string)null);
        Console.WriteLine("A" + (object)null + "A" + (object)null);
        Console.WriteLine((string)null + "B");
  }
    static void F<T>(Pair<T?, T?> p) where T : class
    {
        (T a, T? b) = p; // 1
        a.ToString(); // 2
        b.ToString();
    }
    static void F2<T>() where T : class
    {
        (T x1, T y1) = new Pair<T, T?>(); // 1
        foreach ((T x2, T? y2) in new List<Pair<T?, T>>()) { x2.ToString(); }
    }
    void Test2(CL0? x2, CL0 y2)
    {
        CL0 u2 = x2 += y2;
        CL0 w2 = x2;
    }
    CL1 x5 {get; set;} = new CL1();
    void Test5(CL1 x6) { CL1 u5 = --x5; CL1 u6 = --x6; CL1 u7 = x6--; }
    void T() { (short a, string b) x = ((short c, string d))(e: 1, f: null); 
      System.Console.Write( ((string, (byte, long))) (null, (1, 2L)) == ((string, (long, byte))) (null, (1L, 2)) );
    }
    static void F(string x, string? y)
    {
        (object, string) t = ((object, string))(x, y);
        t.Item2.ToString();
    }
}
