#nullable enable
using System; using System.Collections.Generic; using System.Linq;
class P<T> {
 static IEnumerable<object> A(T t) { yield return t; }
 static IEnumerable<object> B(IEnumerable<T> t) { foreach (var x in t) yield return x; }
 static IEnumerable<object> C(IEnumerable<T> t) { foreach (T x in t) yield return x; }
 static IEnumerable<object> D(IEnumerable<T> t) { foreach (object x in t) yield return x; }
 static IEnumerable<object> E(IEnumerable<T> t) { var y = t.First(); yield return y; object z = y; z.ToString(); }
 static object F(T t) { return t; }
 static IEnumerable<string> G(string? t) { yield return t; yield return null; }
 static object H(IEnumerable<T> t) { foreach (var x in t) return x; return ""; }
 static void I(IEnumerable<T> t) { foreach (var x in t) { x.ToString(); object o = x; Q(x); } } static void Q(object o) { }
}
