using System;
using System.Linq;
using System.Runtime.CompilerServices;

string? text = "x";
Say.That(text!);
Say.That(text!.Length + 1);
new[] { 1 }.Self(2);
Say.Named(b: 1 + 1, a: 3);

static class Say
{
    public static void That<T>(T x, [CallerArgumentExpression(nameof(x))] string? said = null) => Console.WriteLine(said);
    public static void Self<T>(this T[] x, T y, [CallerArgumentExpression("z")] string? none = null, [CallerArgumentExpression("x")] string? me = null) => Console.WriteLine($"{none ?? "null"} {me}");
    public static void Named(int a, int b, [CallerArgumentExpression(nameof(a))] string? x = "none", [CallerArgumentExpression(nameof(b))] string? y = "none") => Console.WriteLine(x + y);
}

static class Chain
{
    public static T Of<T>(this T x, T y, int order = 1, [CallerArgumentExpression(nameof(y))] string? said = null, [CallerArgumentExpression(nameof(order))] string? other = null) => x;
    static void Use() => 1.Of(2).Of(3, 4).Of(order: 5, y: 6);
}
