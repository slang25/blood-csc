using System;
#nullable enable
class C {
    static object? N(object o) {
        return remap<Attribute>(null!) ?? q<Attribute>(null!) ?? (object?)w<Attribute>(null!) ?? P<Attribute>(null!);
        static T? remap<T>(T x) where T : Attribute { return x; }
        static T? w<T>(T x) where T : Attribute? { return x; }
        T? q<T>(T x) where T : Attribute { return x == o ? x : null; }
    }
    static object? P<T>(T x) where T : Attribute { Func<T, object?> f = y => y; return x; }
}
