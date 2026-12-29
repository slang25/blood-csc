using System;
using System.Collections.Generic;
#nullable enable
class Ty { }
class A<T> where T : struct {
    static Ty? P1(T? t) => t switch { { } id when typeof(T) == typeof(int) => M((int)(object)id), { } id => M((long)(object)id), null => null };
    static Ty? P2(T? t) => t switch { { } id when typeof(T) == typeof(int) => M(id), { } id => M(id), null => null };
    static Ty? P3(int? t) => t switch { { } id when id > 3 => M(id), { } id => M(id), null => null };
    static Ty? P4(string? t) => t switch { { } id when id.Length > 3 => M(id), { } id => M(id), null => null };
    static Ty M(object o) => new Ty();
}
class B {
    static Func<object[], T>? Make<T>(int i) => null;
    static Func<object[], T> Get<T>(int? c) { var q = c is null ? (_ => default(T)!) : Make<T>(c.Value); return q!; }
    static Func<object[], T> Get2<T>(int? c) { var q = c is null ? Make2<T>(1) : (_ => Default<T>()); return q; }
    static Func<object[], T> Get3<T>(int? c) => c is null ? Make2<T>(1) : _ => Default<T>();
    static Func<object[], string> Get4(int? c) => c is null ? Make2<string>(1) : _ => "";
    static Func<object[], T> Make2<T>(int i) => _ => default(T)!;
    static T Default<T>() => default!;
}
