using System; using System.Collections.Generic;
class E { public int Cur => 1; public bool MoveNext() => true; } class NoE { public E GetEnumerator() => null; } class E3 { public int Current => 1; public int MoveNext() => 1; } class NoE3 { public E3 GetEnumerator() => null; }
class P
{
    void A() { foreach (string s in new int[1]) { } foreach (byte s in new int[1]) { } foreach (P s in "abc") { } foreach (int i in new List<string>()) { } foreach (var a in new P[2]) { a.X(); a = null; } }
    void B() { foreach (var x in new NoE()) { } foreach (var x in new NoE3()) { } foreach (var (a, b) in undefined) { a.F(); } foreach (var (a, (_, b)) in 1) { a.F(); b.F(); } foreach (var (a, b) in new int[1]) { } }
}
