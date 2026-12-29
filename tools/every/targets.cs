using System; using System.Diagnostics.CodeAnalysis; using System.Linq.Expressions;
ref struct R { public ref int F; }
delegate R D1(R x, scoped R y); delegate ref int D2(scoped ref int x, ref int y); delegate void D3(ref R r, scoped R s); delegate R D4(out R r); delegate R D5([UnscopedRef] out R r); delegate void D6(scoped R r); delegate R D7<T>(scoped in T t); delegate R D8(params Span<int> s); delegate T D9<T>(scoped T t) where T : allows ref struct;
static class X { public static R Ext(this string s, R x, R y) => x; }
class U
{
    static R M1(R x, R y) => x; static ref int M2(ref int x, ref int y) => ref y; void M3(ref R r, R s) { } static R M4([UnscopedRef] out R r) => throw null; static R M5(out R r) => throw null; static void M6(R r) { } static R M7(in int t) => default; static R M8(Span<int> s) => default; static R M9(R r) => r; static void Get(D1 d) { } static void Get2(D2 d, int i) { }
    void Groups() { D1 a = M1; D2 b = M2; D3 c = M3; D4 e = M4; D5 f = M5; D6 g = M6; D7<int> h = M7; D8 i = M8; D9<R> j = M9; D1 k = "".Ext; var l = new D1(M1); var m = (D1)M1; Get(M1); Get2(M2, 1); a = new D1(a); D1 n = true ? M1 : null; bool z = l == m; D1 o = z ? (x, y) => x : M1; o = z ? null : (x, y) => x; }
    void Lambdas() { D1 a = (x, y) => x; D1 b = (R x, R y) => x; D1 c = (R x, scoped R y) => x; D2 e = (ref int x, ref int y) => ref y; D2 f = (ref x, ref y) => ref y; D3 g = (ref R r, R s) => { }; D3 h = delegate { }; D4 i = (out r) => throw null; D5 j = (out r) => throw null; D4 k = ([UnscopedRef] out R r) => throw null; D6 l = r => { }; D9<R> m = r => r; D1 n = (D1)((R x, R y) => x); Get((x, y) => x); var o = new D1((_, _) => default); D1 p = delegate { return default; }; D1 q = delegate(R x, R y) { return x; }; D7<int> s = (in int t) => default; D7<int> t = (in t) => default; }
    void Locals() { R L(R x, R y) => x; D1 a = L; R L2(R x, scoped R y) => x; a = L2; Func<D1> f = () => M1; Func<D1> g = () => (x, y) => x; D1[] all = { M1, L }; }
    D1 Field = M1; static D1 Prop { get; } = (x, y) => x; D1 Give() => M1; int Default(int i) { D1 z = M1; return i; }
}
