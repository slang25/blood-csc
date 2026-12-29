#nullable enable
using System; using System.Collections.Generic;
class E { public string? Type; } struct W { public static W Create(string? s) => default; }
class AB<T> { public static AB<T> GetInstance(int k) => null!; public void Add(T x) { } public List<R> SelectAsArray<R>(Func<T, R> f) => null!; }
class A {
  static object? M(bool isUsed, E e0) {
    var b1 = isUsed ? AB<E>.GetInstance(1) : null;
    for (int i = 0; i < 3; i++) { b1?.Add(e0); }
    if (isUsed) return b1!.SelectAsArray(e => W.Create(e.Type));
    return null;
  }
  static object? M2(bool isUsed, E e0) {
    var b1 = isUsed ? AB<E>.GetInstance(1) : null;
    return b1!.SelectAsArray(e => W.Create(e.Type));
  }
  static object? M3(E e0) {
    var b1 = AB<E>.GetInstance(1);
    return b1.SelectAsArray(e => W.Create(e.Type));
  }
}
class B {
  static void N() {
    var f = static (E a, string? b, int c, List<string?> d) => { Console.WriteLine(); return a; }; f(null!, null, 1, null!);
    var g = List<string?> (E? a, List<string> b) => null!; g(null, null!);
    var h = List<string?> (E? a, List<string> b) => { f(null!, null, 1, null!); return null!; }; h(null, null!);
    Use<E>(static E? (p) => p); 
  }
  static void Use<T>(Func<T, T?> f) { }
}
