// Calls that others take over: é, 😀 and more than 240 bytes of text, as shorter files have another way of hashing them altogether.
using System;
using Ext;

var c = new C();
Console.WriteLine(c.Name("a"));
Console.WriteLine(c?.Name("b"));
Console.WriteLine("x".Twice());
Console.WriteLine(Ex.Twice("y"));
Console.WriteLine(c.Of<int, string>(1, "s") + new G<long>().Get(5L));
Console.WriteLine(Local.Stat<int>(3));
Local.In();

public class C { public string Name(string x) => "C" + x; public string Of<T, U>(T t, U u) => "Of"; }
public class G<T> { public string Get(T t) => "Get"; }
static class Local { public static string Stat<T>(T t) => "Stat"; public static void In() => Console.WriteLine(Stat("a")); }
namespace Ext { static class Ex { public static string Twice(this string s) => s + s; } }
