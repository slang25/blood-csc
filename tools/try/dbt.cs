#nullable enable
using System; using System.Collections.Generic;
class A {
  IEnumerable<string>? a; IEnumerable<string?>? c; Func<string, string?>? f; Func<string, string>? g; Dictionary<string, List<string>>? h; IList<int>? i; IList<int>? j;
#nullable disable
  IEnumerable<string> q;
#nullable enable
  static T Id<T>(T x) => x;
  object M1() => a ?? c!;  object M2() => a ?? a!; object M3() => a ?? q; object M4() => q ?? a!; object M5(bool b) => b ? a! : c!; object M6(bool b) => b ? a! : q;
  object M7() => f ?? g!; object M8(bool b) => b ? f! : f!; object M9() => i ?? j!; object M10() => a ?? []; object M11() => a ?? Id(a!); object M12() => a ?? Id<IEnumerable<string>>(a!);
  object M13() => h ?? new(); object M14() => a ?? new List<string>(); object M15() => a ?? new List<string?>()!; object M16(bool b) => b ? a! : new List<string>();
  object M17() => f ?? (s => s); object M18(bool b) => b ? null! : Id(a!); IEnumerable<string> M19(bool b) => b ? Id(a!) : throw null!; object M20(string? s) => a ?? s!.Split(' ');
  IEnumerable<object> M21() => a ?? (IEnumerable<object>)c!; object M22() => a as IEnumerable<string> ?? a!; object M23(IEnumerable<string>? z) { var t = a; return t ?? z!; }
}
