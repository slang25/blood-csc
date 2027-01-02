// What a reference assembly has and what not.
using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;

#if FRIENDS
[assembly: InternalsVisibleTo("Friend")]
#endif

public class NoteAttribute : Attribute { private NoteAttribute(int x) { } internal NoteAttribute(string s) { } public NoteAttribute() { } private int a; public int B { get; private set; } }

public interface IThing<T> { T Get(); static abstract int Made { get; } int Given { get => 1; } event Action Gone; }

public struct Pair { private int a; internal string b; public object C { get; private set; } private void Hidden() { } public readonly int Sum() => a + b.Length; }

public abstract class Seen<T> : IThing<T>, IDisposable where T : class
{
    private readonly Dictionary<string, T> all = [];
    internal static int count;
    protected internal T last;
    private protected T first;
    static Seen() { count = 1; }
    private Seen() { }
    protected Seen(T x, [Note] string name = "n") { last = x; }
    T IThing<T>.Get() => last;
    public static int Made => 3;
    static int IThing<T>.Made => 4;
    public event Action Gone;
    private event Action Left;
    internal int Inner { get; set; }
    private int Own { get; }
    public int Half { get; internal set; }
    protected abstract T Next(in int at, out string why);
    internal virtual string? Called(params int[] x) => null;
    public void Dispose() { Gone?.Invoke(); Left?.Invoke(); }
    public IEnumerable<int> Numbers(int to) { for (var i = 0; i < to; i++) yield return i; }
    public object Made2() => new { A = 1, B = last };
    public int Count() => all.Select(x => new { x.Key, x.Value }).Where(x => x.Key != "a").Count(x => x.Value != null);
    public static int Word(string s) => s switch { "one" => 1, "two" => 2, "three" => 3, "four" => 4, "five" => 5, "six" => 6, "seven" => 7, _ => 0 };
    public static ReadOnlySpan<byte> Bytes => [1, 2, 3, 4, 5, 6];
    private enum Kind { A, B }
    private sealed class Inside { internal Kind Kind; public int X; private int y; public Inside(int y) { this.y = y; } public int Y() => y; }
}

internal static class Helps { public static int Twice(this int x) => x * 2; private static void Never() { } [ModuleInitializer] internal static void Start() { } }

public record Said(string Text, int Count) { private int more; }
