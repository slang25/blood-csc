using System; using System.Collections.Generic; using System.Threading.Tasks;
class C { } class C2 { } class C3 { } struct S4 { }
static class X { public static E GetEnumerator(this C _) => new E(); public static E2 GetEnumerator(this C2 _) => new E2(); public static IEnumerator<T> GetEnumerator<T>(this (T a, T b) t) { yield return t.a; yield return t.b; } public static IEnumerator<int> GetEnumerator(this object o, int n = 3) { for (int i = 0; i < n; i++) yield return i; } public static AE GetAsyncEnumerator(this C3 c) => new AE(); }
class E { public int Current { get; private set; } public bool MoveNext() => Current++ != 3; }
struct E2 : IDisposable { public int Current { get; private set; } public bool MoveNext() => Current++ != 2; void IDisposable.Dispose() { Console.Write("D"); } }
class AE { public int Current { get; private set; } public Task<bool> MoveNextAsync() => Task.FromResult(Current++ != 3); public Task DisposeAsync() { Console.Write("d"); return Task.CompletedTask; } }
class P
{
    static async Task Main()
    {
        foreach (var x in new C()) Console.Write(x);
        foreach (var x in new C2()) { Console.Write(x); Func<int> f = () => x; Console.Write(f()); }
        foreach (var x in ("a", "b")) Console.Write(x);
        foreach (long x in new S4()) Console.Write(x);
        await foreach (var x in new C3()) Console.Write(x);
        foreach (var (a, b) in new Dictionary<int, string> { [1] = "q" }) Console.Write(a + b);
    }
    static IEnumerable<int> It(IEnumerable<int> q) { foreach (var x in new C()) { try { yield return x; } finally { Console.Write("f"); } } }
}
