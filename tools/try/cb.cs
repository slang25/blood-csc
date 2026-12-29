using System;
class A<T> { public A(T[] f) {} public static T[] ToArray(ReadOnlySpan<T> s) => s.ToArray(); }
class B<T> : A<T> { public B(T x, T y, T z) : base(ToArray([x, y, z])) {} }
class C<T>(T x, T y, T z) : A<T>(ToArray([x, y, z])) { }
class D(int x, int y) : A<int>(ToArray([x, y])) { }
class E { public E(ReadOnlySpan<int> s) { } public E(int x) : this([x, 2, x]) { } }
