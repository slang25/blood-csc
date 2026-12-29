#nullable enable
interface IA { object M(object o); object P { get; set; } }
interface IB { void M<T>(T t) where T : IA;  T N<T>(T t) where T: class; void Q<U>(U u) where U: notnull; }
class C : IB
{
    void IB.M<T>(T t) { t.P = t.M(t.P); }
    T IB.N<T>(T t) { T? x = null; t.ToString(); x.ToString(); return x; }
    void IB.Q<U>(U u) { u.ToString(); }
}
abstract class D { public abstract void M<T>(T t) where T : IA?; public abstract void N<T>(T t) where T : class?; }
class E : D { public override void M<S>(S t) { t.P = t.M(t.P); } public override void N<S>(S t) { t.ToString(); } }
class E2 : E { public override void M<S>(S t) { t.P = t.M(t.P); } public override void N<S>(S t) { t.ToString(); } }
