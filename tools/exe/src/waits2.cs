using System;
using System.Collections.Generic;
using System.Threading.Tasks;

await foreach (var x in Numbers()) Console.WriteLine(x);
if (args.Length > 1) return 2;
Func<Task<int>> f = async () => { await Task.Delay(1); return args.Length; };
return await f();

static async IAsyncEnumerable<int> Numbers() { yield return 1; await Task.Delay(1); yield return 2; }
