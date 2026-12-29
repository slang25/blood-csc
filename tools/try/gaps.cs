using System;
using System.Collections.Generic;
using System.Linq;
using System.Linq.Expressions;
using Far;

namespace Far { static class C { public static void Goo(this string x) { Console.WriteLine(2); } } }

enum E { A, B }
class A2 { public virtual void Goo<T>(T? x) where T : struct { } public virtual T[] Moo<T>(T?[] x) where T : struct => null; }
class B2 : A2 { public override void Goo<T>(T? x) { } public override T[] Moo<T>(T?[] x) => null; }
interface I2 { void Goo<T>(T? value) where T : struct; void Goo<T>(T value); }
class C2 : I2 { void I2.Goo<T>(T value) { } void I2.Goo<T>(T? value) { } }
struct X { public static implicit operator int?(X x) { return 1; } }
struct Chk { public static explicit operator checked int(Chk x) => 0; public static explicit operator checked long(Chk x) => 0; public static explicit operator int(Chk x) => 0; public static explicit operator long(Chk x) => 0; }

static class Gaps
{
    static void Goo(this string x) { Console.WriteLine(1); }
    static void Near() { "".Goo(); }

    // Constants
    const bool a = 1 == null;
    const bool b = null != (1 != null);
    const object none = null;
    const bool c = none == null;
    const nint n0 = default(nint);
    const DayOfWeek day = new DayOfWeek();
    const int minus = (int)-1;
    static void Defaults(sbyte p1 = (sbyte)-1, int p3 = (int)-1, long p4 = (long)-1, decimal p7 = (decimal)-0.5, int q = new int()) { }
    static int Cast(int val) { switch (val) { case (int)int.MinValue: case (int)-1: return -1; case (int)0: return 0; case (int)0x7F: return 1; } return 5; }
    static int Boxed(object o) { switch (o) { case 1: return 1; case (byte)1: return 2; case 1L: return 3; case 0.0: return 4; case 0.0f: return 5; case double.NaN: return 6; case float.NaN: return 7; case 0m: return 8; case 'a': return 9; case E.B: return 10; case null: return 11; } return 0; }
    static int Convs(X x) { switch (x) { case null: return 1; case 1: return 2; } return 3; }
    static int Convs2(X? x) { switch (x) { case null: return 1; case 1: return 2; } return 3; }

    // Operators
    static nint S1(nint x, int count) => x >>> count;
    static nuint S2(nuint x, int count) => checked(x >>> count);
    static nint? S3(nint x, int? count) => x >> count;
    static nint? S4(nint? x, int? count) => x >>> count;
    static nint S5(nint x, int count) { x >>>= count; return x; }
    static string Plus(object o, string s) => o + null + s;

    // Names
    static void Colors() { E E = E.A; var z = E; Console.WriteLine(z); }
    static void Discards(string param) { if (param != null) _ = new[] { 0 }.Select(_ => param.Length); }
    static void Locals(string s) { f(); void f() { Console.WriteLine(s); } g("a", null); void g(string t, string? u) { Console.WriteLine(t); } Local<int>(); void Local<T>(T t = default(T)) { Console.WriteLine(t); } var q = M2(); IEnumerator<string?> M2() { yield return null; } }

    // Choosing between methods
    static void M1(Func<int> f) { } static void M1(Func<uint> f) { }
    static void M2(Func<int> f) { } static void M2(Action f) { }
    static void M3(Action<string> f) { } static void M3(Action<string, string, string, string, string> f) { }
    static void M4(Func<string, int> f) { } static void M4(Func<string, string, int> f) { }
    static int Len(string s, string t = null) => 0;
    static string M5(string s, ref int i) => "string" + i; static string M5(object o, in int i) => "object" + i;
    static void M6(string s, params object[] o) { }
    static void Pick(int i) { M1(null); M2(null); M3(Console.WriteLine); Console.WriteLine(M5(default(object), ref i)); }

    // Lambdas
    static void Of(Expression e) { } static void Of(object o) { }
    static void Lambdas() { Delegate d; d = Lambdas; d = () => 1; d = delegate () { }; Expression e = () => 1; e = (Expression)(() => 2); Of(() => 1); object[] all = new[] { S, (object)S, S }; }
    static int S() => 0;
    static void F1<T>(Func<T, T> f) { } static void F2<T>(Expression<Func<T, T>> f) { }
    static void Typed() { F1(int (i) => i); F2(string (s) => s); }
}
