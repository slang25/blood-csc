using System;
[Flags] enum E { None, A=16, B=32, AB=48, All=255 }
class D { E? f; E? g;
  bool M() => (f & g) != 0;
  bool N() => f == 0;
  bool O(E? x) => x == E.A;
  E? P() => 0;
}
