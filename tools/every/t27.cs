#nullable enable
using System; using System.Collections.Generic; using System.Linq; using System.Threading; using System.Threading.Tasks;
abstract class A0 { public abstract IAsyncEnumerable<object> H(object r); public abstract IEnumerable<object> I(object r); }
abstract class A1<T> : A0 { public abstract IAsyncEnumerable<T> G(T r); public abstract IEnumerable<T> J(T r); }
abstract class A2<Q, T> : A1<T> where Q : class {
 public override async IAsyncEnumerable<object> H(object r) { await foreach (var item in G((T)r)) { yield return item; } }
 public override IEnumerable<object> I(object r) { foreach (var item in J((T)r)) { yield return item; } }
}
class JT { } class JO : JT, IDictionary2 { public IEnumerator<KeyValuePair<string, JT?>> GetEnumerator() => throw null!; public void Add(string k, JT v) { } }
interface IDictionary2 { }
abstract class Conv { public abstract ValueTask WriteAsObject(bool async, object? v); }
abstract class Conv<T> : Conv {
 public abstract ValueTask WriteAsync(object w, T value, CancellationToken c = default); public abstract void Write(object w, T value);
 public abstract ValueTask WriteAsync2(object w, [System.Diagnostics.CodeAnalysis.DisallowNull] T value, CancellationToken c = default);
 public override ValueTask WriteAsObject(bool async, object? value) { if (async) return WriteAsync("", (T)value, default); Write("", (T)value); return new(); }
 public ValueTask W3(bool async, object? value) { if (async) return WriteAsync2("", (T)value, default); return new(); }
}
partial class Log {
 public static partial void Raise(string topic, string type, string e);
 public static partial void Raise(global::System.String topic, string type, global::System.String? e) { }
}
interface IL { void L<S>(S s, Exception? e, Func<S, Exception?, string> f); } interface IL<out T> : IL { }
class P {
 sealed class FL<T>() : FL(x => x), IL<T>;
 class FL(Func<int, int> f) : IL { public void L<S>(S s, Exception e, Func<S, Exception, string> g) { f(1); } }
 static void M(JO o) {
  foreach (KeyValuePair<string, JT> c in o) { o.Add(c.Key, c.Value); if (c.Value != null) o.Add("", c.Value); o.Add("", c.Value); }
  foreach (KeyValuePair<string, JT?> c in o) { o.Add(c.Key, c.Value); }
  foreach (var c in o) { o.Add(c.Key, c.Value); }
  KeyValuePair<string, JT> d = new KeyValuePair<string, JT?>("", null); o.Add("", d.Value);
 }
 static bool Try<T>(out T? r) { r = default; return true; }
 static IEnumerable<R> En<R>(Func<int, R> f) => throw null!;
 static IEnumerable<T> Pa<T>() { var q = En(x => Try<T>(out var r) ? (true, r) : (false, default(T))); return Mapped(q); static IEnumerable<T> Mapped(IEnumerable<(bool Ok, T Rec)> z) => throw null!; }
 static IEnumerable<T> Pb<T>() { var q = En(x => (true, default(T))); return Mapped(q); static IEnumerable<T> Mapped(IEnumerable<(bool Ok, T Rec)> z) => throw null!; }
 static IEnumerable<T> Pc<T>() { var q = En(x => (true, default(T))); return Mapped2(q); }
 static IEnumerable<T> Pd<T>(IEnumerable<(bool, T?)> q) { return Mapped2(q); }
 static IEnumerable<T> Mapped2<T>(IEnumerable<(bool Ok, T Rec)> z) => throw null!;
}
