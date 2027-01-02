using System;
using System.Threading.Tasks;

var started = DateTime.Now;
await Task.Delay(10);
Console.WriteLine(DateTime.Now - started);
await Later(3);

async Task Later(int n)
{
    await Task.Yield();
    Console.WriteLine(n + args.Length);
}
