using System;
delegate int D(int x); delegate object Eo(string s); delegate object Fo(string s);
class P
{
    static int Two(int x) => x * 2;
    static string Name(object o) => "n" + o;
    int f; public int Q { get; set; } public void M() { }
    static D Copy(D d) => new D(d);
    static D FromFunc(Func<int, int> f) => new D(f);
    static Func<string, object> Vary(Func<object, string> f) => new Func<string, object>(f);
    static D Lambda() { int k = 3; return new D(new Func<int, int>(x => x + k)); }
    static Eo Same(Fo f) { return new(f); }
    static string Names<T>(T t) { int unused = 1; Func<string> g = () => nameof(unused); return nameof(P.f) + nameof(f) + nameof(Q) + nameof(M) + nameof(P.M) + nameof(T) + nameof(t) + nameof(System.Collections.Generic) + nameof(System.Collections.Generic.List<int>.Count) + nameof(System.String.Length) + g() + nameof(string.Length); }
    static void Main()
    {
        Console.WriteLine(Copy(Two)(4)); Console.WriteLine(FromFunc(Two)(5)); Console.WriteLine(Vary(Name)("a")); Console.WriteLine(Lambda()(6)); Console.WriteLine(Same(s => s + "!")("q")); Console.WriteLine(Names(3));
    }
}
