using System;
class T { public bool A, B; public bool C => A; public bool D => B; public int I => 1; public T N => this; }
class U : T { }
class P {
    static void Q(object o, bool b, int i) { }
    static object O;
    static bool A1(T t) => t is { A: true } or { B: true };
    static bool A2(T t) => t is { A: true } or { B: false };
    static bool A3(T t) => t is { C: true } or { D: true };
    static bool A4(T t) => t is { C: false } or { D: true };
    static bool A5(T t) => t is { C: true } or { I: 3 };
    static bool A6(T t) => t is { C: true } or U { D: true };
    static bool A7(T t) => t is { C: true } or U;
    static bool A8(T t) => t is { C: true } or { N.D: true };
    static bool A9(T t) => t is not { C: true, D: true, I: 3, N: U };
    static bool B1(T t) => t is { C: true } or { N: null or { D: true } };
    static bool B2(object t) => t is (T { C: true } or U { D: true }) and var x;
    static void C1(T t) { Q(O, t is { C: true } or { D: true }, 1); }
    static void C2(T t) { Q(O, t is { C: true } or { D: false }, 1); }
    static void C3(T t) { Q(O, t is { C: true } or { I: 3 }, 1); }
    static void C4(T t) { Q(O, t is { C: true } or U, 1); }
    static void C5(T t) { Q(O, t is { C: true } or U { D: true }, 1); }
    static void C6(T t) { Q(O, t is { C: true } or { N: null }, 1); }
    static void C7(T t) { Q(O, t is { C: true } or { N.I: > 3 }, 1); }
    static void C8(T t, bool c) { Q(O, (t, c) is ({ I: 2 }, true) or (U, false), 1); }
    static void C9(T t, bool c) { Q(O, (t, c) is ({ I: 2 }, _) or (_, true), 1); }
}
