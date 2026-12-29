using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;

public class L
{
    int field;
    static int sf;
    static bool F(object a, object b) => a == b;
    void Tup1(string x, object y)
    {
        switch (x, y)
        {
            case ({ } l, string r) when loc(l, r):
                Console.WriteLine(1); break;
            case (_, L) :
                Console.WriteLine(2); break;
        }
        static bool loc(string a, string b) => a == b;
    }
    void Tup2(List<string> all, object y)
    {
        foreach (var x in all)
        {
            switch (x, y)
            {
                case ({ } l, string r) when loc(l, r):
                    Console.WriteLine(1); break;
                case (_, L) :
                    Console.WriteLine(2); break;
            }
        }
        static bool loc(string a, string b) => a == b;
    }
    void Tup3(List<string> all, object y)
    {
        foreach (var x in all)
        {
            var t = (x, y);
            Console.WriteLine(t.x); Console.WriteLine(t.y); Console.WriteLine(t.ToString());
        }
    }
    void Tup4(string x, object y)
    {
        (string a, object b) t = (x, y);
        Console.WriteLine(t.a); Console.WriteLine(t.b); Console.WriteLine(t.ToString());
    }
    void Inc(int i, long l)
    {
        Console.WriteLine(i++.ToString());
        Console.WriteLine(i++.ToString(System.Globalization.CultureInfo.InvariantCulture));
        int j = i;
        Console.WriteLine(j++.ToString());
        Console.WriteLine(j);
        Console.WriteLine((++i).ToString());
    }
    Func<int> This() => () => field;
    Func<int, int> Param(int p) => x => x + p;
    static Func<int, int> None() => x => x + 1;
    static Func<int, int> Group() => Twice;
    static int Twice(int x) => 2 * x;
    Func<int> Nested(int p)
    {
        int q = p + 1;
        Func<Func<int>> f = () => () => p + q + field;
        return f();
    }
    Func<int> Loop(int[] a)
    {
        Func<int> r = null;
        foreach (var x in a) { int y = x; r += () => x + y; }
        for (int i = 0; i < 3; i++) { int z = i; r += () => z + i; }
        return r;
    }
    T Gen<T>(T t) where T : class
    {
        Func<T> f = () => t;
        T g() => t;
        static U h<U>(U u) => u;
        return h(f()) ?? g();
    }
    int Local(int p)
    {
        int a = p;
        return add(1) + add(2) + none();
        int add(int b) { a += b; return a + field; }
        static int none() => sf;
    }
    int Recurse(int n)
    {
        return fib(n);
        int fib(int k) => k < 2 ? k : fib(k - 1) + fib(k - 2);
    }
    void Cond(int x)
    {
        log("a");
        [Conditional("NOPE")] static void log(string s) => Console.WriteLine(s);
    }
    IEnumerable<int> Linq(List<int> l, int k) => l.Where(x => x > k).Select(x => x * 2).OrderBy(x => -x);
    void Catch(Action a)
    {
        try { a(); }
        catch (Exception e) when (e.Message.Any(c => c == 'x')) { Action q = () => throw e; q(); }
    }
    void Defaults() { f(); f(3); void f(int a = 5, string s = "x") => Console.WriteLine(a + s + field); }
}
