using System; using System.Linq; using System.Collections.Generic;
#nullable disable
class S {
  int k; static int sk;
  class P { public int A; public string B; public int[] C; public P Q; }
  object a(List<P> l) => from p in l select p.A;
  object b(List<P> l) => from p in l select p;
  object c(List<P> l) => from p in l where p.A > 3 select p;
  object d(List<P> l, int z) => from p in l where p.A > z orderby p.A, p.B descending select p.B + k;
  object e(IEnumerable<object> l) => from P p in l orderby p.B descending select p.A;
  object f(List<P> l) => from p in l group p by p.A;
  object g(List<P> l) => from p in l group p.B by p.A into q where q.Count() > 1 select q.Key;
  object h(List<P> l) => from p in l from c in p.C select c + p.A;
  object i(List<P> l) => from p in l from c in p.C where c > p.A select c;
  object j(List<P> l) => from p in l let x = p.A * 2 let y = x + 1 where x > y select p.B + x + y;
  object m(List<P> l, List<P> r) => from p in l join q in r on p.A equals q.A select p.B + q.B;
  object n(List<P> l, List<P> r) => from p in l join q in r on p.A equals q.A into g select g.Count() + p.A;
  object o(List<P> l, List<P> r) => from p in l join q in r on p.A equals q.A into g orderby g.Count() select p;
  object q(List<P> l, List<P> r) => from p in l join P q in r on p.A equals q.A where p.B != q.B select new { p, q.B };
  object r(List<P> l) => from p in l from P c in new object[] { p } select c.A;
  object s(P p) => new { p.A, p.B, Z = p.C, p?.Q };
  int t(P p) { var x = new { p.A, W = p.B }; var y = new { A = 3, W = "s" }; y = x; return y.A + y.W.Length + x.GetHashCode(); }
  object u(List<P> l, int z) => l.Select(p => new { p, w = p.A + z }).Where(t => t.w > z).ToList();
  object v(List<P> l, int z) => from p in l let w = p.A from c in p.C let v = c * w select (Func<int>)(() => v + w + p.A + z);
  object w(List<P> l) => from p in l select new { } into e select e;
  static object x(List<P> l) { foreach (var y in from p in l where p.A > sk select new { p.A }) Console.WriteLine(y.A); return null; }
  object y(int[] a) => from i in a from j in a from k in a where i < j && j < k select new { i, j, k };
  string z(int[] a) => new { a = a.Length, b = new { c = a } }.ToString();
  struct V { public int A; public V2 I; public int M() => A; public override string ToString() => ""; } struct V2 { public int B; public int N; public int M() => B; }
  object aa(List<V> l) => from p in l where p.A > 1 && p.I.B > 2 && p.M() > 1 && p.I.M() > 3 select p.ToString() + p + p.GetHashCode();
  object ab(List<V> l) => from p in l from q in l where p.A > q.I.B && p.M() > q.I.M() select new { p.I.N, q = q.ToString(), z = (Func<int>)(() => p.M() + q.A) };
  object ac<T>(List<T> l) where T : IComparable<T> => from p in l from q in l where p.CompareTo(q) > 0 select p.ToString() + p.Equals(q);
  object ad(List<int?> l) => from p in l where p.HasValue && p > 3 select p.Value + p.GetValueOrDefault() + (p ?? 1);
  object ae(Dictionary<int, V> l) => from p in l orderby p.Key, p.Value.A group p.Value by p.Key + p.Value.M() into g let c = g.First() select c.M() + c.I.M() + g.Key;
}
