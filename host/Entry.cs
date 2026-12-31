using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Loader;
using System.Text;

namespace Host;

/// <summary>
/// What `csc` calls, by address. Nothing here may mention a type of Roslyn's: those can only be found once
/// <see cref="Start"/> has said where they are. In a library made ahead of time (`aot/`) the same functions have names, and
/// there is no <see cref="Start"/>, as Roslyn is in it.
/// </summary>
public static unsafe class Entry
{
    static string roslyn = "";
    static byte[] reply = [];

    /// <summary>Says which folder Roslyn is in, in UTF-8.</summary>
    [UnmanagedCallersOnly]
    public static int Start(byte* folder, nuint length)
    {
        roslyn = Encoding.UTF8.GetString(folder, (int)length);
        AssemblyLoadContext.GetLoadContext(typeof(Entry).Assembly)!.Resolving += Find;
        return 0;
    }

    static Assembly? Find(AssemblyLoadContext context, AssemblyName name)
    {
        var path = name.CultureInfo is { Name: not "" } c ? $"{roslyn}/{c.Name}/{name.Name}.dll" : $"{roslyn}/{name.Name}.dll";
        return File.Exists(path) ? context.LoadFromAssemblyPath(path) : null;
    }

    /// <summary>Takes a request, see <see cref="Session"/>, and starts on it.</summary>
    [UnmanagedCallersOnly(EntryPoint = "csc_begin")]
    public static int Begin(byte* request, nuint length)
    {
        var all = new ReadOnlySpan<byte>(request, (int)length).ToArray();
        return Guard(() => Only.Begin(all)) ? 0 : 1;
    }

    /// <summary>Waits for what the generators made. How long the reply is, for <see cref="Take"/>.</summary>
    [UnmanagedCallersOnly(EntryPoint = "csc_generated")]
    public static long Generated()
    {
        Guard(() => reply = Only.Generated());
        return reply.Length;
    }

    /// <summary>Waits for the analyzers. The request has the compiler's own warnings that a suppressor may have a say in.</summary>
    [UnmanagedCallersOnly(EntryPoint = "csc_finish")]
    public static long Finish(byte* request, nuint length)
    {
        var all = new ReadOnlySpan<byte>(request, (int)length).ToArray();
        Guard(() => reply = Only.Finish(all));
        return reply.Length;
    }

    /// <summary>Copies the last reply.</summary>
    [UnmanagedCallersOnly(EntryPoint = "csc_take")]
    public static int Take(byte* to, nuint length)
    {
        reply.AsSpan(0, (int)Math.Min(length, (nuint)reply.Length)).CopyTo(new Span<byte>(to, (int)length));
        reply = [];
        return 0;
    }

    /// <summary>Answers requests on a socket until none has come for a while.</summary>
    [UnmanagedCallersOnly(EntryPoint = "csc_serve")]
    public static int Serve(byte* path, nuint length)
    {
        var at = Encoding.UTF8.GetString(path, (int)length);
        return Guard(() => Serving(at)) ? 0 : 1;
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    static void Serving(string at) => Server.Run(at);

    /// <summary>An exception must not get out to a caller that is not .NET.</summary>
    static bool Guard(Action what)
    {
        try { what(); return true; }
        catch (Exception e) { reply = Wire.Failed(e); return false; }
    }

    /// <summary>The one session there is when the compiler has us in its own process.</summary>
    static class Only
    {
        static Session? session;

        [MethodImpl(MethodImplOptions.NoInlining)]
        public static void Begin(byte[] request) => session = new Session(request, serving: false);
        [MethodImpl(MethodImplOptions.NoInlining)]
        public static byte[] Generated() => session!.Generated();
        [MethodImpl(MethodImplOptions.NoInlining)]
        public static byte[] Finish(byte[] request) => session!.Finish(request);
    }
}

/// <summary>Numbers are little-endian; text and bytes have their length before them. A reply starts with 0, or with 1 and why it failed.</summary>
static class Wire
{
    public static void Put(this BinaryWriter w, string s) => w.Put(Encoding.UTF8.GetBytes(s));
    public static void Put(this BinaryWriter w, byte[] b) { w.Write(b.Length); w.Write(b); }
    public static string Text(this BinaryReader r) => Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));
    public static string[] Texts(this BinaryReader r) { var all = new string[r.ReadInt32()]; for (var i = 0; i < all.Length; i++) all[i] = r.Text(); return all; }

    public static byte[] Reply(Action<BinaryWriter> what)
    {
        var m = new MemoryStream();
        var w = new BinaryWriter(m);
        w.Write((byte)0);
        what(w);
        return m.ToArray();
    }

    public static byte[] Failed(Exception e)
    {
        while (e is AggregateException { InnerException: { } x }) e = x;
        var m = new MemoryStream();
        var w = new BinaryWriter(m);
        w.Write((byte)1);
        w.Put(e.ToString());
        return m.ToArray();
    }
}
