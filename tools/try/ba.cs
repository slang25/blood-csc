struct TA<T> { T _a, _b; 
 public void Set(int index, T value) { _ = index switch { 0 => _a = value, 1 => _b = value, _ => _b = value }; } }
struct TI { int _a, _b; 
 public void Set(int index, int value) { _ = index switch { 0 => _a = value, 1 => _b = value, _ => _b = value }; }
 public void Set1(int index, int value) { int x = index switch { 0 => _a = value, 1 => _b = value, _ => _b = value }; }
 public void Set2(int index, int value) { _ = index > 0 ? _a = value : _b = value; }
}
class CI { string _a, _b; 
 public void Set(int index, string value) { _ = index switch { 0 => _a = value, 1 => _b = value, _ => _b = value }; }
 string F() => null;
 public void Set3(int index, string value) { _ = index switch { 0 => F(), 1 => _b, _ => value }; }
 }
