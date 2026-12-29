struct P { public int X; public void Up() { X++; } public readonly int Get() => X; public override string ToString() => ""; }
ref struct S {
    public ref readonly P A; public ref P B; public readonly ref P C; public readonly ref readonly P D;
    public S(ref P p) { A = ref p; B = ref p; C = ref p; D = ref p; }
    static void In(in P p) { } static void Ref(ref P p) { }
    public void M() { A.Up(); B.Up(); C.Up(); D.Up(); A.Get(); D.Get(); In(A); In(in A); In(B); In(D); Ref(ref B); Ref(ref C); A.ToString(); B.ToString(); D.GetHashCode(); P q = A; q = D; B = A; C = D; var n = A.X + B.X; B.X = 3; C.X++; ref readonly P r = ref A; r.Up(); ref readonly int x = ref A.X; }
    public readonly void N() { A.Up(); B.Up(); C.Up(); B.X = 1; B = default; ref P z = ref B; z.Up(); }
    public ref readonly P R() => ref A; public ref P T() => ref B;
}
ref struct G<T> { public ref T V; public ref readonly T W; public string M() => V.ToString() + W.ToString(); public bool E(T o) => V.Equals(o) && W.Equals(o); }
class U { static int M(System.Collections.Generic.IEnumerable<int> a, ref (int a, string b) t) { var z = new Z { T = ref t, O = ref t }; z.T.b = "x"; return z.O.c; } }
ref struct Z { public ref (int a, string b) T; public ref readonly (int c, string d) O; public ref string? N; public ref readonly System.Collections.Generic.List<string?> L; public ref dynamic Y; public ref readonly nint I; }
