using System; using System.Collections.Generic; using System.Linq;
class A {
    int[] z = [1, 2]; Func<int> f; public int P { get; }
    public A(IEnumerable<int> a, A b) {
        var q = a.Count(); var r = b?.P;
        if (q > 3) { P = 3; }
        f = () => q + a.First();
        L(); return;
        void L() { z[0] = q; P2(); }
    }
    public A(int a) { var q = a; f = () => q; return; }
    public A(long a) { var q = a; if (q > 2) return; Console.WriteLine(q); }
    public A(string a) { f = () => a.Length; return; }
    public A() { var q = 1; Console.WriteLine(q); return; }
    void P2() { }
    int F(int n) {
        try { return n / P; }
        catch (Exception e) when (e is DivideByZeroException or OverflowException or ArgumentException { ParamName: "x" }) { return 1; }
        catch (Exception e) when (e.Message is ['a', ..] or "b") { return 2; }
        catch (Exception e) when (e is InvalidOperationException) { return 3; }
    }
    static bool W(char c) =>
        c is '\u200C' or '\u200D' ||
        char.GetUnicodeCategory(c) is System.Globalization.UnicodeCategory.UppercaseLetter or System.Globalization.UnicodeCategory.LowercaseLetter or System.Globalization.UnicodeCategory.OtherLetter or System.Globalization.UnicodeCategory.Control;
    static bool S(string s) => s.Length == 0 || s[0] is not (>= 'A' and <= 'Z') and not (>= 'a' and <= 'z') || s[^1] is '0' or '1';
    static bool N(string n) { for (var i = 0; i < n.Length; i++) { var c = n[i]; if (!(c is >= 'a' and <= 'z' or >= 'A' and <= 'Z' or '_' || i > 0 && c is >= '0' and <= '9' or '$')) return false; } return true; }
}
class B : A { int k = 4; public B(int x) : base(x) { var q = x; Func<int> f = () => q + k; if (f() > 2) return; k = 3; return; } public B() { return; } ~B() { return; } }
struct C { int k = 4; Func<int> f; public C(int x) { f = () => x; var y = x; return; } }
