using System;
using System.Collections.Generic;
public struct S { public int Length => 3; public int[] Slice(int a, int b) => null; }
public class T
{
    static string A(string t, Range r) => t[r];
    static string A1(string t, Func<Range> r) => t[r()].Trim();
    static int[] A2(S s, Range r) => s[r];
    static int A3(ReadOnlySpan<char> s, Range r) => s[r].Length;
    static string A4(string t, Index i) => t[i..] + t[..i] + t[i];
    static Range R; string N = ""; string A5() => N[R];
    static bool B(string s) { ReadOnlySpan<string> a = ["x", "yy", null]; return a.IndexOf(s) > 0; }
    static bool B1(string s) { ReadOnlySpan<string> a = new[] { "x", "yy" }; foreach (var x in a) if (x == s) return true; return false; }
    static bool B2(string s) => s.AsSpan().IndexOfAny("ab") > 0 && F(["q", "r"]);
    static bool F(ReadOnlySpan<string> s) => s.Length > 0;
    static bool G(ReadOnlySpan<nint> s) => s.Length > 0;
    static bool G1() => G([1, 2, -3]);
    static bool G2() => G(new nint[] { 1, 2 });
    static int C(int k) { var f = (int a) => a + k; var g = (string s) => { Console.WriteLine(s); }; var h = () => 1; var i = static (int a, string b) => b + a; var j = () => { }; g(""); j(); return f(1) + h() + i(1, "").Length; }
    static int M(int a, string b) => a;
    int M1(int a) => a;
    int D() { var f = M; var g = M1; var h = this.M1; return f(1, "") + g(1) + h(2); }
    static bool Split(string s) => s.Split([',', ' '], StringSplitOptions.None).Length > 0;
    static void P(params ReadOnlySpan<string> a) { }
    static void P1() { P("a", "b"); P(); P("c"); }
}
