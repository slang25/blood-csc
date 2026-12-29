using System; using System.Collections.Generic; using System.Linq;
static class X { public static void Foo<T>(this List<T> l) { } public static void Foo2<T>(this List<T> l, Func<T, int> t) { } public static void Foo3<T>(this List<T> l, int x) { } 
 public static void Foo4<T>(this List<T> l) { } public static void Foo4<T>(this List<T> l, int x) { } }
class C
{
    void F(C c) { c.Foo(); c.Foo2(x => 1); c.Foo3(1); c.Foo3(""); c.Foo4(); c.Foo4(1); c.Foo4(""); 5.Select(x => x); 5.First(); 5.ToList(); 5.Where(x => true); c.Foo(1); c.Count(); c.Any(); c.Any(x => x); }
}
