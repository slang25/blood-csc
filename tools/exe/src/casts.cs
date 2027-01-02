using System;
using System.Collections.Generic;
using System.Linq;

public class Casts
{
    static readonly IReadOnlyList<string> A = ["a"], B = ["b"];

    static IReadOnlyList<string> Spread(bool x, bool y) => [.. A, .. x ? B : [], .. y ? [] : A];

    static IReadOnlyList<string>? Maybe(string id) => id == "" ? null : A.Where(x => x != id).ToList() is { Count: > 0 } all ? all : [id];

    static IEnumerable<object> Of(object o)
    {
        IEnumerable<object> r = o is string s ? s.Select(c => (object)c).OfType<object>() : [o];
        return r;
    }

    static bool Zero(double? x, decimal? y, long? z) => x == 0 || y > 1 || z != 0 || x < 1f;

    static void Main()
    {
        Console.WriteLine(string.Join(",", Spread(true, true)) + Maybe("a")?[0] + Of("xy").Count() + Zero(0, 2, 1) + Zero(null, null, 0));
    }
}

class Zeros
{
    static double? D() => 0;
    static float? F() => 0;
    static decimal? M(decimal? m) => m > 0 ? 0 : m;
    static long? L() => 0;
    static byte? B() => 0;
    static nint? N() => 0;
    static decimal? Big() => 0L;
}

class Lazy
{
    public bool? P { get; set; }
    public int? F;
    public DayOfWeek? D { get; set; }
    public int? this[int i] { get => F; set => F = value + i; }

    public void Set(Lazy other)
    {
        P ??= true;
        other.D ??= DayOfWeek.Friday;
        other.F ??= 3;
        other[4] ??= 5;
    }

    public bool Get(Lazy other) => (other.P ??= false) && (other[1] ??= 2) > (F ??= 1);
}
