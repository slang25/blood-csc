#nullable enable
class Sect { }
class AB<T> { public static AB<T> Get() => new AB<T>(); public static AB<T> Get2() => null!; public static T V = default!; public void Add(T item) { } public AB<T> Me() => this; public static AB<U> Of<U>() => new AB<U>(); }
class A {
 void M2(Sect o) { var p = AB<Sect>.Get(); p.Add(null); }
 void M3(Sect o) { AB<Sect>.Get2().Add(null); }
 void M4(Sect o) { AB<Sect>.Of<Sect>().Add(null); }
 void M5(Sect o) { new AB<Sect>().Add(null); new AB<Sect>().Me().Add(null); AB<Sect>.V = null; }
}
