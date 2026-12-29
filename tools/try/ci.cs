using System; using System.Collections.Generic; using System.Diagnostics.CodeAnalysis;
class H { } 
static partial class U {
  static H a => new(); static H? b => null;
  static readonly Dictionary<string, Func<H>> F = new Dictionary<string, Func<H>>(StringComparer.Ordinal) { ["a"] = static () => a, ["b"] = () => null! };
  static readonly Dictionary<string, Func<H?>> G = new() { ["a"] = static () => b, ["b"] = () => null }; static readonly Dictionary<string, Func<H?>> G2 = new() { { "b", () => null } };
  static readonly List<Func<H>> L = new List<Func<H>> { static () => a, () => b! };
  static readonly List<Func<H>> L2 = [static () => a, () => b!];
  static readonly Dictionary<string, List<Func<H>>> K = new() { ["a"] = { static () => a, () => b! } };
  static readonly Func<H>[] Z = { static () => a, () => b! };
  static void M() { var d = new Dictionary<string, Func<H, H>> { ["x"] = h => h, ["y"] = h => { return h; } }; d["z"] = h => h; }
  private static partial bool T(string o, [NotNullWhen(true)] out string? x, [DisallowNull] string? y);
  [return: MaybeNull] private static partial T Q<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] T>(T x);
}
static partial class U {
  private static partial bool T(string o, out string? x, [AllowNull] string? y) { x = null; return false; }
  private static partial T Q<T>(T x) => x;
  static Action W<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] X>(X x) => () => Console.Write(x);
}
class Dam { 
  static Func<Type> A([DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] Type t) => () => t;
  static async System.Threading.Tasks.Task<Type> B<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] T>([DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] Type t) { await System.Threading.Tasks.Task.Yield(); Console.Write(typeof(T)); return t; }
  static IEnumerable<Type> C([DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] Type t) { yield return t; }
  static void D() { Type F([DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] Type t) { Func<Type> f = () => t; return f(); } F(typeof(int)); }
  static void G<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] T>() { T H<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.All)] U>(T t, U u) => t; H<int>(default!, 1); Func<T, T> x = z => z; }
  public virtual int P { get; private set; } public virtual int Q { get; internal set; }  public virtual int R { get; protected set; } internal virtual int S { get; private set; }
}
