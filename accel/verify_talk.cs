// A test program that says what it is told to, to compare how it is reported. For accel/verify_test.py.
// SAY has what to do, separated by blanks.
using System.IO.Pipes; using System.Text;

string pipe = args[Array.IndexOf(args, "--dotnet-test-pipe") + 1]; bool listing = args.Contains("--list-tests");
string execution = "e1", instance = "i1"; NamedPipeClientStream? to = null; int code = 0; var seen = new StringBuilder();

byte[] Bytes(string s) => Encoding.UTF8.GetBytes(s);
byte[] Field(int id, byte[] v) => [.. BitConverter.GetBytes((ushort)id), .. BitConverter.GetBytes(v.Length), .. v];
byte[] Text(int id, string v) => Field(id, Bytes(v));
byte[] Fields(params byte[][] all) => [.. BitConverter.GetBytes((ushort)all.Length), .. all.SelectMany(x => x)];
byte[] List(int id, params byte[][] all) => Field(id, [.. BitConverter.GetBytes(all.Length), .. all.SelectMany(x => x)]);
void Connect() { to = new(".", pipe, PipeDirection.InOut); to.Connect(5000); }
byte[] Send(int id, byte[] body)
{
    to!.Write([.. BitConverter.GetBytes(body.Length + 4), .. BitConverter.GetBytes(id), .. body]); to.Flush();
    var size = new byte[4]; to.ReadExactly(size); var answer = new byte[BitConverter.ToInt32(size)]; to.ReadExactly(answer); return answer;
}
void Greet(params (int, string?)[] other)
{
    var p = new SortedDictionary<int, string> { [0] = "1", [1] = "X64", [2] = ".NET 11.0.0", [3] = "os", [4] = "1.0.0;1.1.0;1.2.0;1.3.0", [5] = "TestHost", [6] = "m", [7] = execution, [8] = instance, [10] = listing ? "discover" : "run" };
    foreach (var (k, v) in other) if (v == null) p.Remove(k); else p[k] = v;
    var a = Send(9, [.. BitConverter.GetBytes((ushort)p.Count), .. p.SelectMany(x => (byte[])[(byte)x.Key, .. BitConverter.GetBytes(Bytes(x.Value).Length), .. Bytes(x.Value)])]);
    for (int i = 6, n = BitConverter.ToUInt16(a, 4); n > 0; n--) { int l = BitConverter.ToInt32(a, i + 1); seen.AppendLine($"answer {a[i]} " + (a[i] == 0 ? "" : Encoding.UTF8.GetString(a, i + 5, l))); i += 5 + l; }
}
void Session(int kind, string uid = "s") => Send(8, Fields(Field(1, [(byte)kind]), Text(2, uid), Text(3, execution)));
byte[] Test(string uid, string name, int state, long took, params byte[][] more) => Fields([Text(1, uid), Text(2, name), Field(3, [(byte)state]), Field(4, BitConverter.GetBytes(took)), .. more]);
void Results(byte[][] good, byte[][] bad) => Send(6, Fields(Text(1, execution), Text(2, instance), List(3, good), List(4, bad)));

