#nullable disable
partial class P1<T, U> where T : U where U : T { }
#nullable enable
partial class P1<T, U> { void M(T t, U u) { t.ToString(); u.ToString(); } }
class P2<T, U> where T : U where U : T { void M(T t, U u) { t.ToString(); u.ToString(); } }
