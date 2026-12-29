using System;
using System.Runtime.CompilerServices;
using System.Threading.Tasks;
using System.Diagnostics.CodeAnalysis;
using Coll = global::System.Collections;

class Tok {
    public static explicit operator bool(Tok t) => true;
    public static explicit operator bool?(Tok t) => true;
    public static explicit operator int(Tok t) => 1;
    public static explicit operator int?(Tok t) => 1;
}
struct Gov { public static implicit operator int(Gov g) => 1; }
interface IMap { IMap Map<T>(string s) where T : struct, Enum; void Two<T, U>(T t) where T : class where U : IMap, new(); }
class Map : global::System.Collections.IEnumerable, IMap {
    global::System.Collections.IEnumerator global::System.Collections.IEnumerable.GetEnumerator() => null;
    IMap IMap.Map<T>(string s) => Help<T>(s);
    void IMap.Two<T, U>(T t) { new U().Map<DayOfWeek>(t?.ToString()); }
    IMap Help<T>(string s) where T : struct, Enum => this;
}
abstract unsafe class P {
    [field: MaybeNull] public string Full => field ??= Make();
    string Make() => "x";
    bool? A(Tok t) => (bool?)t;
    int? B(Tok t) => (int?)t;
    bool C(Tok t) => (bool)t;
    void N(ref nint a, nint b, nuint c, nint[] all) { a++; --b; c++; b += 1; b = b + 1; all[0]++; var q = b++; a = q; nint? z = b; z++; a = z.Value; }
    int G(Gov g) { switch (g) { case 1: return 2; case 5: return 3; default: return 0; } }
    int G2(Gov g) => g switch { _ => 1 };
    delegate*<Task, string, void> _f;
    delegate*<ref int, int> _r;
    delegate*<int, ref int> _s;
    delegate* unmanaged[Cdecl]<int, int> _c;
    delegate* unmanaged<int, void> _u;
    P() { _f = &Done; _r = &Inc; _s = &Loc; }
    static void Done(Task t, string s) { }
    static int Inc(ref int x) => x++;
    static int[] _a = new int[3];
    static ref int Loc(int x) => ref _a[x];
    void Call(Task t) { _f(t, "a"); int q = 1; int r = _r(ref q); r += _s(2); _s(1) = 5; _c(4); _u(_c(r)); ref int k = ref _s(0); k++; }
    static void Gen<T>(object o) { delegate*<object, T> f = &Un; var x = f(o); Take<T>(&Un); static T Un(object o) => (T)o; }
    static void Take<T>(delegate*<object, T> f) { f(null); if (f == null) return; Func<T> g = () => f(3); g(); }
    void Pass(delegate*<int, int>* p) { var z = p[0](3); (*p)(4); void* v = _f; _f = (delegate*<Task, string, void>)v; Span<byte> s = stackalloc byte[4]; }
    static ReadOnlySpan<byte> U1 => "hello"u8;
    static ReadOnlySpan<byte> U2 => ""u8;
    static int U3() { var s = "h\u00e9llo€\n😀"u8; ReadOnlySpan<byte> e = ""u8; return s.Length + e.Length + Len("GET "u8) + "zz"u8[1]; }
    static int U4() => """raw "x" text"""u8.Length + @"a\b"u8.Length;
    static int Len(ReadOnlySpan<byte> s) => s.Length;
    static byte[] U5() => "abc"u8.ToArray();
    static bool U6(Span<byte> s) => s.SequenceEqual("BEGIN"u8) || s.StartsWith("X"u8);
    [AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder<>))]
    async ValueTask<int> Pool(Task t) { await t; return 1; }
    [AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder))]
    async ValueTask Pool2(Task t) { await t; await Core(t); 
        [AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder<>))] static async ValueTask<string> Core(Task t) { await t; return "s"; } }
    [AsyncMethodBuilder(typeof(PoolingAsyncValueTaskMethodBuilder<>))]
    static async ValueTask<T> Pool3<T>(Task<T> t) => await t;
}
