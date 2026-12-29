using System;
using System.Collections.Generic;
using System.Linq;
using System.Linq.Expressions;
class P { public int A; public string N { get; set; } = ""; public P Next = null!; public List<int> L { get; } = new(); public P Q { get; } = null!; public static int S; public static string T => "t"; public int this[int i] => i; public virtual int V(int x) => x; public static int F(int a, params int[] b) => a; public P() { } public P(int a) { A = a; } }
class P2 : P { public override int V(int x) => x + 1; }
class C {
    int f; string s = "";
    static void E<T>(Expression<T> e) { }
    void Const() { E<Func<int>>(() => 1); E<Func<string>>(() => "x"); E<Func<string?>>(() => null); E<Func<int?>>(() => null); E<Func<int?>>(() => (int?)null); E<Func<decimal>>(() => 0m); E<Func<decimal>>(() => 1.5m); E<Func<Type>>(() => typeof(int)); E<Func<object>>(() => 5); E<Func<int?>>(() => default); E<Func<DayOfWeek>>(() => DayOfWeek.Friday); }
    void Params() { E<Func<int, int>>(x => x); E<Func<int, string, string>>((x, y) => y); E<Action>(() => Console.WriteLine()); E<Action<int>>(x => Console.WriteLine(x)); }
    void Fields() { E<Func<P, int>>(p => p.A); E<Func<int>>(() => P.S); E<Func<string>>(() => P.T); E<Func<P, string>>(p => p.N); E<Func<P, int>>(p => p.Next.A); E<Func<P, int>>(p => p[3]); E<Func<string, int>>(p => p.Length); E<Func<string, char>>(p => p[1]); E<Func<int[], int>>(p => p.Length); E<Func<int[], int>>(p => p[0]); E<Func<int[,], int>>(p => p[0, 1]); E<Func<int[], long, int>>((p, i) => p[i]); }
    void Calls() { E<Func<P, int>>(p => p.V(1)); E<Func<P2, int>>(p => p.V(1)); E<Func<P, int>>(p => P.F(1)); E<Func<P, int>>(p => P.F(1, 2, 3)); E<Func<Func<int, int>, int>>(p => p(1)); E<Func<Func<int, int>, int>>(p => p.Invoke(1)); E<Func<int[], int>>(p => p.Sum(x => x + 1)); E<Func<int, string>>(p => p.ToString()); E<Func<int, Type>>(p => p.GetType()); }
    int Outer(int a) { int b = a + 1; E<Func<int>>(() => a); E<Func<int>>(() => a + b); return b; }
    int This() { E<Func<int>>(() => f); E<Func<string>>(() => s); E<Func<C>>(() => this); return 0; }
    int This2(int a) { E<Func<int>>(() => f + a); E<Func<int>>(() => This2(a)); return 0; }
    void Nest(int a) { for (int i = 0; i < 3; i++) { int k = i; E<Func<int>>(() => k + a + f); Action g = () => { E<Func<int>>(() => k + a + f); E<Func<C>>(() => this); }; g(); } }
    void New() { E<Func<P>>(() => new P()); E<Func<P>>(() => new P(1)); E<Func<P>>(() => new P { A = 1, N = "x" }); E<Func<P>>(() => new P(2) { L = { 1, 2 }, Next = { A = 4 }, Q = { A = 5 } }); E<Func<P>>(() => new P { }); E<Func<List<int>>>(() => new List<int> { 1, 2 }); E<Func<Dictionary<int, string>>>(() => new Dictionary<int, string> { { 1, "a" } }); E<Func<int, object>>(x => new { x, y = 1 }); E<Func<DateTime>>(() => new DateTime()); E<Func<DateTime>>(() => new DateTime(1)); E<Func<int[]>>(() => new int[] { 1, 2 }); E<Func<int[]>>(() => new int[3]); E<Func<int[]>>(() => new int[0]); E<Func<int[]>>(() => new int[] { }); E<Func<int[,]>>(() => new int[1, 2]); }
    T Gen<T>(T t) where T : new() { E<Func<T>>(() => t); E<Func<T>>(() => new T()); E<Func<T, T>>(x => x); E<Func<List<T>, T>>(x => x[0]); E<Func<List<T>, int>>(x => x.Count); return t; }
    void Quote() { E<Func<IQueryable<int>, IQueryable<int>>>(q => q.Where(x => x > 1)); E<Func<int, Func<int, int>>>(x => y => x + y); E<Func<int, Expression<Func<int, int>>>>(x => y => x + y); }
}
