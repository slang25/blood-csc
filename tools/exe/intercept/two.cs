namespace System.Runtime.CompilerServices { [AttributeUsage(AttributeTargets.Method, AllowMultiple = true)] file sealed class InterceptsLocationAttribute(int version, string data) : Attribute; }
namespace Gen { using System; using System.Runtime.CompilerServices;
static partial class I {
[InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRMQAAABvbmUuY3M=")][InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADROUAAABvbmUuY3M=")] public static string Name2(this C c, string x) => "I" + x;
[InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRAcBAABvbmUuY3M=")][InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRCYBAABvbmUuY3M=")] public static string T(this string s) => "I" + s;
[InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADREcBAABvbmUuY3M=")] public static string Of2<T, U>(this C c, T t, U u) => typeof(T).Name + typeof(U).Name;
[InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRG8BAABvbmUuY3M=")] public static string Get2<T>(this G<T> g, T t) => typeof(T).Name + t;
[InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRJEBAABvbmUuY3M=")][InterceptsLocation(1, "op/gQJgcNSWJaoTUBaADRLkCAABvbmUuY3M=")] public static partial string S<T>(T t);
public static partial string S<T>(T t) => "I" + t;
}}
