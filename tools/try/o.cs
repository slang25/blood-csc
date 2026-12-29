using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;

public class AD : IAsyncDisposable { public ValueTask DisposeAsync() => default; public int N; }
public class AE : IAsyncDisposable { ValueTask IAsyncDisposable.DisposeAsync() => default; public int N; }
public struct SD : IAsyncDisposable { public ValueTask DisposeAsync() => default; public int N; }
public struct SE : IAsyncDisposable { ValueTask IAsyncDisposable.DisposeAsync() => default; public int N; }
public class PD { public Task DisposeAsync(int x = 3, params int[] r) => Task.CompletedTask; }
public class PI { public Task<int> DisposeAsync() => Task.FromResult(1); }
public class Seq { public En GetAsyncEnumerator(CancellationToken t = default) => new En(); }
public class En { public int Current => 1; public Task<bool> MoveNextAsync(int k = 1) => Task.FromResult(false); public ValueTask DisposeAsync() => default; }
public class Seq2 { public En2 GetAsyncEnumerator() => new En2(); }
public struct En2 { public int Current => 1; public ValueTask<bool> MoveNextAsync() => default; }
public class Seq3 { }
public static class SeqX { public static En2 GetAsyncEnumerator(this Seq3 s) => new En2(); }
public class Seq4 { public En4 GetAsyncEnumerator() => new En4(); }
public class En4 : IAsyncDisposable { public string Current => ""; public ValueTask<bool> MoveNextAsync() => default; ValueTask IAsyncDisposable.DisposeAsync() => default; }
public struct Seq5 : IAsyncEnumerable<int> { IAsyncEnumerator<int> IAsyncEnumerable<int>.GetAsyncEnumerator(CancellationToken t) => throw null!; }

public class O
{
    int _n;
    Task<int> F(int x) => Task.FromResult(x);
    Task G() => Task.CompletedTask;
    IAsyncEnumerable<int> E1() => throw null!;
    IAsyncEnumerable<(int a, string b)> E2() => throw null!;

    public async Task U1() { await using (var a = new AD()) { Console.WriteLine(a.N); } }
    public async Task U2() { await using var a = new AD(); Console.WriteLine(a.N); }
    public async Task U3() { await using var a = new AE(); await using var b = new SD(); await G(); Console.WriteLine(a.N + b.N); }
    public async Task U4() { await using (new SE()) Console.WriteLine(); }
    public async Task U5(SD? s) { await using (s) { await G(); } }
    public async Task U6() { await using var p = new PD(); Console.WriteLine(p); }
    public async Task<int> U7() { await using var p = new PI(); return await F(2); }
    public async Task U8<T>(T t) where T : IAsyncDisposable { await using (t) { Console.WriteLine(); } }
    public async Task U9<T>(T t) where T : class, IAsyncDisposable { await using var x = t; Console.WriteLine(x); }
    public async Task U10(AD a) { await using (a.ConfigureAwait(false)) { Console.WriteLine(a.N); } }
    public async Task U11(AD a) { await using var _ = a.ConfigureAwait(false); await G(); }
    public async Task U12() { await using (AD a = new(), b = new()) { Console.WriteLine(a.N + b.N); } }
    public async Task U13(IAsyncDisposable d) { for (int i = 0; i < 3; i++) { await using (d) { if (i == 1) continue; if (i == 2) return; Console.WriteLine(i); } } }
    public async Task U14() { await using (AD a = null!) { Console.WriteLine(1); } }
    public async Task U15() { using var q = new System.IO.MemoryStream(); await using var a = new AD(); Action l = () => Console.WriteLine(a.N); l(); }

    public async Task V1() { await foreach (var x in E1()) Console.WriteLine(x); }
    public async Task<int> V2() { await foreach (var x in E1()) { if (x == 1) continue; if (x == 2) break; if (x == 3) return x; await F(x); } return 0; }
    public async Task V3(CancellationToken t) { await foreach (var x in E1().WithCancellation(t)) Console.WriteLine(x); }
    public async Task V4() { await foreach (var x in E1().ConfigureAwait(false)) Console.WriteLine(x); }
    public async Task V5() { await foreach (var x in new Seq()) Console.WriteLine(x); }
    public async Task V6() { await foreach (var x in new Seq2()) Console.WriteLine(x); }
    public async Task V7() { await foreach (var x in new Seq3()) Console.WriteLine(x); }
    public async Task V8() { await foreach (object x in new Seq4()) Console.WriteLine(x); }
    public async Task V9() { await foreach (var x in new Seq5()) Console.WriteLine(x); }
    public async Task V10() { await foreach (var (a, b) in E2()) Console.WriteLine(b + a); }
    public async Task V11() { await foreach (var x in E1()) { Action l = () => Console.WriteLine(x); l(); await G(); } }
    public async Task V12<T>(T t) where T : IAsyncEnumerable<int> { await foreach (long x in t) Console.WriteLine(x + _n); }
    public async Task V13() { await foreach (var x in E1()) await foreach (var y in E1()) Console.WriteLine(x + y); }
    public async Task V14(Task<IAsyncEnumerable<int>> s) { await foreach (var x in await s) { try { await F(x); } finally { await G(); } } }
}
