using System;
using System.Collections;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Linq;
#nullable disable
public class Bag : IEnumerable<int> { public void Add(int x) {} public void Add(string s) {} public IEnumerator<int> GetEnumerator() => null; IEnumerator IEnumerable.GetEnumerator() => null; }
public struct SBag : IEnumerable<object> { public void Add(object x) {} public IEnumerator<object> GetEnumerator() => null; IEnumerator IEnumerable.GetEnumerator() => null; }
public class C {
  static void Use<T>(T x) {}
  static void Sp(ReadOnlySpan<int> x) {}
  static void Sp2(Span<string> x) {}
  static void O(int[] a) {} static void O(ReadOnlySpan<int> a) {}
  static void P(params ReadOnlySpan<string> a) {}
  static void Li(List<int> a) {} static void Li(IEnumerable<int> a) {}
  static T[] Arr<T>(T[] x) => x;
  static List<T> Lst<T>(List<T> x) => x;
  static ImmutableArray<T> Im<T>(ImmutableArray<T> x) => x;
  int[] a1() => [];
  int[] a2(int x) => [1, x, 3];
  int[] a3(int[] x) => [..x];
  int[] a4(int[] x, int y) => [..x, y];
  int[] a5(int[] x, int y) => [y, ..x, 5, y + 1];
  int[] a6(int[] x, List<int> y) => [..x, ..y];
  int[] a7(int[] x, List<int> y, ImmutableArray<int> z) => [..x, ..y, ..z, 1];
  int[] a8(int[] x, List<int> y, ImmutableArray<int> z) => [..x, ..y, ..z, .. x, 1];
  int[] a9(IEnumerable<int> x) => [..x];
  int[] b1(IEnumerable<int> x) => [1, ..x, 2];
  object[] b2(string[] x) => [..x];
  object[] b3(string[] x, List<string> y) => [..x, 1, ..y];
  int[] b4(ReadOnlySpan<int> x) => [..x];
  int[] b5(Span<int> x) => [..x, 1];
  int[] b6(ImmutableArray<int> x) => [..x];
  long[] b7(int[] x) => [..x];
  long[] b8(int[] x) => [1, ..x];
  int[] b9(List<int> x) => [..x];
  char[] c1(string s) => [..s];
  char[] c2(string s) => [..s, 'a'];
  int[] c3(Dictionary<int,int> s) => [..s.Keys, 1];
  int[] c4(HashSet<int> s) => [..s];
  int[] c5(Queue<int> s) => [..s, 2];
  ImmutableArray<int> d1() => [];
  ImmutableArray<int> d2(int x) => [x];
  ImmutableArray<int> d3(int x) => [x, 1, 2, x];
  ImmutableArray<int> d4(int x) => [x, 1, 2, x, 3];
  ImmutableArray<int> d5(int x, ImmutableArray<int> y) => [x, .. y];
  ImmutableArray<int> d6(IEnumerable<int> y) => [.. y];
  ImmutableArray<int> d7(ReadOnlySpan<int> y) => [.. y];
  ImmutableArray<object> d8(string[] y) => [.. y];
  ImmutableArray<object> d9(IEnumerable<string> y) => [.. y, 1];
  ImmutableArray<int>? e1(int x) => [x];
  List<int> f1() => [];
  List<int> f2(int x) => [x, 2, 3];
  List<int> f3(int x, int[] y) => [x, .. y, 3];
  List<int> f4(int[] y) => [.. y];
  List<int> f5(IEnumerable<int> y) => [.. y, 1];
  List<int> f6(ReadOnlySpan<int> y) => [.. y];
  List<object> f7(List<string> y) => [.. y];
  List<object> f8(List<string> y) => [.. y, null];
  List<long> f9(IEnumerable<int> y) => [.. y, 7];
  IList<int> g1(int x) => [x];
  ICollection<int> g2(int[] x) => [..x];
  IEnumerable<int> g3() => [];
  IReadOnlyList<string> g4() => [];
  Bag h1(int x) => [x, 1];
  Bag h2(int[] x) => [..x, 2];
  Bag h3(IEnumerable<int> x, List<int> y) => [..x, 2, ..y];
  SBag h4(int x) => [x, "a"];
  SBag? h5(int x) => [x, "a"];
  HashSet<string> h6(string a) => [a, "b"];
  void s1() { Sp([1, 2, 3]); Sp([]); }
  void s2(int x) { Sp([x]); if (x > 1) { Sp([x + 1]); Sp2(["a"]); } }
  void s3(int[] x) { Sp([..x]); Sp([..x, 1]); }
  void s4(IEnumerable<int> x) { Sp([..x]); Sp([..x, 1]); }
  void s5(IEnumerable<string> x) { Sp2([..x]); Sp2([..x, "a"]); }
  void s6(string a) { P(a); P(); }
  void o1(int x) { O([1]); O([]); O([x]); Li([1]); }
  void i1(int x, int[] y) { Use(Arr([x, 1])); Use(Lst([.. y, 1L])); Use(Im([x, null, (int?)3])); }
  int[][] n1(int x) => [[x], [], [1, 2]];
  List<int[]> n2(int x) => [[x], []];
  int[] t1(bool c, int[] x) => c ? [] : [1, ..x];
  int[] t2(int[] x) => x ?? [];
  int t3(int[] x) { foreach (var y in (int[])[1, 2, ..x]) { if (y > 3) return y; } return 0; }
  int t4(int x) { int s = 0; foreach (int y in (ReadOnlySpan<int>)[1, 2]) s += y; return s; }
  Dictionary<string, int> t5() => [];
}
public static class E { public static IEnumerable<int> Where(this int[] a, int b, int[] c) => a; public static IEnumerable<int> W(this int[] a) => a; }
