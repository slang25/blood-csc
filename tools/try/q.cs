using System;
[Flags] public enum BE : byte { A = 1, B = 2 }
public class C { float f; double g; double[] arr; double P => g; 
 object a(double x) => (double)x; object b(float x) => (double)(float)x; object c() => (double)g; object c2() => (float)f; object d() => (double)P; object e() => (double)arr[0];
 object h(decimal m) => (double)(float)m; object i(decimal m) => (double)m; object j(int m) => (double)m; object k(object m) => (double)m; object l(double? x) => (double)x; object l2(double? x) => (double?)x;
 double m(double x, double y) => (double)(x + y); double n(double x, double y) => (float)(x * y) + 1; double o(double x, double y) => (double)(float)(x * y);
 bool q(BE? x) => (x & BE.A) == 0; bool q2(BE? x) => (x & BE.A) != BE.B; bool q3(BE x) => (x & BE.A) == 0; BE? q4() => 0; bool q5(BE? x) => x == 0; float? r(float? x) => (float?)x; float? r1(double? x) => (float?)x; long? r2(int? x) => (long?)x; double s(double x) => (double)-x; double t(double x) => x; double u(double x) => (double)(x == 1 ? x : 2.0); double v(double? x) => (double)(x ?? 1.0); double w(ref double x) => (double)x; unsafe double z(double* x) => (double)*x; }
