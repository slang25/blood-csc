using System; using System.Threading.Tasks; using System.Collections.Generic;
class A { static int sf; int f; A me; 
  static async Task<int> T1() { await Task.Yield(); return 1; } static Task T2() => Task.CompletedTask; ValueTask<int> T3() => default;
  void M(object o, int i, string s, int? n, List<int> l, IDisposable di, Enum en, DayOfWeek dw) {
    bool b1 = i is int, b2 = i is long, b3 = s is string, b4 = s is object, b5 = o is string, b6 = null is string, b7 = n is int, b8 = i is int?, b9 = n is long, b10 = l is IDisposable, b11 = s is IDisposable, b12 = "x" is string, b13 = dw is Enum, b14 = en is DayOfWeek, b15 = 5 is object;
    var a1 = i as object; var a2 = i as string; var a3 = o as int?; var a4 = i as long?; var a5 = s as List<int>; var a6 = null as string; var a7 = (() => 1) as Action; var a8 = l as IDisposable; var a9 = i as int?; var a10 = o as DateTime;
    T1(); T2(); T3(); this.f = f; f = this.f; me.f = f; me.f = me.f; sf = A.sf; i = i; l[0] = l[0]; o = o;
    lock (o) { T1(); T2(); }
  }
  async Task N() { T1(); T2(); T3(); _ = T1(); T2().ToString(); await T2(); try { } catch (Exception) when (T2() == null) { } Func<Task> q = async () => { T2(); }; Action q2 = () => { T2(); }; Action q3 = () => T2(); Func<Task> q4 = () => T2(); lock (this) { T2(); } }
  int P() { await T2(); Action a = () => { await T2(); }; Action z = delegate { await T2(); }; var y = from x in new[] { 1 } select await T1(); return 1; }
  static int Q() { base.ToString(); Func<object> f = () => this; return this.f; }
  Func<int, int> F1 = x => { if (x > 1) return 1; }; Func<int> F2 = delegate { }; Func<int, string> F3 = x => { if (x > 1) return "a"; return x; }; Func<Task<int>> F4 = async () => { }; Func<Task<int>> F5 = async () => { return "s"; };
  void Th(int i, object o, Exception e, ArgumentException ae) { try { throw null; throw o; throw e ?? ae; } catch (object) { } catch (Dictionary<int, int> q) { } catch (ArgumentException) { throw; } }
  void R<T, U>(T t, U u) where U : class { var a = t is U; var b = u is T; var c = t as U; var d = u as T; var e = t as string; bool f = t is int; }
  string Str(int i) => $"{x1} {x2:X} {x3,4} {i}";
}
class B1 { public B1(int x) { } } class B2 : B1 { } class B3 : B1 { public B3() { } } class B4 : B1 { public B4() : base("s") { } B4(int i) : this(1, 2) { } B4(string s) : base() { } } class B5 { private B5() { } public class I : B5 { } } class B6 : B5 { }
