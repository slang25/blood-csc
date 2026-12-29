namespace N.M { public partial class P { int z; public interface Q { } }
#line 100
class L1 { int A() { return 1; }
#line 7 "other.cs"
int B() { return 2; }
#line hidden
int C() { System.Console.WriteLine(2); return 3; }
#line default
int D() { return 4; } int E() {
System.Console.WriteLine(1);
#line hidden
System.Console.WriteLine(2);
#line 20 "../up/x.cs"
System.Console.WriteLine(3);
#line default
System.Console.WriteLine(4); return 1; }
#line 5 "/abs/./q//y.cs"
int G() { return 6; }
#line 9 "C:\\w\\z.cs"
int H() { return 6; }
}
#if NEVER
#line 1 "never.cs"
#endif
}