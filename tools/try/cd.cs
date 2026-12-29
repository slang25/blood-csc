using System; using System.Collections.Generic; using System.Threading.Tasks;
class U {
  int A(decimal s) => s switch { < 0 => 0, >= 0 and < 1.0m => 1, 1.00m => 2, > 1 and <= 100.5m => 3, 200 => 4, 300 => 5, 400m => 6, 500 => 7, _ => 8 };
  bool B(decimal s) => s is >= 3 and <= 10; bool C(decimal s) => s is 3 or 4.0m or 5 or 7; bool C2(decimal s) => s is not (1 or 2 or 3.5m); bool D(decimal? s) => s is > 3; bool D2(object s) => s is decimal and > 3 or 4m;
  int E(double s) => s switch { < 0 => 0, >= 0 and < 1.0 => 1, 1 => 2, > 1 and <= 100.5 => 3, 200 => 4, 300 => 5, 400 => 6, 500 => 7, double.NaN => 9, _ => 8 };
  bool F(double s) => s is >= 3 and <= 10; bool G(float s) => s is 3 or 4 or > 7;
  int H(decimal s) { switch (s) { case 5: return 1; case 4: return 2; case 3: return 3; case 2: return 7; case -1: return 8; case 1.0m: return 9; } return 0; }
  int I(ReadOnlySpan<char> s) => s switch { "a" => 1, "b" => 2, "" => 3, _ => 4 };
  int J(Span<char> s) => s switch { "a" => 1, "b" => 2, "" => 3, _ => 4 };
  int K(ReadOnlySpan<char> s) { switch (s) { case "alpha": return 1; case "beta": return 2; case "gamma": return 3; case "delta": return 4; case "omega": return 5; case "": return 6; case "x": return 7; case "y": return 8; } return 9; }
  int L(Span<char> s) { switch (s.Slice(1)) { case "alpha": return 1; case "beta": return 2; case "gamma": return 3; case "delta": return 4; case "omega": return 5; case "": return 6; case "x": return 7; case "y": return 8; } return 9; }
  int M(ReadOnlySpan<char> s) { switch (s) { case "aaaaaa": return 1; case "aaaaab": return 2; case "aaaaba": return 3; case "aaaabb": return 4; case "aaabaa": return 5; case "aaabab": return 6; case "aabaaa": return 7; case "aabbab": return 8; case "abbbbb": return 10; case "abbbba": return 11; case "abbabb": return 12; case "abaabb": return 13; } return 9; }
  bool N(ReadOnlySpan<char> s) => s is "abc"; bool O(Span<char> s) => s is "abc" or "d"; bool P(string s) => s.AsSpan(1) is "abc"; bool P2(string s) => s.AsSpan(1) is not "";
  void Q(string s) { if (s == null) throw new("x"); var y = s ?? throw new(); throw new("y") { Source = s }; }
  List<int> R(object o) => o switch { ICollection<int> items => new(items.Count), int n when n > 2 => new() { n }, string { Length: var k } => new(k) { k }, _ => new() };
  List<int> S(object o) { List<int> r = o switch { ICollection<int> items => new(items.Count), int n when int.TryParse("2", out var q) => new() { n, q }, _ => null }; return r; }
  List<Func<int>> T(object o) => o switch { int n => new() { () => n }, _ => new() };
  int V(nint s) => s switch { < 0 => 0, 1 => 2, 2 => 3, 5 => 4, 6 => 7, >= 100 => 9, _ => 8 };
  async Task<int> X(string s) { await Task.Yield(); switch (s.AsSpan()) { case "alpha": return 1; case "beta": return 2; } return 3; }
}
