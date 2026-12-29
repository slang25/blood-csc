#nullable enable
using System;
interface I { }
class A : I { }
class B : I { }
class C
{
    static void M(A a, B? b, bool c) {
      I x = c ? a : b;
      I y = c ? a : null;
      M1(c ? a : null);
      M1(c ? a : b);
      M1(c switch { true => a, false => b });
      M2(new object(), c ? a : b);
      I z = c switch { true => a, false => b };
      I w = c switch { true => a, false => null };
      string s = c ? "" : null;
      z = c ? a : b;
      M1(c ? null : null);
      M1(c ? null : default);
    }
    static void M1(I i) { }
    static void M2<T>(T t, I i) { }
    static I M3(A a, B? b, bool c) => c ? a : b;
    static I M4(A a, B? b, bool c) { return c switch { true => a, false => b }; }
    static void F(object? x1) { void f1() { x1.ToString(); } }
    static void F1(object? x1) { void f1() { x1.ToString(); } f1(); }
    static void F2(object? x1) { int a = 0; void f1() { x1.ToString(); } }
    static void F3(object? x1) { x1 = null; void f1() { x1.ToString(); } }
}
