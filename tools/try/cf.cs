using System; using System.Collections.Generic; using System.Threading.Tasks; using System.Runtime.CompilerServices;
class R<T> where T : class {
  readonly Dictionary<string, Func<string, T>> b = []; readonly object l = new(); volatile Dictionary<string, Func<string, T>> f;
  readonly Func<string, T> d; readonly ConditionalWeakTable<string, StrongBox<T>> c = new(); volatile bool x;
  public R(T d) => this.d = _ => d;
  public R(Func<string, T> d) => this.d = d;
}
class R3 { object l = new(); Func<int, string> d; public R3(string d) => this.d = _ => d;  public R3(int d) { this.d = _ => d.ToString(); } }
class R4 { List<int> l = []; Func<int, string> d; public R4(string d) => this.d = _ => d; }
class R5 { List<int> l = new List<int>(); Func<int, string> d; public R5(string d) => this.d = _ => d; }
