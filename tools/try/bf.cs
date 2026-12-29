using System; using System.Collections.Generic;
interface I1 { bool Equals(I1 other, int k); int GetHashCode(int x); }
interface I2 : I1 { string ToString(int q); }
class C<T, S> where S : class, I2 {
 bool A(I2 a, I2 b) => a.Equals(b);
 bool B(I2 a, I2 b) => a.Equals(b, 1);
 bool E(S a, S b) => a.Equals(b);
 bool E2(S a, S b) => a.Equals(b, 3);
 bool F(IEqualityComparer<T> a, IEqualityComparer<T> b) => a.Equals(b);
 bool F(IEqualityComparer<T> a, T x, T y) => a.Equals(x, y);
 string G(I2 a) => a.ToString() + a.ToString(3) + a.GetHashCode() + a.GetHashCode(1);
}
