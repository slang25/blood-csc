using System;
#nullable enable
struct DT { } struct Oi { }
struct Pg { public Pg(DT d) { } public Pg(Oi o) { } }
class A<T> where T : struct {
    static Pg P6(T? t) => t switch { { } id when typeof(T) == typeof(DT) => new((DT)(object)id), { } id => new((Oi)(object)id), null => default };
    static Pg P7(T t) => t switch { { } id when typeof(T) == typeof(DT) => new((DT)(object)id), { } id => new((Oi)(object)id) };
    static int P8(T? t) => t switch { { } id when typeof(T) == typeof(DT) => 1, { } id => M((Oi)(object)id), null => 0 };
    static int P9(T? t) => t switch { { } id when typeof(T) == typeof(DT) => 1, { } id => N((object)id), null => 0 };
    static int Pa(T? t) => t switch { { } id when typeof(T) == typeof(DT) => N(id), { } id => M((Oi)(object)id), null => 0 };
    static int Pb(T? t) => t switch { { } id when typeof(T) == typeof(DT) => N(id), { } id => K((int)(object)id), null => 0 };
    static int M(Oi x) => 0;
    static int N(object x) => 0;
    static int K(int x) => 0;
}
