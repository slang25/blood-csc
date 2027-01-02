using System;
using static System.Console;

WriteLine(Describe(args));
Count++;
WriteLine(Count);

public partial class Program
{
    static int Count = 3;
    static string Describe(string[] a) => string.Join(",", a);
}

namespace Inner
{
    class A { }
}
