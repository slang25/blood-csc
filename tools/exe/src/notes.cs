#nullable enable
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

[AttributeUsage(AttributeTargets.All, AllowMultiple = true)]
class SaysAttribute(string what) : Attribute { public string What => what; }

static class P
{
    static Task Fail(bool x) => Task.FromException(new Exception(x.ToString()));

    [Says("\uD800x"), Says("\uDC00\uD800"), Says("\uD83D\uDE00é")]
    static async Task<int> Loops(string[]? more)
    {
        var n = 0;
        foreach (var s in (string[])["a", "b"]) { await Task.Yield(); n += s.Length; }
        foreach (var s in (string?[])["a", null]) { await Task.Yield(); n += s?.Length ?? 0; }
        foreach (var s in (IEnumerable<string>)["a", "b"]) { await Task.Yield(); n += s.Length; }
        foreach (var s in more ?? ["c"]) { await Task.Yield(); n += s.Length; }
        foreach (var s in (IReadOnlyList<string>)(["d"])) { await Task.Yield(); n += s.Length; }
        return n;
    }

    static readonly string[] rest = ["r"];
    static Task<int> Count(List<string> all, List<string?> more) => Task.FromResult(all.Count + more.Count);
    static async Task<int> Lists(IReadOnlyList<string> ids, bool x, string?[] odd)
    {
        var all = new List<string>(ids.Count > 0 ? ["--uid", .. ids] : rest);
        var more = new List<string?>(x ? odd : [null, .. ids]);
        string[] own = [.. rest, .. all];
        return await Count(all, more) + own.Length + await Count([.. ids, "x"], [null]);
    }

    static async Task Main()
    {
        Console.WriteLine(((Func<bool, Task>)Fail).Method.Name + await Loops(null) + await Lists(["a"], true, ["b", null]));
        Console.WriteLine(((Func<string, string?>)(x => x + "!"))("x"));
    }
}
