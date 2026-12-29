using System; using System.Collections.Generic; using System.Linq;
class Q<T> { public T Get() => default; public T V; public Span<int> Sp() => default; public void Go() { } }
struct S { public int I; }
static class P {
 static void A<T>(Q<T> q) { q?.Get(); }
 static void B<T>(Q<T> q) { Action a = () => q?.Get(); a(); }
 static void C<T>(Q<T> q) => q?.Get();
 static void D<T>(Q<T> q) { for (q?.Get(); ; q?.Get()) { break; } }
 static void E<T>(Q<T> q) { var x = q?.Get(); }
 static void F<T>(Q<T> q) { var x = q?.Sp(); q?.Sp(); }
 static void G<T>(Q<T> q) { var x = q?.Get; }
 static void H<T>(Q<T> q) { var x = q?.Go(); }
 static void I<T>(Q<T> q) { q.Go()?.ToString(); }
 static void J<T>(Q<T> q) { null?.ToString(); }
 static void K<T>(Q<T> q) { q.Go?.ToString(); }
 static void L(int a) { a ??= 1; S s = default; s ??= s; }
 static void M(string a) { a ??= 1; var b = a ?? 1; var c = a ?? (() => 1); }
 static void N(int? a) { var c = (() => 1) ?? a; var d = L ?? a; var e = default ?? a; }
 static unsafe void O(int* a) { var c = a?.ToString(); var d = a ?? a; }
 static void R<T>(T a, T b) { var c = a ?? b; a?.ToString(); a ??= b; }
 static void U<T>(T a) where T : struct { a?.ToString(); var x = a ?? a; }
 static void V(DateTime d) { Console.WriteLine(d?.Year); Console.WriteLine(DateTime.Now?.Year.ToString()); }
 static void W(Guid d, bool b) { if (d ?? b) { } string s = d?.ToString() ?? ""; }
}
