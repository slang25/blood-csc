using System;
class ED : Exception {}
class C<T> { object _c; System.Collections.Generic.ICollection<T> _k; public string[] args; static (string, string) G() => default;
 public C(System.Collections.Generic.ICollection<T> k) { _k = k ?? throw new ArgumentNullException(nameof(k)); }
 string F(string f) => string.Format(f, (ReadOnlySpan<object>)args);
 void H(int i) { string a, b; (a, b) = i > 0 ? G() : default; Console.WriteLine(a + b); int x; string y; (x, y) = default((int, string)); Console.WriteLine(y + x); }
 Type T1() => typeof(C<>); Type T2() => typeof(System.Collections.Generic.Dictionary<,>); Type T3() => typeof(C<>.N);
 class N {}
}
