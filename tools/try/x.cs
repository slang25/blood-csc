using System;
using System.Collections.Generic;
public class T
{
    static int Q(ReadOnlySpan<string> x) => x.Length;
    static int Q1(int a, params ReadOnlySpan<string> x) => x.Length;
    static bool A1(string s) => new[] { "a1", "b" }.Contains(s);
    static bool A2(string s) { ReadOnlySpan<string> a = new[] { "a2", "b" }; return a.Contains(s); }
    static int A3() => Q(new[] { "a3", "b" });
    static ReadOnlySpan<string> A4() => new[] { "a4", "b" };
    static int A5() { ReadOnlySpan<string> a; a = new[] { "a5", "b" }; return a.Length; }
    static int A6() => Q((ReadOnlySpan<string>)new[] { "a6", "b" });
    static int A7() => MemoryExtensions.IndexOf(new[] { "a7", "b" }, "b");
    static int A8() => Q1(1, new[] { "a8", "b" });
    static int A9(string s) => new string[] { "a9", "b" }.IndexOf(s);
#nullable disable
    static bool B1(string s) => new[] { "b1", "b" }.Contains(s);
    static bool B2(string s) { ReadOnlySpan<string> a = new[] { "b2", "b" }; return a.Contains(s); }
    static int B3() => Q(new[] { "b3", "b" });
    static ReadOnlySpan<string> B4() => new[] { "b4", "b" };
    static int B6() => Q((ReadOnlySpan<string>)new[] { "b6", "b" });
#nullable enable
    static bool C1(string? s) => new[] { "c1", null }.Contains(s);
    static bool C2(string s) { ReadOnlySpan<string?> a = new[] { "c2", "b" }; return a.Contains(s); }
    static bool C3(string s) { ReadOnlySpan<string> a = new string[] { "c3", "b" }; return a.Contains(s); }
}
