using System;
using System.Threading.Tasks;

static int One() => 1;

var given = args;
await Task.Yield();
int Count() => given.Length;
Console.WriteLine(One() + Count());
