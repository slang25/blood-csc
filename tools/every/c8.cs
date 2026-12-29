using System.Collections; using System.Collections.Generic;
class MyCollection : IEnumerable
{
    public List<object> Array;
    public MyCollection(params MyCollection p) { Array = new List<object>(); }
    IEnumerator IEnumerable.GetEnumerator() => throw null;
    public void Add(object l, params MyCollection p) => Array.Add(l);
}
class Program { static void Main() { Test(); Test(1); } static void Test(params MyCollection a) { } }
