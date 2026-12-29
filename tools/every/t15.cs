#nullable enable
class A<T> { }
class B<T> : A<T> { }
class B1 : A<object?> { }
interface I<T> { }
sealed class S<T> : I<T> { }
class C
{
    static void F1(A<object> x1, A<object?> y1, S<object> s, B1 b)
    {
        object o;
        o = (B<object>)x1;
        o = (B<object?>)x1; // 1
        var p = (B<object?>)x1; // 1
        o = (I<object?>)s;
        A<object> a = b;
        o = (A<object>)b;
        o = (B1)x1;
        o = (S<object?>)(I<object>)s;
    }
    static void F2()
    {
        (int, (int, string)) x2 = (3, (3 , null));
        (int, (int, string)) x3 = (3, (3 , null)!);
        (string, (string, string)) x4 = (null, (null , null));
        G((3, (3, null)));
    }
    static void G((int, (int, string)) t) { }
}
