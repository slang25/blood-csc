using System;
namespace N { file class L<T> { public T X; public class In { } } file static class E { public static int Twice(this int x) => x * 2; }
 public class P { public object F() => new L<int>().X + 3.Twice(); object G() => new L<string>.In(); [My(typeof(L<>))] void H() {} } }
class MyAttribute : Attribute { public MyAttribute(Type t) {} }
file interface IQ { void M(); }
class Q : IQ { void IQ.M() {} }
file record R(int A);
