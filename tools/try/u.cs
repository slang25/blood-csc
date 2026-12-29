using System;
public class B { public B Parent; public int K; public B First; }
public class C : B { public B List; }
public class D : B { public string S; }
public class T
{
    static C Get(C c) => c;
    Func<B, bool> A(B n, int k)
    {
        switch (n)
        {
            case C c when Get(c) is C e:
                if (k == 1) return x => x == c;
                break;
        }
        return null;
    }
    Func<B, bool> A1(B n, int k)
    {
        switch (n)
        {
            case D d when d.S is { } s:
                switch (k) { case 1: return x => x.Parent != d; case 2: return x => x.K == 3; default: k = 4; break; }
                break;
            case C c when Get(c) is C e:
                if (k == 1) return x => x == c;
                break;
        }
        return null;
    }
    Func<B, bool> A2(B n, int k)
    {
        switch (n)
        {
            case C c when Get(c) is C e:
                if (k == 1) return x => x == c;
                break;
            case D { Parent: B { Parent: C c } } d when c.List == n && Get(c) is C e:
                if (k == 1) return x => x == d;
                break;
        }
        return null;
    }
}
