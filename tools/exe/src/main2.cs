using System;
using System.Threading.Tasks;
class Start
{
    static async Task Main()
    {
        await Task.Delay(1);
        Action a = () => Console.WriteLine("x");
        a();
    }
    int After() => 3;
    class Nested { void M() { } }
}
class Last { }
