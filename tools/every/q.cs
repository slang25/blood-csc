enum E { A, B, C } enum F { A, B }
class C { 
 int A(object o) { switch (o) { case 1: return 1; case E.B: return 2; } return 0; }
 int B(object o) { switch (o) { case E.B: return 1; case F.B: return 2; case 1: return 3; } return 0; }
 int D(object o) { switch (o) { case E.B: return 1; case E.B: return 2; } return 0; }
 int G(object o) { switch (o) { case 1: goto case E.B; case E.B: return 2; } return 0; }
 int H(object o) { switch (o) { case 1: goto case 1; case E.B: goto case 1; } return 0; }
}
