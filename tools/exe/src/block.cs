#nullable enable
{
    System.Console.WriteLine("in a block");
}
;
for (var i = 0; i < 3; i++) System.Console.WriteLine(i);
try { System.Console.WriteLine("x"); } catch (System.Exception e) when (e.Message != "") { throw; } finally { System.Console.WriteLine("y"); }
