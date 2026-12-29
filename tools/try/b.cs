[System.Flags] enum E { None, A=16, B=32, AB=48, All=255 }
class D { E f; int g; bool Q() => false;
  int G1() {
   var x = g;
   bool a = (x & 48) == 16; bool b = (x & 48) == 32;
   if (a ^ b) { x &= ~48; }
   return x; }
  E G2() {
   var x = f;
   bool a = (x & E.AB) == E.A; bool b = (x & E.AB) == E.B;
   if (a ^ b) { x &= ~E.AB; }
   return x; }
  int G3() {
   var x = g;
   bool a = (x & 48) == 16; bool b = (x & 48) == 32;
   if (a ^ b) { Q(); }
   return x; }
  E G4() {
   var x = f;
   bool a = (x & E.AB) == E.A; bool b = (x & E.AB) == E.B;
   if (a ^ b) { Q(); }
   return x; }
  E G5() {
   var x = f;
   bool a = x == E.A; bool b = x == E.B;
   if (a ^ b) { x &= ~E.AB; }
   return x; }
  E G6() {
   var x = f;
   E a = x & E.A; E b = x & E.B;
   if (a == b) { x &= ~E.AB; }
   return x; }
}
