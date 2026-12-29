struct P { public int a, b; public static readonly P None = default; }
struct Q { public int a, b; public static readonly Q None = default(Q); }
class R { static P p = default; static int i = default; static string s = default; static System.DayOfWeek d = default; }
class R2 { static P p = default; static int i = 3; }
class R3<T> { static T p = default; }
class R4<T> { static T p = default(T); P q = default; int? n = default; }
class R5 { static int? p = default; }
class R6 { static decimal p = default; static System.IntPtr q = default; static int? r = null; }
class R7 { static nint p = default; }
class R8 { static int? p = null; }
class R9 { static P P1 { get; } = default; }
class S1 { static P p = default; static decimal d = default; }
class S2 { static decimal d = 0m; decimal e = 0m; System.IntPtr q = default; }
class S3 { static decimal d = 0m; static int i = 1; static P p = default(P); static object o = null; }
