using System;
class C<T> { void V() { } int I; void A(string s) { } void A2() { int z = A.B; z = A.B(); z = this.A.B; z = (() => 1).X; z = null.X; z = V().X; string t = nameof(A.B); t = nameof(this.A.B); 
  C<T>.A.X(); z = C<T>.A.X; A.B++; A.B = 1; z = (A).B; z = A[1]; z = A.B.C; z = default.X; z = (1, null).X; z = A2.GetType(); } }
