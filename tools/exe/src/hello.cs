// A program of statements, with what they can declare.
using System;
using System.Collections.Generic;
using System.Linq;

var count = args.Length;
Console.WriteLine("hello " + count);
var twice = (int x) => x * 2 + count;
foreach (var a in args.Where(a => a.Length > count)) Console.WriteLine(a);
int Add(int a, int b) { return a + b + count; }
static string Name(Thing t) => t.Name ?? "none";
Console.WriteLine(Add(twice(1), 2));
{
    var inner = new Thing("x");
    Func<string> f = () => inner.Name + count;
    Console.WriteLine(f());
}
if (count > 3)
{
    Console.WriteLine(Name(new Thing("y")));
}
var pair = new { A = 1, B = "b" };
Console.WriteLine(pair);

record Thing(string Name);
class Other { public static List<int> All = new() { 1, 2, 3 }; }
