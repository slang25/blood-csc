using System;
using System.Collections;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Runtime.CompilerServices;
[CollectionBuilder(typeof(MyList), "Create")]
public sealed class MyList<T> : IEnumerable<T> { public T[] A; public IEnumerator<T> GetEnumerator() => null; IEnumerator IEnumerable.GetEnumerator() => null; }
public static class MyList { public static MyList<T> Create<T>(ReadOnlySpan<T> x) => new MyList<T> { A = x.ToArray() }; }
[CollectionBuilder(typeof(Ints), nameof(Ints.Make))]
public struct Ints : IEnumerable<int> { public static Ints Make(ReadOnlySpan<int> x) => default; public IEnumerator<int> GetEnumerator() => null; IEnumerator IEnumerable.GetEnumerator() => null; }
public class B { public B(ReadOnlySpan<string> x) { } }
public class T : B
{
    int[] F; string S;
    public T(string a, string b, int[] q) : base([a, b]) { int z = q.Length; F = q[1..]; for (int i = 0; i < z; i++) G([a, b, S]); G([b, S]); }
    static void G(ReadOnlySpan<string> x) { }
    static void H(Span<int> x) { }
    static void I(params ReadOnlySpan<object> x) { }
    static void J(params IEnumerable<string> x) { }
    static IEnumerable<int> A1(int a) => [a];
    static IReadOnlyList<int> A2(int a, int b) => [a, b];
    static IReadOnlyCollection<string> A3(string[] a) => [.. a];
    static IReadOnlyCollection<string> A4(string[] a, List<string> b) => [.. a, "x", .. b];
    static IEnumerable<string> A5(IEnumerable<string> a) => [.. a, "x"];
    static IEnumerable<string> A6(IEnumerable<string> a) => [.. a];
    static IEnumerable<string> A7() => [];
    static IList<string> A8(string s) => [s];
    static ICollection<string> A9(IEnumerable<string> a) => [.. a];
    static MyList<string> B1(string s) => [s];
    static MyList<int> B2() => [1, 2, 3];
    static MyList<int> B3(ReadOnlySpan<int> x) => [.. x];
    static MyList<int> B4(int[] x, int y) => [.. x, y];
    static MyList<int> B5() => [];
    static Ints B6(int a, int b) => [a, b];
    static ImmutableHashSet<string> B7(string a) => [a, "b"];
    static ImmutableList<string> B8(IEnumerable<string> a) => [.. a];
    static void C1(int a, string b) { H([a, 2, 3]); H([a]); I(a, b); I(a, b, 1.5, null); I(); J("a"); J("a", b); J(); }
    static void C2(int a) { Span<int> x = [1, a]; Span<string> y = ["", null, "c", "d", "e"]; x[0]++; y[1] = "k"; }
    static int[] C3(int[] a, Range r) => a[r];
    static int[] C4(int[] a, int i) => a[i..^1];
    static string[] C5(string[] a) => a[..2];
    static void C6(int a) { Action q = () => I(a, 1, 2); q(); void L() { I(a, 2); } L(); }
    static int C7(int a) => a switch { 1 => 3, 7 => 9 };
    static IReadOnlyList<object> D1(int a) => [a, "x"];
    static int D2(string s) => s switch { "aaa" => 1, "aab" => 2, "aac" => 3, "aba" => 4, "abb" => 5, "abc" => 6, "bbb" => 7, "ccc" => 8, "cab" => 9, "bca" => 10, _ => 0 };
}
public class U
{
    static bool P(out int x) { x = 1; return true; }
    static int Q(ReadOnlySpan<string> x) => x.Length;
    static string Z;
    int A = P(out var y) ? y : 3;
    int C = Q(["a", Z]);
    int D = Q(["b", Z, Z]) + (Z is string s ? s.Length : 0);
    static bool E1(decimal d) { ReadOnlySpan<decimal> a = [1.5m, 2m, -3.25m]; return a.IndexOf(d) > 0; }
    static void F1(params List<int> x) { }
    static void F2(params MyList<int> x) { }
    static void F3(params HashSet<object> x) { }
    static void G1(int a) { F1(a, 2); F1(); F2(1, a); F3(a, "x", 2.5); }
}
