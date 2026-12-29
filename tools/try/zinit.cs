using System;
using System.Collections.Generic;
namespace N.M
{
    public class Base { public Base() { } public Base(int k) { } protected virtual int V => 1; }
    public class A : Base
    {
        public static readonly int S = Environment.ProcessId, S2 = 5, S3 = Environment.TickCount;
        private int a = Environment.ProcessId;
        [NonSerialized] protected internal int b = 1, c = Environment.TickCount;
        public int P { get; set; } = Environment.ProcessId;
        public static List<int> Q { get; private set; } = new List<int>();
        public required string R { get; init; }
        public event Action E;
        Func<int, int> f = x =>
        {
            var y = x + 1;
            return y * y;
        };
        public A() { a = 3; }
        [Obsolete] public A(int k, string s = "x") : base(k) => a = k;
        A(string s) : this(s.Length, s) { Console.WriteLine(s); }
        ~A() { Console.WriteLine(); }
        public int this[int i] { get { return i; } set => a = value; }
    }
    public class B { int a = 0; int b = 3; string s = new string('a', 3); }
    public class C { static int a = Environment.ProcessId; static C() { Console.WriteLine(a); } }
    public class D(int x, int y) : Base { int sum = x + y; public int X => x; int Q() { return x++; } }
    public class D2(int x) : Base(x) { }
    public class D3(int x) { }
    public struct S { public int A = 4; public S() { } public S(int k) { A += k; } public S(string s) : this() { } }
    public record R(int X, string Y) { public int Z { get; } = X; public R(int x) : this(x, "") { } }
    public record R2(int X) : R(X, "a");
    public record struct RS(int X, int Y);
    public readonly struct T(int k) { public int K => k; readonly int j = k + 1; }
    public enum En { A, B }
    public delegate void Del();
    public interface I { int X { get; } }
    public partial class Pa { }
    public partial class Pa { }
    public static class Ext { public static int Foo(this int x) => x + 1; }
}
namespace N { class Z<T> where T : new() { T t = new T(); internal T Get() => t; class Empty { } } }
