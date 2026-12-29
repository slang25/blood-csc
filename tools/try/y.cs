using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
public class B0<T> {
    public virtual int M(T x, ref int y) => 1;
    public virtual U G<U>(U u, T t) => u;
    public virtual int P { get => 1; set { } }
    public int N(int x) => x;
    public virtual ref int R(in int q) => throw null!;
    public virtual void V(out int z, params int[] w) { z = 1; }
    public virtual IEnumerable<T> All(T[] a) { yield return a[0]; }
}
public class D0 : B0<string> {
    public override int M(string x, ref int y) { Func<int> f = () => { int k = 2; return base.M("a", ref k) + base.N(k); }; return f(); }
    public override U G<U>(U u, string t) { Func<U> f = () => base.G(u, t) ; Func<int> g = () => base.G(1, t); return g() > 0 ? f() : u; }
    public override int P { get { int q = 1; Action a = () => { base.P = q; base.P += 2; base.P++; }; a(); return base.P; } set { Action b = () => base.P = value; b(); } }
    public override ref int R(in int q) { int z = q; Action a = () => { base.R(z) = 4; base.R(in z)++; }; a(); return ref base.R(in q); }
    public override void V(out int z, params int[] w) { z = 1; int k = 0; Action a = () => { base.V(out k, 1, 2); Action<int> c = x => base.V(out x); c(k); }; a(); }
    public override IEnumerable<string> All(string[] a) { foreach (var x in base.All(a)) yield return x; Func<int, int> f = base.N; yield return f(base.P).ToString(); Func<string> s = base.ToString!; yield return s(); }
    IEnumerable<int> I1() { yield return base.GetHashCode(); }
    IEnumerable<int> I2(int n) { for (int i = 0; i < n; i++) { if (i == 3) yield break; yield return i; } }
    IEnumerator<int> I3(int n) { try { yield return 1; using (var e = I2(n).GetEnumerator()) while (e.MoveNext()) yield return e.Current; } finally { Console.WriteLine(n); } }
    IEnumerable I4() { yield return "a"; yield return 3; object o = new(); lock (o) { yield return o; } }
    static IEnumerable<T> I5<T>(IEnumerable<T> a, Func<T, bool> p) where T : class { foreach (var x in a) { if (p(x)) yield return x; else foreach (var y in I5(a, z => z != x && p(z))) yield return y; } }
    static IEnumerable<(int, string)> I6(params string[] a) { int i = 0; foreach (var s in a) { switch (s.Length) { case 0: continue; case 1: yield return (i, s); break; case 2: goto default; default: yield return (i++, s + i); break; } } }
    IEnumerable<int> I7(List<int> a) { foreach (var x in a) { int y = x; Func<int> f = () => y + P; yield return f(); y++; yield return y; } }
    IEnumerable<int> I8(int a) { IEnumerable<int> L(int b) { yield return a + b; yield return P; } foreach (var x in L(3)) yield return x; static IEnumerator<int> K() { yield return 1; } using var k = K(); k.MoveNext(); yield return k.Current; }
    IEnumerable<int> I9() { try { yield return 1; try { yield return 2; } finally { Console.Write(1); } yield return 3; } finally { Console.Write(2); try { Console.Write(3); } catch (Exception e) when (e is ArgumentException) { Console.Write(e); } } }
    IEnumerable<int> J1(int? a, decimal d, DateTime t) { int b = a ?? 3; yield return b; b += (int)d; yield return b + t.Day; t = t.AddDays(1); yield return t.Day; }
    IEnumerable<int> J2() { yield break; }
    IEnumerable<int> J3() { throw new Exception(); yield return 1; }
    IEnumerable<int> J4(int[] a) { for (int i = 0; ; i++) { ref int r = ref a[i]; r++; yield return a[i]; } }
    IEnumerable<int> J5() { while (true) { int x = P; do { yield return x--; } while (x > 0); } }
    IEnumerable<int> J6(int[] a) { a[P] += 2; yield return a[1]; var (x, y) = (a[2], a[3]); yield return x; yield return y; string s = $"{x}{y}"; yield return s.Length; }
    IEnumerable<int> J7(object o) { if (o is string { Length: > 3 } s) { yield return s.Length; } else if (o is int i and > 3) { yield return i; } yield return o switch { int k => k, _ => 0 }; }
}
public struct S0 {
    public int A;
    public override string ToString() => "";
    public IEnumerable<int> M(int k) { yield return A; A = k; yield return A; yield return base.GetHashCode(); yield return ToString().Length; }
    public IEnumerator<int> GetEnumerator() { yield return A; A++; yield return A; }
}
public class C0<T> : IEnumerable<T> {
    T[] a = null!;
    public IEnumerator<T> GetEnumerator() { foreach (var x in a) yield return x; }
    IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();
    public IEnumerable<KeyValuePair<T, U>> Z<U>(IEnumerable<U> b) where U : struct { using var e = b.GetEnumerator(); foreach (var x in this) { if (!e.MoveNext()) yield break; yield return new(x, e.Current); } }
    public static IEnumerable<T> Q { get { yield return default!; } }
}
