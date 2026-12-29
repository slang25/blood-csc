#nullable enable
using System; using System.Linq; using System.Collections.Generic; using System.Collections.Immutable; using System.Threading; using System.Text;
sealed class PH<T> : HashSet<T> { public static PH<T> GetInstance() => new PH<T>(); }
sealed class AB<T> { public static AB<T> GetInstance() => new AB<T>(); public static AB<T> GetInstance(int n, T fillWithValue) => new AB<T>(); public void Add(T item) { } public void AddRange(ImmutableArray<T> items) { } 
 public T this[int i] { get => default!; set { } } public int Count { get; set; } public ImmutableArray<T> ToImmutableAndFree() => default; }
class Sect { public Sect? Tree; public string? S; }
enum Alg { None = 0, Sha1 = 1, B = 2, C = 3 }
[Flags] enum Fl { None = 0, A = 1, B = 2, AB = 3 }
class A {
 void M1(Sect o) { var p = PH<Sect>.GetInstance(); var tree = o.Tree; p.Add(tree); }
 void M2(Sect o) { var p = AB<Sect>.GetInstance(); p.Add(null); p.Add(o); }
 void M3(Sect o) { var p = AB<Sect>.GetInstance(1, fillWithValue: null); p[0] = o; }
 void M4(Sect? q) { var p = AB<(string, int)>.GetInstance(); p.Add((q?.S, 1)); }
 void M5(Sect o) { var p = AB<(string a, int b)>.GetInstance(); p.Add((o.S, 1)); }
 void M5b(Sect o, AB<(string a, int b)>? p) { p?.Add((o.S, 1)); }
 void M6(ImmutableArray<Sect> q) { var p = AB<Sect?>.GetInstance(); p.AddRange(q); }
 ImmutableArray<Sect> M7() { var p = AB<Sect?>.GetInstance(); W(p); return p.ToImmutableAndFree(); }
 void W(AB<Sect> q) { }
 Sect? lazy; static Sect U = new(); Sect? Bind() => null;
 void M8() { Interlocked.CompareExchange(ref lazy, Bind(), U); }
 void M9() { if (ReferenceEquals(lazy, U)) { Interlocked.CompareExchange(ref lazy, Bind(), U); } }
 void M10(List<Sect> l) { l.ToDictionary(e => (IComparable)Get(e), e => e.S); }
 void M10b(List<Sect> l) { l.ToImmutableDictionary(e => (IComparable)Get(e), e => e.S); }
 IComparable? Get(Sect? s) => null;
 void Q1(string? s) { D1(s); D2(s); D3(s); D4(s); }
 void D1(string s, Alg a = Alg.Sha1, Alg b = Alg.None, Alg c = (Alg)7) { } void D2(string s, Fl a = Fl.AB, Fl b = Fl.A | Fl.B, Fl d = (Fl)8, Fl e = (Fl)9) { }
 void D3(string s, Alg? a = Alg.Sha1, Alg? b = null, int? c = 3, string d = "a\"b\n", char e = 'x', float f = 1.5f, double g = 2, decimal h = 3.0m, long i = 4) { }
 void D4(string s, DayOfWeek a = DayOfWeek.Friday, StringComparison c = (StringComparison)99, bool x = true, AttributeTargets t = AttributeTargets.All, AttributeTargets u = AttributeTargets.Class | AttributeTargets.Enum) { }
}
struct St { public readonly void M(string s) { } public readonly string P { get => ""; } public readonly int this[string s] => 1; public int this[string s, int b] { readonly get => 1; set { } } public int this[string s, long b] { get => 1; }
 void X(string? s) { M(s); _ = this[s]; } void Y(string? s) { _ = this[s, 1]; } void Y2(string? s) { this[s, 1] = 2; } void Y3(string? s) { _ = this[s, 1L]; } }
readonly struct Sr { public void M(string s) { } public int this[string s] => 1; void X(string? s) { M(s); } void Z(string? s) { _ = this[s]; } }
