using System;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;

public struct Empty { }
public struct OnlyStatic { public static int X; }
[StructLayout(LayoutKind.Sequential, Pack = 1)] public struct Packed { public byte A; public int B; }
[StructLayout(LayoutKind.Explicit, Size = 16)] public struct Union { [FieldOffset(0)] public int A; [FieldOffset(4)] public float B; public static int S; [FieldOffset(8)] public long C; }
[StructLayout(LayoutKind.Auto)] public struct Auto { public int A; public object? O; }
[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] public class Info
{
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string? Name;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 8, ArraySubType = UnmanagedType.U2)] public ushort[]? Items;
    [MarshalAs(UnmanagedType.ByValArray, SizeConst = 300)] public byte[]? Many;
    [MarshalAs(UnmanagedType.Bool)] public bool Flag;
    [NonSerialized] public int Skip;
}
[Serializable] public class Saved { [NonSerialized] public int A; [field: NonSerialized] public event Action? E; }
[SpecialName] public class Special { [SpecialName] public int F; [SpecialName] public void M() { } [SpecialName] public int P { get; set; } }
[ComImport, Guid("00000000-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IUnk
{
    [PreserveSig] int Query([In] ref Guid id, [MarshalAs(UnmanagedType.IUnknown)] out object? o);
    void Get([Out, MarshalAs(UnmanagedType.LPArray, SizeParamIndex = 1)] byte[] a, int n);
    [return: MarshalAs(UnmanagedType.LPWStr)] string Text();
    void Iid(in Guid id, [MarshalAs(UnmanagedType.Interface, IidParameterIndex = 0)] out object? o);
}
public static partial class Native
{
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode, ExactSpelling = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    public static extern bool CloseHandle(IntPtr h);
    [DllImport("libc", EntryPoint = "getpid", CallingConvention = CallingConvention.Cdecl)] public static extern int Pid();
    [DllImport("libc")] static extern unsafe int read(int fd, byte* p, nint n);
    [DllImport("kernel32.dll", PreserveSig = false, BestFitMapping = false, ThrowOnUnmappableChar = true)] internal static extern void Old([MarshalAs(UnmanagedType.LPStr)] string s, [In, Out] int[] a);
    [DllImport("user32.dll", CharSet = CharSet.Auto)] internal static extern int Box(IntPtr h, [MarshalAs(UnmanagedType.LPTStr)] string t, [MarshalAs(UnmanagedType.LPArray, SizeConst = 4)] int[] a, [MarshalAs(UnmanagedType.LPArray, ArraySubType = UnmanagedType.LPStr, SizeParamIndex = 2, SizeConst = 5)] string[] b);
    [DllImport("x")] internal static extern int Custom([MarshalAs(UnmanagedType.CustomMarshaler, MarshalTypeRef = typeof(Info), MarshalCookie = "c")] object o, [MarshalAs(UnmanagedType.SafeArray, SafeArraySubType = VarEnum.VT_BSTR)] string[] s);
    [MethodImpl(MethodImplOptions.InternalCall)] public static extern int Internal(int x);
    [MethodImpl(MethodImplOptions.AggressiveInlining | MethodImplOptions.NoInlining)] public static int Both(int x) => x;
    [MethodImpl(MethodImplOptions.Synchronized)] public static int Sync(int x) => x;
    public static int Use() { unsafe { byte b; return read(0, &b, 1) + Pid(); } }
    public static int Local() { return f(3); [DllImport("libm", EntryPoint = "abs")] static extern int f(int x); }
    public static int Default(int a, [Optional] int b, [Optional] object? c) => a + b;
    public static int CallDefault() => Default(1);
    public static int Value([Optional, DefaultParameterValue(5)] int a, [DefaultParameterValue("x")] string b, [Optional, DefaultParameterValue((byte)3)] byte? c) => a;
    public static int CallValue() => Value(b: "q");
    [SkipLocalsInit] public static unsafe int Dirty(int n) { int* p = stackalloc int[n]; Span<int> q = stackalloc int[4]; int k = p[0] + q[1]; Func<int, int> g = z => { var t = z + 1; if (t > n) t = n; int w = t * t; return w + t; }; return g(k); }
    public static int Clean(int n) { int k = n; for (int i = 0; i < n; i++) k += i; return k; }
}
[SkipLocalsInit] public class AllDirty
{
    public int A(int n) { int k = n; for (int i = 0; i < n; i++) k += i; return k; }
    public System.Collections.Generic.IEnumerable<int> It(int n) { for (int i = 0; i < n; i++) yield return i; }
    public class Inner { public int B(int n) { int k = n; for (int i = 0; i < n; i++) k += i; return k; } }
}
