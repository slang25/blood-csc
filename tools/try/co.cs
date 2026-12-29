using System; using System.Runtime.InteropServices;
namespace Microsoft.CodeAnalysis { sealed class EmbeddedAttribute : Attribute { } }
class A { void M(decimal a = 0, decimal b = 1.5m, decimal c = default, decimal? d = null, decimal? e = 2m, decimal f = -3, DateTime g = default, params decimal[] h) { } int this[decimal x = 4] => 1; void L(int c) { int F(decimal q = 7) => c; F(); var g = (decimal z = 3) => 1; }
 static class P { static class Q { [DllImport("zq")] public static extern void X(); } [DllImport("zp")] public static extern void X(); static class R { [DllImport("zr")] public static extern void X(); } } }
class B { [DllImport("b")] static extern void X(); static class C { [DllImport("c")] static extern void X(); } [DllImport("b2")] static extern void Y(); }
