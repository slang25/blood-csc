using System; using System.Collections.Generic;
class C<T> { public int F; [Obsolete] public int O; 
 void A(string s) { Action a = null; string t = nameof(1); t = nameof((s)); t = nameof(s.Length.ToString()); t = nameof(this); t = nameof(this.F); t = nameof(base.ToString); t = nameof(global::System); t = nameof(A<int>); t = nameof(List<>); t = nameof(C<int>.O); t = nameof(s[0]); t = nameof(s?.Length); t = nameof(a.Invoke().X); t = nameof(A.B); t = nameof(X.Y.Z); t = nameof(M<int>); t = nameof(this.M<string>); t = nameof(String.Empty); }
 void M<U>() { }
 void B(int q) { new Action(a: null); new Action(null); new Action(ref q); new Action(new Func<int>(null)); new Action(() => 1); new Action(q) { X = 1 }; new Action { }; new Func<int>(() => { }) ; new Action(foo); new Action(Action); new Action(new object()); Action z = new(); z = new(1, 2); z = new(z); new Action(z, foo); }
}
