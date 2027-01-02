using System;
if (args.Length == 0) return 1;
Console.WriteLine(args[0]);
return Helper.Of(args.Length);

static class Helper { public static int Of(int x) => x > 2 ? x : 0; }
