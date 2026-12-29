#nullable enable
public class I<T> { public static I<T> operator +(I<T> x, I<T> y) => throw null!; }
class C {
    static void M1(I<object> x, I<object?> y) { _ = x + y; }
    static void M2(I<object> x, I<object?> y) { var z = x + y; }
    static void M3(I<object> x, I<object?> y) { _ = y + x; }
    static void M4<T>(I<T> x, I<T?> y) where T : class { _ = x + y; _ = y + x; }
}
