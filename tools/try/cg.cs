using System; using System.Collections.Generic; using System.Threading.Tasks;
class U {
  bool Is() => true; object Make(object c, int t, object[] p) => null; void W(Func<object, object> f, Action a) { } void Log(object o) { }
  void A<T>(T c, int t) where T : class { try { var p = new object[2]; if (Is()) { p = [.. p, c]; } W(z => Make(z, t, p), () => { Log(c); }); } finally { } }
  void B<T>(T c, int t) where T : class { try { var p = new object[2]; if (Is()) { p = [.. p, c]; } W(z => Make(z, t, p), null); } finally { } }
  void C<T>(T c, int t) where T : class { try { var p = new object[2]; W(z => Make(z, t, p), () => { Log(c); }); } finally { } }
  void D<T>(T c, int t) where T : class { try { var p = new object[2]; W(null, () => { Log(c); }); W(z => Make(z, t, p), null); } finally { } }
  void E<T>(T c, int t) where T : class { try { var p = new object[2]; W(z => Make(z, t, p), () => { Log(p); }); } finally { } }
  void F<T>(T c, int t) where T : class { try { var p = new object[2]; W(z => Make(z, t, p), () => { Log(null); }); } finally { } }
}
