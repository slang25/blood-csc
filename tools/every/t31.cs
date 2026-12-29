#nullable enable
using System; using System.Collections.Generic; using System.Threading.Tasks;
abstract class A2<T> {
 async IAsyncEnumerable<object> H(IAsyncEnumerable<T> r) { await foreach (var item in r) { yield return item; } }
 async IAsyncEnumerable<object> H2(IAsyncEnumerable<T> r) { await foreach (var item in r) { item.ToString(); object o = item; yield return o; } }
 async IAsyncEnumerable<string> H3(IAsyncEnumerable<string?> r) { await foreach (var item in r) { item.ToString(); string o = item; yield return o; yield return item; } }
 async IAsyncEnumerable<string> H4(string? r) { await Task.Yield(); yield return r; yield return null; }
 async IAsyncEnumerable<object> H5(T r) { await Task.Yield(); yield return r; }
 async Task<object> H6(IAsyncEnumerable<T> r) { await foreach (var item in r) { return item; } return ""; }
 async Task<object> H7(IAsyncEnumerable<T> r) { await foreach (T item in r) { return item; } return ""; }
 async Task<object> H8(IAsyncEnumerable<T> r) { await foreach (T item in r.ConfigureAwait(false)) { return item; } return ""; }
}
