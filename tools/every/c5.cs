using System;
class C { C f1, f2, f3, f4, f5; int g1, g2; C P; static int s1;
 void A() { var q = System.Foo; q = System.Foo.X; System.Foo(); System.Foo.X(); string s = nameof(System.Foo); s = nameof(System.Foo.X); s = nameof(f1); s = nameof(this.f2); s = nameof(f3.f4); s = nameof(C.f5); s = nameof(C.s1); s = nameof(this.g1); s = nameof(P.g2); }
}
