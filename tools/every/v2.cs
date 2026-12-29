using System;
struct S { S Next; public object F; }
struct T1 { T2 P { get; set; } }
struct T2 { T1? a; public T1 b; static T2 ok; }
struct G<T> { T t; }
struct H { G<H> g; }
class V { public void P { get; set; } public int Q { } int this[int i] { } void this[string s] { get { } } }
static class E1<T> { extension(T t) { } }
static class E2 { extension(int a, int b) { public void M() { } } }
class E3 { extension(int a) { public void M() { } } }
