#nullable enable
using System; using System.Collections.Generic; using System.Linq;
class S { public string? N; public string M = ""; }
class P {
 static K R1<K>(List<S> l, Func<S, K> f) => throw null!;
 static K R2<K>(List<S> l, Func<S, K> f) where K : notnull => throw null!;
 static K R3<K>(List<S> l, Func<S, K> f) where K : class => throw null!;
 static K R4<K>(List<S> l, Func<S, K> f) where K : class? => throw null!;
 static K R5<K>(List<S> l, Func<S, K> f) where K : IComparable => throw null!;
 static void A1<K>(K k, Action<K> f) { }
 static void A2<K>(K k, Action<K> f) where K : notnull { }
 static void A3<K>(K k, Action<K> f) where K : class { }
 static void A5<K>(K k, Action<K> f) where K : IComparable { }
 static void M(List<S> l, string? q, string z, object? o) {
  R1(l, e => (string)e.N);
  R1(l, e => e.N);
  R2(l, e => (string)e.N);
  R2(l, e => e.N);
  R2(l, e => q);
  R3(l, e => e.N);
  R4(l, e => e.N);
  R5(l, e => e.N);
  R2(l, e => { return e.N; });
  R2(l, e => e.N ?? q);
  R2(l, e => e.N?.Length);
  R2(l, e => o as string);
  A1(q, x => { });
  A2(q, x => { });
  A3(q, x => { });
  A5(q, x => { });
  A2(q, (x) => { });
  A2(q, (string x) => { });
  A2(q, (string? x) => { });
  A2(q, delegate { });
  A1(null, (string x) => { });
  A2(z, x => { });
 }
}
