using System;
#nullable enable
struct Oi { }
struct Pg { public Pg(int d) { } public Pg(Oi o) { } public Pg(object o) { } public Pg(string s, int i) { } }
class A {
    static Pg P1(int? t) => t switch { { } id when id > 4 => new(id), { } id => new(id), null => default };
    static Pg P2(int? t) => t switch { { } id when F() => new(1), { } id => new((object)id), null => default };
    static Pg P3<T>(T? t) where T : struct => t switch { { } id when F() => new(1), { } id => new((object)id), null => default };
    static Pg P4<T>(T? t) where T : struct => t switch { { } id when F() => new(1), { } id => new((Oi)(object)id), null => default };
    static Pg P5(string? t) => t switch { { } id when F() => new(1), { } id => new(id, 1), null => default };
    static Pg P6(object? t) { switch (t) { case string id when F(): return new(1); case string id: return new(id); } return default; }
    static Pg P7(object? t) { Pg r; int q = P(); if (t == null) r = new(q); else r = default; return r; }
    static bool F() => false;
    static int P() => 1;
}
