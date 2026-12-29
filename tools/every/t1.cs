#nullable enable
abstract class A1
{
    public abstract string?[] P1 {get; set;} 
    public abstract int this[string?[] x] {get; set;} 
    public abstract int M(string?[] x);
}
class B1 : A1
{
    public override string[] P1 {get; set;} = null!;
    public override int this[string[] x] { get => 0; set {} } 
    public override int M(string[] x) => 0;
}
