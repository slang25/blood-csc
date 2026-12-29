using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;

public class K
{
    int _n; string _s = ""; int[] _a = new int[4]; K _next = null!; static int _z;
    struct Pt { public int X; public string N; public Pt2 In; }
    struct Pt2 { public int Y; }
    Pt _p;
    Task<int> F(int x) => Task.FromResult(x);
    Task G() => Task.CompletedTask;
    ValueTask<string> H(string s) => new ValueTask<string>(s);

    public async Task A1() { await G(); }
    public async Task<int> A2() { return await F(1); }
    public async Task<int> A3(int x) { var y = await F(x); return x + y; }
    public async void A4(string s) { Console.WriteLine(s); await G(); Console.WriteLine(s); }
    public async Task A5() { }
    public async Task<int> A6() { return 5; }
    public async Task<int> A7(int x) => await F(x) + await F(x + 1);
    public async Task A8() => await G();
    public async ValueTask A9() { await H("a"); }
    public async ValueTask<string> A10() { var s = await H("a"); await G(); return s + _s; }
    public static async Task<int> A11(Task<int> t) { return await t.ConfigureAwait(false); }
    public async Task A12(int n) { for (int i = 0; i < n; i++) { await F(i); Console.WriteLine(i); } }
    public async Task A13(List<int> l) { foreach (var x in l) { await F(x); } }
    public async Task A14(int[] l) { foreach (var x in l) { await F(x); Console.WriteLine(x); } }
    public async Task<int> A15() { try { return await F(1); } finally { Console.WriteLine("f"); } }
    public async Task<int> A16() { try { await F(1); return 2; } catch (Exception e) { Console.WriteLine(e); return 3; } }
    public async Task<int> A17() { int r = 0; try { try { r += await F(1); } catch (InvalidOperationException) { } r += await F(2); } finally { _n++; } return r; }
    public async Task A18(IDisposable d) { using (d) { await G(); } }
    public async Task A19() { using var m = new System.IO.MemoryStream(); await m.WriteAsync(new byte[1], 0, 1); await m.FlushAsync(); }
    public async Task A20() { lock (this) { _n++; } await G(); }
    public async Task A21(bool b) { if (b && await F(1) > 0 || await F(2) == 3) { Console.WriteLine(); } }
    public async Task<int> A22(bool b) => b ? await F(1) : await F(2);
    public async Task<string> A23(string? s) => s ?? await H("x");
    public async Task A24() { _n = await F(1); _a[_n] = await F(2); _p.X = await F(3); _p.In.Y = await F(4); _next._p.X = await F(5); _z = await F(6); }
    public async Task A25() { _n += await F(1); _a[_n] += await F(2); _p.X += await F(3); _next._n += await F(4); _next._p.In.Y += await F(5); _z += await F(6); }
    public async Task A26(int[] a, int i) { a[i++] += await F(i); a[Q()] = a[Q()] + await F(1); }
    int Q() => 1;
    public async Task A27() { Take(_n, await F(1), _s, await H("b")); Take(Q(), Q(), _s + "x", await H("b")); }
    void Take(int a, int b, string c, string d) { }
    public async Task<T> A28<T>(Task<T> t, T u) { var r = await t; Console.WriteLine(u); return r; }
    public async Task<int> A29(object o) { return o switch { int i => await F(i), string s => s.Length, _ => await F(0) }; }
    public async Task A30() { while (true) { if (await F(1) == 2) break; if (await F(3) == 4) continue; await G(); } }
    public async Task A31() { await Task.Yield(); }
    public async Task A32() { var x = new { A = await F(1), B = _s }; Console.WriteLine(x); var y = (await F(1), await F(2)); Console.WriteLine(y); }
    public async Task A33() { Console.WriteLine($"{await F(1)} and {_n}"); Console.WriteLine($"{await H("a")}{_s}"); }
    public async Task A34() { string s = "a"; s += await H(s); Console.WriteLine(s); }
    public async Task A35(CancellationToken c = default) { c.ThrowIfCancellationRequested(); await Task.Delay(1, c); c.ThrowIfCancellationRequested(); }
    public async Task<int> A36(int x) { switch (await F(x)) { case 1: await G(); return 1; case 2: goto case 1; default: { var q = x * 2; await G(); return q; } } }
    public async Task A37() { throw new Exception(await H("m")); }
    public async Task A38() { int a = await F(1), b = await F(2); Console.WriteLine(a + b); }
    public async Task<bool> A39() => await F(1) == await F(2);
    public async Task A40(K? k) { if (k != null) { _next = k; } await (k?.G() ?? Task.CompletedTask); }
    public async Task A41() { var l = new List<int> { await F(1), await F(2) }; Console.WriteLine(l.Count); var a = new[] { await F(1), 2, await F(3) }; Console.WriteLine(a.Length); }
    public async Task<Pt3> A42() { var p = new Pt3 { X = await F(1), Y = Q() }; await G(); p.X++; return p; }
    public struct Pt3 { public int X, Y; public object O; }
    public async Task A43() { Pt3 p = default; p.X = await F(1); await G(); p.Y = p.X; Console.WriteLine(p.Y); }
}
public struct S
{
    int _x;
    public async Task<int> A() { await Task.Yield(); return _x; }
    public async Task B() { await Task.Yield(); _x++; }
    public static async Task C(S s) { await s.A(); await s.A(); }
}
public class Gen<T> where T : class
{
    T _t = null!;
    public async Task<T> A(Func<Task<T>> f) { var x = await f(); _t = x; await Task.Yield(); return _t; }
    public async Task<(T, U)> B<U>(U u, Task<T> t) => (await t, u);
}
