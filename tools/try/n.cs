class C {
  byte? A() { return 2; }
  long? B() { return 2; }
  double? D() { return 2; }
  decimal? E() { return 2; }
  float? F() => 2;
  short? G(bool b) => b ? 3 : null;
  uint? H() => 7;
  byte? I(int x) { byte? y = null; y = 3; if (x > 1) y ??= 4; return y; }
  bool J(byte? x) => x == 5;
  bool J2(long? x) => x == 5;
  bool J3(double? x) => x > 5;
  bool J4(decimal? x) => x > 5;
  byte? K(int x) => x switch { 1 => 1, 2 => 2, _ => null };
  long? L() { const byte q = 4; return q; }
  ulong? M() => 4;
  object N() => (byte?)4;
  (byte, long?) O() => (4, 5);
}
class NC2 { byte? a() => 2; double? b() => 1; long? c() => 5; float? d() => 2.5f; object e() => (byte?)3; ulong? f() => 1; short? g(bool x) => x ? (short)1 : null; double? h() => 1.5f; }
