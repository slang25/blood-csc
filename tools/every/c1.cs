using System;
class C
{
    static int A() { int x1 = 0; Test1(out int x1); Test2(Test1(out int x2), out int x2); return x1; }
    static object Test1(out int x) { x = 1; return null; }
    static void Test2(object y, out int x) { x = 1; }
    void F(C c) { var (x, y) = c; (int p, int q) = Test1; (x, y) = c; }
}
