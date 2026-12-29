#nullable enable
using System;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Diagnostics;
using System.Diagnostics.CodeAnalysis;
class Tab : IEnumerable { private const string NULL = null; private const string N2 = null!;
 public void Add(string a, object b, string c) { }
 public void Add(string a, object b, string c, int d) { }
 IEnumerator IEnumerable.GetEnumerator() => null!;
 static Tab M() => new Tab { { "a", NULL, NULL }, { "a", NULL, NULL, 1 }, {"b", null, null} };
 static Tab M2() => new Tab { { "a", N2, N2 }, { N2, N2, N2, 1 } };
 static void M3() { string s = NULL; string t = N2; NULL.ToString(); N2.ToString(); }
}
class Mem { string? f; 
 [Conditional("DEBUG")][MemberNotNull(nameof(f))] void A(int x) { f = ""; }
 [Conditional("DEBUG")] void B(string x) { }
 string M() { A(1); return f; }
 string M1() { B(null); return f; }
 string M2(string? s) { Debug.Assert(f != null && loc(s)); return s; bool loc([NotNullWhen(true)] string? x) => x != null; }
 void M3() { string? s = null; B(s); B(s); s.ToString(); }
 int M4() { return l(this); int l(Mem m) { Debug.Assert(m != null); A(2); return f.Length; } }
}
class Cast<T> where T : class { static readonly Func<object, bool> s = x => x != null; static readonly Func<object?, bool> s2 = x => x != null; static readonly Func<bool, object?> s3 = x => x;
 static Func<T?, bool> M() => (Func<T?, bool>)s;
 static Func<string?, bool> M2() => (Func<string?, bool>)s;
 static Func<string, bool> M3() => (Func<string, bool>)s2;
 static Func<string?, bool> M4() => s;
 static Func<bool, object> M5() => (Func<bool, object>)s3;
 static IEnumerable<object> M6(IEnumerable<string?> q) => (IEnumerable<object>)q;
 static IEnumerable<string> M7(IEnumerable<object?> q) => (IEnumerable<string>)q;
 static IEnumerable<string> M8(IEnumerable<string?> q) => (IEnumerable<string>)q;
}
class Q { ImmutableDictionary<int, string>? a; ImmutableDictionary<int, string>? b;
 void M() { var x = from t in a select t.Value; var y = from t in b!.Values select t.Length; var z = from t in b.Values select t.Length; var z2 = a.ToString(); }
 void M2() { var y = from t in b!.Values where t != null select t.Length; }
}
interface IL { bool V { get; set; } }
abstract class LS<S> { public S St = default!; public bool V { get; set; } }
abstract class Flow<S, F> where S : Flow<S, F>.ILocal where F : Flow<S, F>.AL {
 public interface ILocal { S Clone(); }
 public abstract class AL { public S Top; public bool Visited; public AL(S s) { Top = s; } }
 protected S State = default!;
 abstract protected F Get(int x); protected abstract bool Join(ref S a, ref S b); protected abstract F Start(F f);
 protected virtual bool End(F a, F b, ref S s) => false;
 bool TryC(object? node, [NotNullWhen(true)] out S? s) { if (node is not null) { VisC(node, out s); return true; } s = default; return false; }
 protected virtual void VisC(object node, out S s) { s = State.Clone(); }
 void M() { var fs = Get(1); var saved = Start(fs); var at = this.State; if (Rec(saved, fs, ref at) && fs.Visited) { fs.Visited = false; } }
 bool Rec(F saved, F cur, ref S at) { bool any = End(saved, cur, ref at); any |= Join(ref cur.Top, ref at); return any; }
}
class Dict { Dictionary<string, Func<int, int>>? d; 
 bool M(string k) { return go(k); bool go(string k) { if (ok(k) && d?.TryGetValue(k, out var c) is true) { c(1); return true; } return false; } }
 bool M2(string k) { if (d?.TryGetValue(k, out var c) is true) { c(1); return true; } if (d?.TryGetValue(k, out var e) == true) { e(1); } if (d?.TryGetValue(k, out var g) is not true) { } else g(2);  return false; }
 bool ok(string s) => true; }
class Tc { public Type? Type { get; } public static string M(Tc c) { var x = ((IConvertible)c.Type!).GetHashCode(); return c.Type.ToString(); }
 public static string M2(Tc c) { var x = ((object)c.Type!).GetHashCode(); return c.Type.ToString(); }
 public static string M3(Tc c) { var x = ((IConvertible?)c.Type)!.GetHashCode(); return c.Type.ToString(); }
 public static string M4(Tc c) { var x = ((IConvertible?)c.Type).GetHashCode(); return c.Type.ToString(); }
 public static string M5(object? c) { var x = ((string)c!).Length; return c.ToString()!; }
 public static string M6(object? c) { var x = (string)c!; return c.ToString()!; } }
