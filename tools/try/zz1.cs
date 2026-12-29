using System;
public class A { public void M() { static bool loc(string a, string b) => a == b; Console.WriteLine(loc("a","b")); } }
class B { public void M() { static bool loc(string a, string b) => a == b; Console.WriteLine(loc("a","b")); } }
static class C { public static void M() { static bool loc(string a, string b) => a == b; bool loc2(string a) => a == "b"; Console.WriteLine(loc("a","b")); Console.WriteLine(loc2("b")); } }
class D<T> { public void M() { static bool loc(string a, string b) => a == b; Console.WriteLine(loc("a","b")); } }
