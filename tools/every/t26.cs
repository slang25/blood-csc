#nullable enable
using System; using System.Collections.Generic; using System.Linq;
class S { public string? N; public string M = ""; }
class P {
 static void B1<K, V>(K k, V v, Func<K, V> f) where K : notnull { }
 static void B2<K, V>(K k, V v, Func<K, V> f) where V : notnull { }
 static void B3<K>(K k, Action<List<K>> f) where K : notnull { }
 static void B4<K>(K k, Func<List<K>> f) where K : notnull { }
 static void B5<K>(K k, Action<K, int> f, Func<K> g) where K : notnull { }
 static void B6<K>(K? k, Action<K> f) where K : notnull { }
 static void B7<K>(K k, Action<K?> f) where K : notnull { }
 static void M(string? q, string z, S s, List<string?> l, Dictionary<string, string?> d) {
  B1(q, z, x => "");
  B1(z, q, x => "");
  B2(q, z, x => "");
  B2(z, q, x => "");
  B1(q, q, x => x);
  B3(q, x => { });
  B4(q, () => new List<string>());
  B4(q, () => new List<string?>());
  B5(q, (a, i) => { }, () => "");
  B6(q, x => { });
  B7(q, x => { });
  B1(s.N, z, x => "");
  if (z == null) { B1(z, "", x => ""); }
  if (q != null) { B1(q, "", x => ""); }
  z = q; B1(z, "", x => "");
  B1<string?, string>(q, "", x => "");
  l.ToDictionary(x => x);
  l.ToDictionary(x => x, x => x);
  l.ToDictionary(x => x ?? "", x => x);
  l.GroupBy(x => x).ToDictionary(g => g.Key, g => g.Count());
  l.GroupBy(x => x).ToDictionary(g => g.Key!, g => g.Count());
  l.ToLookup(x => x);
  var r = l.ToDictionary(static x => { return x; }, (x) => 1);
 }
}
