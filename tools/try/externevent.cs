#pragma warning disable
public class C
{
    public static extern event System.Action E;
    public extern event System.Action E2;
    public event System.Action E3;
    void M() { E += null; E2 += M; E2 -= M; }
}
