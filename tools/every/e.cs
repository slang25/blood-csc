using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
class P { public int A { get; } public readonly int F = 1; public int I { get; init; } public static readonly int S = 2; public const int K = 3; public int W { set { } } public int Q { get; private set; } public event Action E; }
struct V { public int X; public int Y { get; set; } }
interface IShape { double Area(); string Name { get; } }
class Sq : IShape { public double Area() => 1; }
abstract class Ab { public abstract void M(); }
class E1 {
    V v; V Pv { get; set; } readonly V rv;
    async Task T() { await Task.Yield(); }
    int NoReturn(bool b) { if (b) return 1; }
    async Task Many() { T(); int x = 1; x = x; var y = T().Result; }
    void Over() { int a = int.MaxValue + 1; byte b = 300; byte c = (byte)300; int d = 1 / 0; int e = checked(int.MaxValue * 2); short s = 40000; uint u = -1; float f = 1.5; }
    void Assign(P p, List<V> l, V[] arr) {
        p.A = 1; p.F = 2; p.I = 3; P.S = 4; P.K = 5; Pv.X = 1; rv.X = 2; l[0].X = 1; arr[0].X = 1; p.Q = 4; int z = p.W; p.E(); p.E = null; 5 = 6; Assign = null; this = null; "a".Length = 3; l.Count++;
        foreach (var q in l) { q.X = 1; }
        foreach (var i in new[] { 1 }) { i = 2; i++; }
        using (var s = new System.IO.MemoryStream()) { s = null; }
    }
    void Calls(P p) { Calls(); Calls(1); Calls(p, p); p.Foo(); Foo(); new Ab(); new P(1); new IShape(); string s = 1; int n = "a"; int m = null; bool b = 1; if (1) { } while ("a") { } object o = new Unknown(); var vv; var w = null; }
    void Dup(int a) { int a = 1; int b; int b; { int b = 1; } }
    void Flow() { int x; Console.WriteLine(x); return; Console.WriteLine(1); }
    void Sw(int i) { switch (i) { case 1: Console.WriteLine(); case 2: break; case 2: break; } }
    void Lam() { Func<int, int> f = x => "a"; Action a = () => 1; Func<int> g = () => { }; f(1, 2); f("a"); var l = new[] { 1, 2 }.Select(x => x.Foo); var k = new List<int>().Where(x => x); }
    static void St() { v = new V(); Lam(); this.Lam(); }
    void Ops(P p) { var a = p + 1; var b = !p; var c = p == 1; var d = "a" - 1; p++; bool e = 1 && 2; string s = p; P q = (P)1; var r = p as int; var t = p is string; }
    void G<T>() where T : struct { G<string>(); G(); List<int> l = new List<string>(); Dictionary<int> dd; int? n = 1; int m = n; }
    int Dup2() => 1; int Dup2() => 2;
    void Aw() { await T(); }
    async void Aw2() { await 1; }
    void Th() { throw 1; throw new P(); try { } catch (P) { } }
    void Br() { break; continue; goto x; }
    string Interp(string s) => $"{s.Foo} {undefined}";
    void Refs() { int i = 0; R(i); R(ref 1); R(out i); }
    void R(ref int x) { }
    void Pat(object o) { if (o is int i) { } i = 1; var r = o switch { 1 => "a", _ => 2 }; var s = o switch { string x => 1 }; }
    void Null(string? s) { }
}
class D : Sq, Missing { override void X() { } public override string ToString() => 1; }
sealed class Se { } class Sd : Se { }
static class Sc { void M() { } public int F; }
class Ct { public Ct(int x) { } } class Cu : Ct { }