foreach (var what in (Environment.GetEnvironmentVariable("SAY") ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries))
    switch (what.Split('=')[0])
    {
        case "hi": Connect(); Greet(); break;
        case "greet": Connect(); Greet([.. what[6..].Split(',').Select(x => x.Split(':', 2)).Select(x => (int.Parse(x[0]), x[1] == "none" ? null : x[1].Replace('_', ' ')))]); break;
        case "again": Greet(); break;
        case "try": instance = "i" + what[4..]; Connect(); Greet((13, what[4..])); break;
        case "newtry": instance = "i" + what[7..]; Connect(); Greet(); break;
        case "execution": execution = what[10..]; break;
        case "start": Session(0); break;
        case "end": Session(1); break;
        case "event": Session(int.Parse(what[6..])); break;
        case "pass": Results([Test("p", "passes", 1, 12_345_678)], []); break;
        case "passnamed": Results([Test(what[10..], what[10..], 1, 10_000)], []); break;
        case "skip": Results([Test("s", "skips", 2, 0), Test("s2", "skips too", 2, 5, Text(5, "why\nnot"))], []); break;
        case "print": Results([Test("o", "prints", 1, 654_321_000_000, Text(6, "out 1\r\nout\t2\n"), Text(7, "err \u001b[31m 1"))], []); break;
        case "fail": Results([], [Test("f", "fails", 3, 61_000_0000, Text(5, "reason"), List(6, Fields(Text(1, "first\nmessage"), Text(2, "A.Problem"), Text(3, "   at A.B.C(String s) in /_/x/y.cs:line 12\r\n   at Z.Y()\n--- End of stack trace from previous location ---\n   at Q.R[T](T t)"))), Text(7, "said"), Text(8, "cried"), Text(10, "1"), Text(11, "2\n3"))]); break;
        case "failnamed": Results([], [Test(what[10..], what[10..], 3, 10_000, List(6, Fields(Text(1, "m"), Text(2, "T"), Text(3, ""))))]); break;
        case "fails": Results([], [Test("f1", "breaks", 4, 1, List(6, Fields(Text(1, "one"), Text(2, "A.One"), Text(3, "   at A()")), Fields(Text(1, "two"), Text(2, "A.Two"), Text(3, "   at B() in /b.cs:line 3")), Fields(Text(1, ""), Text(2, "A.Three")))), Test("f2", "is late", 5, 36_000_000_0000, List(6)), Test("f3", "is stopped", 6, 864_000_000_0000, Text(5, "stopped"), List(6))]); break;
        case "state": Results([Test("x", "odd", int.Parse(what[6..]), 1)], []); break;
        case "nameless": Results([Test("x", "", 1, 1)], []); break;
        case "found": Send(5, Fields(Text(1, execution), Text(2, instance), List(3, Fields(Text(1, "u1"), Text(2, "A.B")), Fields(Text(1, "u2"), Text(2, "A.C(x: \"1\n2\")"), Text(3, "/a/b.cs"), Field(4, BitConverter.GetBytes(12)))))); break;
        case "file": Send(7, Fields(Text(1, execution), Text(2, instance), List(3, Fields(Text(1, "/tmp/a.trx"), Text(2, "trx")), Fields(Text(1, Environment.CurrentDirectory + "/b.log"), Text(4, "u"), Text(5, "one test"))))); break;
        case "files": Send(7, Fields(Text(1, execution), Text(2, instance), List(3, [.. Enumerable.Range(0, int.Parse(what[6..])).Select(i => Fields(Text(1, $"/tmp/f{i}.trx"), Text(7, "trx")))]))); break;
        case "busy": Send(10, Fields(Text(1, execution), Text(2, instance), List(3, Fields(Text(1, "b"), Text(2, "is busy"))))); break;
        case "busies": Send(10, Fields(Text(1, execution), Text(2, instance), List(3, [.. Enumerable.Range(0, int.Parse(what[7..])).Select(i => Fields(Text(1, "b" + i), Text(2, i == 1 ? "a long name" + new string('x', 200) + "end" : "is busy")))]))); break;
        case "devops": Send(11, Fields(Text(1, execution), Text(2, instance), Text(3, "##[group]x"))); break;
        case "tell": foreach (var level in new byte[] { 0, 1, 2, 7 }) Send(12, Fields(Text(1, execution), Text(2, instance), Field(3, [level]), Text(4, $"level {level}\nmore"))); break;
        case "unknown": seen.AppendLine("unknown " + Convert.ToHexString(Send(77, [1, 2, 3]))); break;
        case "help": Send(3, Fields(Text(1, "m"))); break;
        case "out": Console.Out.Write("out " + what[4..].Replace("\\n", "\n").Replace("\\r", "\r")); Console.Out.Flush(); Thread.Sleep(100); break;
        case "err": Console.Error.Write("err " + what[4..].Replace("\\n", "\n")); Console.Error.Flush(); Thread.Sleep(100); break;
        case "many": for (int i = 0; i < 30_000; i++) Console.WriteLine($"line {i}"); break;
        case "tests": for (int i = 0; i < 2000; i++) Results([Test($"t{i}", $"test {i}", 1, 10_000)], []); break;
        case "leave": to!.Dispose(); break;
        case "wait": Thread.Sleep(int.Parse(what[5..])); break;
        case "die": Environment.FailFast("no more"); break;
        case "kill": System.Diagnostics.Process.GetCurrentProcess().Kill(); break;
        case "child": System.Diagnostics.Process.Start("sleep", what[6..]); break;
        case "ready": File.WriteAllText(Environment.GetEnvironmentVariable("SEEN") + ".ready", ""); break;
        case "stubborn": Console.CancelKeyPress += (_, e) => e.Cancel = true; break;
        case "code": code = int.Parse(what[5..]); break;
        default: throw new(what);
    }
if (Environment.GetEnvironmentVariable("SEEN") is { } file) File.WriteAllText(file + ".talk", seen.ToString());
return code;
