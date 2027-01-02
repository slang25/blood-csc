using System;

abstract class N { public N Parent; public int Kind; public N Left, Right; }
class Fn : N { }
class Stmt : N { }
class Local : Stmt { }
class Member : N { }
class Assign : N { }
class Binary : N { }
class If : Stmt { public N Else; }
class Block : Stmt { }

static class P
{
    static N Field(N n) => n.Left;
    static bool Is(N a, N b) => a == b;
    static (N, bool)? Check(N n) => n.Left is null ? null : (n.Left, n.Kind > 0);

    static bool Covers(N node, Func<N, bool> reach = null)
    {
        for (var n = node; n is not null; n = n.Parent)
        {
            switch (n)
            {
                case Fn fn:
                    if (Is(fn, node)) return true;
                    if (!Is(fn, n)) return false;
                    break;
                case Local or Member:
                    return false;
                case Assign { Kind: 8725 } a when Field(a.Left) is not null:
                    return true;
                case Binary { Kind: 8688 } b when Field(b.Left) is { } f && Is(b.Right, f):
                    return true;
                case If s when n == node || !Is(node, s.Else):
                    if (Check(s) is var (f2, isNull) && (isNull ? Is(s, f2) : Is(f2, s))) return true;
                    break;
                case Stmt { Parent: Block block } e when Field(e) is { } a2 && Field(a2) is { } f3 && Array.Exists(new[] { block }, x => Is(x, e) && Check(x) is (var f4, false) && Is(f4, f3)):
                    return true;
            }
        }
        return false;
    }

    static void Main()
    {
        var b = new Block(); var s = new Stmt { Parent = b, Left = b }; b.Left = s;
        Console.WriteLine(Covers(new Fn()) + " " + Covers(new Member()) + " " + Covers(new Assign { Kind = 8725, Left = s }) + " " + Covers(s) + " " + Covers(new If { Left = b }) + " " + Covers(new Binary { Kind = 8688 }));
    }
}
