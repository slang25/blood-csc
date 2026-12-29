using System;
ref struct R { public ref int F; public ref readonly int G; public int V; }
ref struct S { public R In; public ref int H; public ref readonly int K; public S(ref int h) { H = ref h; } public S(ref int h, in int k) { H = ref h; K = ref k; } }
class C
{
    static int M(ref int x, in int y)
    {
        var r = new R { F = ref x, G = ref y, V = 3 };
        var s = new S(ref x) { In = { F = ref x, V = 4 }, H = ref r.F };
        var t = r with { F = ref s.H, V = 5 };
        t.F++;
        t.G = ref y;
        return t.F + s.In.F + r.G;
    }
    static R N(ref int x) => new() { F = ref x };
    static int Each(Span<int> all) { int n = 0; foreach (scoped ref int x in all) { x++; n += x; } foreach (scoped ref readonly int x in all) n += x; return n; }
    static void Main() { int a = 1, b = 2; Console.WriteLine(M(ref a, b)); N(ref a).F = 7; Console.WriteLine(a); Console.WriteLine(Each(new[] { 1, 2 })); }
}
