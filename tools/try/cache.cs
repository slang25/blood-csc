using System;
class A { int M() { ReadOnlySpan<string> a = ["x", "yy"]; return a.Length; } int N() { ReadOnlySpan<string> a = ["x", "yy"]; ReadOnlySpan<int> b = [1, 2, 3, 4]; return a.Length + b[0]; } }
class B { int M() { ReadOnlySpan<string> a = ["x", "yy"]; ReadOnlySpan<int> b = [1, 2, 3, 4]; return a.Length + b[1]; } }
