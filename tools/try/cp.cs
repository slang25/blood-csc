using System; using System.Collections.Generic; using System.Threading; using System.Threading.Tasks;
class P<T> { public P(Func<T> f) { } public P(Func<string, T> f, int a) { } public P(Func<string, List<T>> f, string? a) { } }
class N<T> { public N(Func<T?> f) { } }
class G {
 Task<T> A<T>(CancellationToken c) => new Task<T>(() => default, c);
 Task<T> A2<T>(CancellationToken c) => new Task<T>(() => default!, c);
 Task<T> A3<T>(CancellationToken c) where T : new() => new Task<T>(() => new T(), c);
 P<T> B<T>() where T : new() => new P<T>(() => new T());
 P<T> B2<T>() where T : new() => new P<T>(x => new T(), 1);
 P<T> B3<T>() where T : new() => new P<T>(x => new List<T>(), "");
 P<T> B4<T>() where T : class, new() => new P<T>(() => new T());
 P<T> B5<T>() where T : struct => new P<T>(() => new T());
 P<T> B6<T>() where T : notnull, new() => new P<T>(() => new T());
 N<T> B7<T>() where T : new() => new N<T>(() => new T());
 static T Mk<T>() where T : new() => new T(); static List<T> Ml<T>(string s) => new(); static T Mn<T>() where T : class, new() => new T();
 P<T> C<T>() where T : new() => new P<T>(Mk<T>); P<T> C2<T>() where T : new() => new P<T>(Ml<T>, "");  P<T> C3<T>() where T : class, new() => new P<T>(Mn<T>);
 static void V<T>(Func<T> f) { } static void W<T>(Func<T, T> f) { } static void VV<T>(Func<string, List<T>> f) { }
 void D<T>() where T : new() { V<T>(() => new T()); V(() => new T()); W<T>(x => x); V<List<T>>(() => new List<T>()); V<T>(Mk<T>); V(Mk<T>); VV<T>(Ml<T>); Func<T> f = () => new T(); Func<T> g = Mk<T>; Func<T, T> h = static x => x; }
}
class GG<T> where T : new() { P<T> B() => new P<T>(() => new T()); P<T> C() => new P<T>(G2); static T G2() => new T(); void X() { W<T>(x => x); } static void W<U>(Func<U, U> f) { } }
