using System.Collections; using System.Collections.Generic;
public class C1<T> { T[] a = null!; public IEnumerator<T> G() { foreach (var x in a) yield return x; } 
 public IEnumerator<T> G2(T[] b) { foreach (var x in b) yield return x; } }
public class C2 { string[] a = null!; List<string> l = new(); public IEnumerator<string> G() { foreach (var x in a) yield return x; } public IEnumerator<string> G2() { foreach (var x in l) yield return x; } }
public class C3<T> where T : class { T[] a = null!; public IEnumerator<T> G() { foreach (var x in a) yield return x; } }
