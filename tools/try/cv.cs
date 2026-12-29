using System;
using System.Collections.Generic;
using System.Threading.Tasks;
#nullable enable
class Item<T> { public T Value = default!; }
struct SItem<T> { public T Value; }
class Batch<T> { }
class W {
    private sealed class Run<T> {
        int n;
        async ValueTask<bool> Fill(Batch<T> batch, int size) {
            var array = Reserve(batch, size); var a2 = Res2(batch); var a3 = Res3(batch);
            var n = 0;
            var more = true;
            try { while (n < size && (more = await Next().ConfigureAwait(false))) { array[n++].Value = default!; a2.Value = default!; a3[0].Value = default!; } } catch (Exception) { more = false; }
            return !more;
        }
        ValueTask<bool> Next() => default;
        static Item<T>[] Reserve(Batch<T> b, int size) => null!;
        static Item<T> Res2(Batch<T> b) => null!;
        static SItem<T>[] Res3(Batch<T> b) => null!;
    }
    static List<R> Par<T, R>(Func<T, R> f) => null!;
    static bool Try<T>(out T r) { r = default!; return true; }
    IEnumerable<T> P<T>() {
        var results = Par((int reader) => Try<T>(out var record) ? (true, record) : (false, default(T)!));
        foreach (var (ok, record) in results) if (ok) yield return record;
    }
    void Q(int a, int b, bool f) {
        var x = f ? (a, b) : (a, 2); Action g = () => x.ToString();
        var y = f ? (a, b) : (b, a); Action h = () => y.ToString();
        var z = f switch { true => (a, b), false => (a, 2) }; Action i = () => z.ToString();
        var w = new[] { (a, b), (a, 2) }; Action j = () => w.ToString();
        Func<int, int> k = null!; var l = Par((int q) => { if (f) return (a, b); return (a, 3); });
        (int c, int d) t = (1, 2); var u = f ? t : (a, b); Action m = () => u.ToString();
    }
}
