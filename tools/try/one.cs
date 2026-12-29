using System;
public class B0<T> { public virtual U G<U>(U u, T t) => u; public virtual U H<U>(U u) => u; }
public class B1 { public virtual U G<U>(U u) => u; public virtual U H<U>(U u) => u; }
public class D0 : B0<string> {
    public U A<U>(U u, string t) { Func<U> f = () => base.G(u, t) ; Func<int> g = () => base.G(1, t); return g() > 0 ? f() : u; }
}
public class D1 : B0<string> {
    public int A(int u, string t) { Func<int> f = () => base.G(u, t) ; Func<int> g = () => base.G(1, t); return g() > 0 ? f() : u; }
}
public class D2 : B1 {
    public int A(int u, string t) { Func<int> f = () => base.G(u) ; Func<int> g = () => base.G(u); return g() > 0 ? f() : u; }
}
public class D3<T> : B0<T> {
    public int A(int u, T t) { Func<int> f = () => base.G(u, t) ; Func<int> g = () => base.G(1, t); Func<int> h = () => base.H<int>(u); Func<int> i = () => base.H<int>(u);return g() > 0 ? f() : u; }
}
