class CI { string _a, _b; static int s; int[] arr; int i; int P {get;set;}
 static string F() => null;
 public void A(int index, int v) { _ = index switch { 0 => s = v, 1 => i = v, _ => 5 }; F(); }
 public void B(int index, bool c) { _ = index switch { 0 => 1, 1 => new CI().i, _ => index + 1 }; F(); }
 public void C(object o) { _ = o is string { Length: var x } ? s = x : i = 2; F(); }
 }
