using System;
using System.Diagnostics.CodeAnalysis;
interface IMapper { IMapper MapEnum<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.PublicFields)] TEnum>(string pgName = null) where TEnum : struct, Enum; }
class M : IMapper { IMapper IMapper.MapEnum<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.PublicFields)] TEnum>(string pgName) => this; 
 public M MapEnum<[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.PublicFields)] TEnum>(string pgName) where TEnum : struct, Enum => this; }
delegate int DD(int result, ref int __result, object @object, int callback);
delegate string DN(string result, ref int x);
delegate void DV(int x);
class H { delegate int I1(object o); delegate int I2(int o); delegate string I3(); string? f; }
#nullable disable
delegate int DX(object result);
