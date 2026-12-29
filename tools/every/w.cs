interface I { int this[int i] { get; set; } int Length { get; } }
class C { int A(I t) => t[^1]; int B<T>(T t) where T : I => t[^1]; int D<T>(T t) where T : class, I => t[^1];
 static void M(object x, object y) { } static void M(object x, object y, object z) { } static void M(object x, object y, object z, __arglist) { }
 void E() { M(x: 1, y: 2, z: 3); }
 T F<T>((int, System.Func<T>) a) => a.Item2(); T G<T>(System.Func<T>[] a) => a[0]();
 int H() => F((1, () => 2)) + G([() => 3]);
 string L() { var x = (a: 1, b: 2, c: 3, d: 4, e: 5, f: 6, g: 7, h: "Alice", i: 2, j: 3, k: 4, l: 5, m: 6, n: 7, o: "Bob", p: 2, q: 3); (int, int, int, int, int, int, int, int, int) y = default; return x.o + x.Item15 + x.h + y.Item8 + y.Item9 + x.Rest.Item1 + x.a; }
}
