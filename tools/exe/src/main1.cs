using System;
namespace Some.Where
{
    class Zero { public int X; }
    static class Start
    {
        static readonly Func<int, int> f = x => x + 1;
        static int Main(string[] args)
        {
            Console.WriteLine(f(args.Length));
            return 0;
        }
        public static void After() { }
    }
}
