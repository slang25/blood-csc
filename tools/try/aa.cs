using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.Threading;
using System.Threading.Tasks;

public class N<U>
{
    int _n; string _s = "";
    Task<int> F(int x) => Task.FromResult(x);
    Task G() => Task.CompletedTask;

    public async IAsyncEnumerable<int> A1() { yield return 1; }
    public async IAsyncEnumerable<int> A2() { await G(); yield return 1; await G(); yield return 2; }
    public static async IAsyncEnumerable<string> A3(int n) { for (int i = 0; i < n; i++) { await Task.Yield(); yield return i.ToString(); } }
    public async IAsyncEnumerator<int> A4(int n) { while (n > 0) { yield return n--; if (n == 5) yield break; } }
    public async IAsyncEnumerable<int> A5([EnumeratorCancellation] CancellationToken t = default) { while (!t.IsCancellationRequested) { await Task.Delay(1, t); yield return _n; } }
    public async IAsyncEnumerable<int> A6(int k, [EnumeratorCancellation] CancellationToken t, string s) { await Task.Delay(k, t); yield return s.Length; }
    public async IAsyncEnumerable<int> A7() { try { yield return 1; await G(); yield return 2; } finally { Console.WriteLine(_s); } Console.WriteLine(); }
    public async IAsyncEnumerable<int> A8() { try { yield return 1; } finally { await G(); } yield return 3; }
    public async IAsyncEnumerable<int> A9() { try { try { yield return 1; if (_n == 1) yield break; } finally { Console.WriteLine(1); } yield return 2; } finally { await G(); } }
    public async IAsyncEnumerable<int> A10() { try { try { yield return 1; } finally { await F(1); } yield return 2; } finally { Console.WriteLine(2); } }
    public async IAsyncEnumerable<U> A11(IAsyncEnumerable<U> s) { await foreach (var x in s) { yield return x; } }
    public async IAsyncEnumerable<V> A12<V>(IEnumerable<V> s, Func<V, Task<bool>> f) { foreach (var x in s) if (await f(x)) yield return x; }
    public async IAsyncEnumerable<int> A13() { await using var a = (IAsyncDisposable)null!; yield return 1; }
    public async IAsyncEnumerable<int> A14() { using var a = new System.IO.MemoryStream(); yield return a.ReadByte(); await G(); }
    public async IAsyncEnumerable<string> A15() { string a = _s; int b = 0; { string c = await Task.FromResult("x"); yield return c; a += c; } yield return a + b; }
    public async IAsyncEnumerable<int> A16() { try { await G(); } catch (Exception e) { Console.WriteLine(e); } yield return 1; }
    public async IAsyncEnumerable<int> A17() { try { await G(); } catch (Exception e) { await F(2); Console.WriteLine(e); } yield return 1; }
    public async IAsyncEnumerable<int> A18() { yield break; }
    public async IAsyncEnumerable<int> A19() { throw new Exception(); yield break; }
    public async IAsyncEnumerable<int> A20() { await G(); yield return await F(3); int x = await F(1); Func<int> l = () => x + _n; yield return l(); }
    public async IAsyncEnumerable<int> A21() { yield return 1 + await F(3); }
    public async IAsyncEnumerable<(int, string)> A22() { yield return (1, _s); await G(); yield return default; }
    public IAsyncEnumerable<int> A23(int k) { return L(k); async IAsyncEnumerable<int> L(int j) { await G(); yield return j + k; } }
    public IAsyncEnumerable<int> A24() { return L(default); static async IAsyncEnumerable<int> L([EnumeratorCancellation] CancellationToken t) { await Task.Delay(1, t); yield return 1; } }
    public async IAsyncEnumerable<int> A25() { try { try { yield return 1; } finally { try { await G(); } finally { Console.WriteLine(); } } } finally { Console.WriteLine(5); } }
    public async IAsyncEnumerable<int> A26() { lock (_s) { Console.WriteLine(); } await foreach (var a in A1()) { await foreach (var b in A2()) { if (a == b) continue; yield return a + b; } } }
}
public struct NS
{
    int _n;
    public async IAsyncEnumerable<int> B1() { await Task.Yield(); yield return _n; }
    public async IAsyncEnumerable<int> B2(int k) { _n = k; yield return _n; }
    public async IAsyncEnumerator<int> B3(int k) { yield return _n + k; }
}
