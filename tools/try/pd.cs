using System; using System.Runtime.CompilerServices;
partial class D { partial void Goo([CallerMemberName] string x = "", int y = K + 1); partial void Hoo(int a = 3) { Console.WriteLine(a); } public partial int Two(int q = 5, params int[] r); const int K = 4; }
partial class D { partial void Goo(string x, int y) { Console.WriteLine(x); } partial void Hoo(int a); public partial int Two(int q, params int[] r) => q; void M() { Goo(); Goo("a"); Hoo(1); Two(); Two(1, 2, 3); } }
interface I { int this[int i] { get; set; } int Length { get; } }
class C { int A(I t) => t[^1]; int D<T>(T t) where T : class, I => t[^1];
 T F<T>((int, Func<T>) a) => a.Item2(); T G<T>(Func<T>[] a) => a[0]();
 int H() => F((1, () => 2)) + G([() => 3]);
 string L((int a, int b, int c, int d, int e, int f, int g, string h, int i, int j, int k, int l, int m, int n, string o, int p, int q) x, (int, int, int, int, int, int, int, int, int) y) => x.o + x.Item15 + x.h + y.Item8 + y.Item9 + x.Rest.Item1 + x.a;
}
