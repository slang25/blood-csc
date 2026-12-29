using System;
#pragma warning disable
public struct S
{
    static Action a;
    public readonly event Action E { add { a += value; } remove { } }
    public event Action F { add { } remove { } }
    public event Action G;
    public readonly void M() { E += () => {}; F += null; G += null; }
}
public readonly struct R
{
    public event Action E { add { } remove { } }
    public static event Action G;
    public void M() { E += () => {}; }
}
