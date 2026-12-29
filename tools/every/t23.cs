#nullable enable
class Nd { public Nd? Up; public Nd Down = null!; }
class B {
 static string F2(Nd node, int k) {
 again:
  node.ToString();
  if (k > 0) { node = node.Up; goto again; }
  return ""; }
 static string F4(Nd node, int k) {
  node.ToString();
 again:
  node.ToString();
  if (k > 0) { node = node.Up; goto again; }
  return ""; }
 static string F5(Nd node, int k) { { again: node.ToString(); if (k > 0) { node = node.Up; goto again; } } return ""; }
 static string F6(Nd? node, int k) { var x = node!; again: x.ToString(); if (k > 0) { x = x.Up; goto again; } return ""; }
 static string F7(int k) { Nd x = new(); again: x.ToString(); if (k > 0) { x = x.Up; goto again; } return ""; }
 static string F8(int k) { var x = new Nd(); again: x.ToString(); if (k > 0) { x = x.Up; goto again; } return ""; }
}
