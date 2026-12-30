using System.Net.Sockets;

namespace Host;

/// <summary>
/// Keeps Roslyn and the analyzers loaded from one compilation to the next. Each has a connection of its own: a request
/// and a reply for the generators, then the same for the analyzers. All have their length before them.
/// </summary>
static class Server
{
    static readonly TimeSpan Patience = TimeSpan.FromMinutes(10), Breath = TimeSpan.FromSeconds(3);

    public static void Run(string path)
    {
        // whoever has this is the server; the file stays, as taking it away would let two in
        FileStream only;
        try { only = new(path + ".lock", FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None); }
        catch (IOException) { return; }
        using var _ = only;
        File.Delete(path);
        // not where the first of them happened to be
        Directory.SetCurrentDirectory(Path.GetDirectoryName(path)!);
        using var listener = new Socket(AddressFamily.Unix, SocketType.Stream, ProtocolType.Unspecified);
        listener.Bind(new UnixDomainSocketEndPoint(path));
        File.SetUnixFileMode(path, UnixFileMode.UserRead | UnixFileMode.UserWrite);
        listener.Listen(256);
        var busy = 0;
        var used = false;
        while (!Shared.Full)
        {
            if (!listener.Poll(used ? Breath : Patience, SelectMode.SelectRead))
            {
                if (Volatile.Read(ref busy) > 0) continue;
                if (!used) break;
                // a pause: a large project leaves gigabytes that are of no use to the next one
                used = false;
                GC.Collect(GC.MaxGeneration, GCCollectionMode.Aggressive, blocking: true, compacting: true);
                continue;
            }
            used = true;
            var s = listener.Accept();
            Interlocked.Increment(ref busy);
            new Thread(() => { try { Answer(s); } catch (Exception e) when (e is IOException or SocketException) { } finally { s.Dispose(); Interlocked.Decrement(ref busy); } }).Start();
        }
        File.Delete(path);
        // those that are in line get no answer, and do it themselves (`reply` in host.blood)
        while (Volatile.Read(ref busy) > 0) Thread.Sleep(20);
    }

    static void Answer(Socket s)
    {
        using var stream = new NetworkStream(s);
        if (Read(stream) is not { } first) return;
        Session session;
        try { session = new(first, serving: true); }
        catch (Exception e) { Write(stream, Wire.Failed(e)); return; }
        Write(stream, Guard(session.Generated));
        if (Read(stream) is { } second) Write(stream, Guard(() => session.Finish(second)));
        else session.Cancel();
    }

    static byte[] Guard(Func<byte[]> what) { try { return what(); } catch (Exception e) { return Wire.Failed(e); } }

    static byte[]? Read(Stream s)
    {
        var head = new byte[4];
        if (s.ReadAtLeast(head, 4, throwOnEndOfStream: false) < 4) return null;
        var all = new byte[BitConverter.ToInt32(head)];
        return s.ReadAtLeast(all, all.Length, throwOnEndOfStream: false) == all.Length ? all : null;
    }

    static void Write(Stream s, byte[] b) { s.Write(BitConverter.GetBytes(b.Length)); s.Write(b); }
}
