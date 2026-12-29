using System;
using System.Collections.Generic;
using System.Linq;
using System.Linq.Expressions;
using System.Threading.Tasks;
class Base { protected int B; public virtual string M<T>(T t) => ""; public static T G<T>(T t) => t; }
class C<T> : Base {
    T v = default!; static int cnt; public event Action? Ev; const int K = 7; readonly int ro;
    static void E<D>(Expression<D> e) { }
    static void Over(Func<int, bool> f) { } static void Over(Expression<Func<int, bool>> f, int x = 1) { }
    static R Inf<A, R>(A a, Expression<Func<A, R>> e) => default!;
    static R Inf2<A, R>(IEnumerable<A> a, Func<A, R> e) => default!;
    void Gen() { E<Func<T>>(() => v); E<Func<C<T>, T>>(x => x.v); E<Func<C<int>, int>>(x => x.v); E<Func<string>>(() => M(1)); E<Func<string>>(() => G("a")); E<Func<int>>(() => cnt + K); E<Func<int>>(() => C<string>.cnt); E<Func<int>>(() => ro + B); E<Func<Type>>(() => typeof(T)); E<Func<List<T>>>(() => new List<T> { v }); }
    U GenM<U>(U u, T t) where U : class { E<Func<U>>(() => u); Func<U> f = () => { E<Func<U>>(() => u); E<Func<T, U>>(x => u); U w = u; E<Func<object>>(() => new { w, t, u }); return w; }; return f(); }
    void Infer(int a) { var r = Inf(1, x => x + a); var s = Inf("a", x => new { x.Length, Q = x }); var t = Inf(new[] { 1 }, x => Inf2(x, y => y.ToString())); Over(x => x > 1, 2); var z = Inf(new { A = 1, B = "x" }, x => x.B); }
    async Task Async(int a) { int b = a; await Task.Yield(); E<Func<int>>(() => a + b); await Task.Yield(); int c = 3; E<Func<int>>(() => c + ro); }
    IEnumerable<int> Iter(int a) { int b = a; yield return 1; E<Func<int>>(() => a + b); yield return b; E<Func<T>>(() => v); }
    void Loop() { foreach (var x in new[] { 1, 2 }) { E<Func<int>>(() => x); } for (int i = 0; i < 2; i++) { E<Func<int>>(() => i); int q = i; Action f = () => q++; E<Func<int>>(() => q); f(); } }
    Expression<Func<int, bool>> Ret(int a) => x => x > a;
    Expression<Func<int, bool>> Ret2(bool c, int a) { if (c) return x => x > a; return (Expression<Func<int, bool>>)(x => x < a); }
    Expression<Func<int, bool>> Ret3(bool c, int a) => c ? x => x > a : x => x < 1;
    LambdaExpression Ret4() { Expression<Func<int, int>> a = x => x, b = (int x) => x * 2; var l = new[] { a, b }; return l[0]; }
    void Local(int a) { int L(int q) { E<Func<int>>(() => q + a); return q; } L(1); static void S(int z) { E<Func<int>>(() => z); } S(2); }
    void Opt() { E<Func<string, string[]>>(x => x.Split(',')); E<Func<string, string>>(x => string.Join(",", new[] { x })); E<Func<string, bool>>(x => x.Contains("a", StringComparison.Ordinal)); E<Func<string, bool>>(x => string.IsNullOrEmpty(x) || x.Trim().Length == 0); E<Func<string, string>>(x => string.Format("{0}", x)); E<Func<DateTime, bool>>(x => x > DateTime.Now.AddDays(-1) && x.Date == DateTime.Today); E<Func<TimeSpan?, bool>>(x => x == TimeSpan.Zero); E<Func<Guid, bool>>(x => x == Guid.Empty); }
    void Arr(int[] ids, List<string> names) { E<Func<int, bool>>(x => ids.Contains(x)); E<Func<string, bool>>(x => names.Contains(x) && names.Any(n => n == x)); E<Func<int[][], int>>(x => x[0][1]); E<Func<object[]>>(() => new object[] { 1, "a", null! }); E<Func<string[]>>(() => new[] { "a", "b" }); E<Func<int, int[]>>(x => new int[x]); }
    void Task1() { E<Func<Task>>(() => Async(1)); E<Func<Task<int>>>(() => Task.FromResult(1)); E<Action<C<T>>>(x => x.Loop()); E<Func<int, Task<string>>>(x => Task.Run(() => x.ToString())); }
    int this[string s] { get => 1; set { } } int this[int a, int b] => 1;
    void Idx() { E<Func<C<T>, int>>(x => x["a"]); E<Func<int>>(() => this[1, 2]); E<Func<Dictionary<string, int>, int>>(x => x["a"]); }
    void Nested(IQueryable<Base> q) { var r = q.Where(x => x.M(1) == "a").Select(x => new { x, L = x.M("b").Length }).Where(y => y.L > 1).OrderBy(y => y.L).ThenBy(y => y.x.ToString()).GroupBy(y => y.L, y => y.x).Select(g => new KeyValuePair<int, int>(g.Key, g.Count())).FirstOrDefault(k => k.Value > 1); }
    static int Stat(int a) { try { E<Func<int>>(() => a); } catch (Exception e) when (e.Message == "") { E<Func<string>>(() => e.Message); } finally { E<Func<int>>(() => cnt); } return 1; }
    C(int a) : this(x => x + a, a) { ro = a; } C(Expression<Func<int, int>> e, int b) { E<Func<int>>(() => b); }
    void Disc() { E<Func<int, int, int>>((_, _) => 1); E<Func<int, int>>(_ => 2); E<Func<int, int>>(@class => @class); }
    void Out(object o) { if (o is string s) E<Func<string>>(() => s); var (a, b) = (1, 2); E<Func<int>>(() => a + b); switch (o) { case int i: E<Func<int>>(() => i); break; case string t when t.Length > 1: E<Func<string>>(() => t); break; } }
}
