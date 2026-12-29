using System;
using System.Collections.Generic;
using System.Threading.Tasks;
#nullable enable
class Certs { public void Add(Certs c) { } }
class U {
    Action<Certs>? _cb; Action<Certs>? Prop { get; set; }
    U Use(Action<Certs>? cb) { _cb = cb; return this; }
    public U A(Certs? c) => Use(c is null ? null : x => x.Add(c));
    public U B(Certs? c) => Use(c is not null ? x => x.Add(c) : null);
    public U C(Certs? c) => Use(c is null ? default : x => x.Add(c));
    public U D(Certs? c) => Use(c is null ? _cb : x => x.Add(c));
    public U E(Certs? c) { Action<Certs>? q = c is null ? null : x => x.Add(c); q!(null!); return this; }
    public U F(Certs? c) { _cb = c is null ? null : x => x.Add(c); return this; }
    public U G(Certs? c) { Prop = c is null ? null : x => x.Add(c); return this; }
    public Action<Certs>? H(Certs? c) => c is null ? null : x => x.Add(c);
    public U(Certs c, Action<Certs>? d) { Action<Certs>? z = null; if (d is null) z = x => x.Add(c); Use(z); 
        Action<Certs>? z2 = d; if (c != null) z2 = x => { d?.Invoke(x); x.Add(c); }; Use(z2); }
}
class Fac { }
delegate Fac? Factory(Certs c, string? s, bool b);
class V {
    void S(string? s) { bool T(string? q, out string? o) { o = s; return true; } T("", out var z); Comp(typeof(int), a: static (_, c) => c, b: 1); }
    void Comp(Type t, Func<Certs, Fac, Fac> a, int b) { }
    void K(Certs ty, Certs? nullable, Func<Certs, Fac, Fac>? w) {
        Factory f = (o, m, r) => { var i = (o, m); return w?.Invoke(o, null!); };
        New((o, m, r) => { ty.Add(o); return null; });
        New((o, m, r) => ty is null ? null : new Fac());
        var x = new Mapping(ty, (o, m, r) => { nullable!.Add(o); return null; }) { P = 1 };
    }
    void New(Factory f) { }
}
class Mapping { public Mapping(Certs c, Factory f) { } public int P; }
class Hs<T>(Func<ICollection<KeyValuePair<string, string?>>, T>? convert = null) where T : ICollection<KeyValuePair<string, string?>> {
    async Task W(T value) { foreach (var kv in value) { await Task.Delay(1); Console.WriteLine(kv.Key + kv.Value + convert); } }
}
class Hs2<T> where T : List<KeyValuePair<string, string?>> {
    async Task W(T value) { foreach (var kv in value) { await Task.Delay(1); Console.WriteLine(kv.Key + kv.Value); } }
    IEnumerable<string> X(T value) { foreach (var kv in value) { yield return kv.Key + kv.Value; } }
}
partial class Pa { private partial bool Gen(int action, string keyword, ref object? value); partial void Q(string? a); }
#nullable disable
partial class Pa { private partial bool Gen(int action2, string keyword2, ref object value2) => true; partial void Q(string b) { } }
#nullable enable
class La { Action<Certs>? f; void M(Certs c) { var q = f; if (q is null) q = o => o.Add(c); q(c); var r = q; var z = (Certs k) => { }; if (r != null) z = o => o.Add(c); z(c);
   var (a, b) = (f, 1); if (b > 0) a = o => o.Add(c); foreach (var l in new List<Action<Certs>>()) { } } }
