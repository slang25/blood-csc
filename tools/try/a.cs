class C {
  static int F(int a) => a; static int G(int x) {
   bool a = (x & 48) == 16; bool b = (x & 48) == 32;
   if (a ^ b) x &= 3;
   return x; }
  static int H(int x) {
   bool a = (F(x) & 48) == 16; bool b = (F(x) & 48) == 32;
   if (a ^ b) x &= 3;
   return x; }
  static bool I(int x) {
   bool a = (F(x) & 48) == 16; bool b = (F(x) & 48) == 32;
   return a ^ b; }
  static int J(int x) {
   int a = F(x); int b = F(x) ;
   return a ^ b; }
  static int K(int x) {
   bool a = (F(x) & 48) == 16; bool b = (F(x) & 48) == 32;
   if (a == b) x &= 3;
   return x; }
  static int L(int x) {
   bool a = (F(x) & 48) == 16; bool b = (F(x) & 48) == 32;
   if (a & b) x &= 3;
   return x; }
}
[System.Flags] enum E { None, A=16, B=32, AB=48, All=255 }
class D { E f; bool Q() => false;
  E G() {
   if (Q()) return E.None;
   var x = f;
   if (!Q()) {
   bool a = (x & E.AB) == E.A; bool b = (x & E.AB) == E.B;
   if (a ^ b) { x &= ~E.AB; }
   bool c = (x & E.AB) == E.A; bool d = (x & E.AB) == E.B;
   if (c ^ d) { x &= ~E.AB; }
   }
   return x; }
}
