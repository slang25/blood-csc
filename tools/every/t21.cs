class C { public string S = ""; public C N; public int Item9, CompareTo, Rest2; public System.Func<int> F;
 static int M(C q) { var t = (q?.S, 1, q?.N.N, q?.N?.S.Length); var u = new { q?.S, q?.N.N, L = 1 }; return t.S.Length + t.Item2 + (t.N == null ? 1 : 0) + t.Length.Value + u.S.Length; }
 static (string S, int) X(C q) => (q?.S, 1);
 static object Y(C q) => new { q?.F, q?.S!.Length, (q.N).S };
 static int Z(C q) { var t = (q.Item9, q.CompareTo, q.Rest2, q!.S); return t.Item1 + t.Item2 + t.Rest2 + t.S.Length; }
}
