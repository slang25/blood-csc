using System; using System.Linq; using System.Collections.Generic;
class V { public static implicit operator V(int a) => null; public static implicit operator int(V v) => 1; public static implicit operator V(DateTime d) => null; public static implicit operator DateTime(V v) => default; }
class U { static Func<string, int> F = s => s.Where(c => c > 'a').Count(); static List<int> L = new List<int>().Select(x => x + 1).ToList();
 V A(bool b, V v) => b ? 1 : v; V B(bool b, V v, DateTime d) => b ? v : d; object C(bool b) => b ? 1 : 2L; uint D(uint a, ulong b) => a * 1 + (uint)(b * 1) + a * 0 + (a + 0) + (a - 0) + (uint)(0 + b) ; byte H(bool b, byte c) => b ? c : (byte)1; long G(bool b, long c) => b ? c : 1; short G2(bool b, short c) => b ? c : (short)5;
 static void T(int a = 1, decimal d = 0m, DateTime t = default, Guid g = default, decimal e = 5.5m) { } static void E(DateTime x) { T(1, t: x); T(1, g: Guid.NewGuid(), t: x); T(e: 7m, a: x.Day); }
 static void Fire(U u, Der e, IDisposable i) { Action a = u.Dispose; Action b = e.Go; Action c = e.Dispose; Action d = e.Other; Action f = i.Dispose; } public void Other() { } public void Dispose() { } }
class Der : Bas, IDisposable, IG { public void Dispose() { } public void Other() { } } interface IG { void Go(); } class Bas { public void Go() { } }
