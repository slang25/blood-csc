#nullable enable

using System.Diagnostics.CodeAnalysis;
public class C
{
    [return: NotNullIfNotNull("p")]
    public string? M0(string? p)
    {
        if (p is null)
        {
            return null;
        }

        if (p is object)
        {
            return null; // 1
        }

        if (p is object)
        {
            return M1(); // 2
        }

        if (p is object)
        {
            return p;
        }

        p = "a";
        return M1(); // 3
    }

    string? M1() => null;
}
