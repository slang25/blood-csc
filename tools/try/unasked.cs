using System; using System.Threading.Tasks;
public class Q<T> { public T Get() => default; public T V; public Span<int> Sp() => default; public T this[int i] => default; public Q<T> N; }
public static class P {
 public static void A<T>(Q<T> q) { q?.Get(); q?.Sp(); }
 public static void B<T>(Q<T> q) { Action a = () => q?.Get(); a(); }
 public static void C<T>(Q<T> q) => q?.Get();
 public static void D<T>(Q<T> q) { for (q?.Get(); ; q?.Get()) { break; } }
 public static async Task E<T>(Q<T> q) { await Task.Yield(); q?.Get(); }
 public static async Task F<T>(Q<T> q) => q?.Get();
 public static void G<T>(Q<T>[] q) { q[0]?.Get(); Func<Task> f = async () => q[1]?.Get(); f(); }
 public static T R<T>(T a, T b) { var c = a ?? b; a ??= b; return a ?? c; }
}
