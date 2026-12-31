// roots.cs FOLDER FILE...: which types of some analyzers to keep, as a descriptor for the native compiler. All of them, as
// analyzers look for their own types by name, but not those that cannot be loaded beside the Roslyn in FOLDER: code fixes
// are often in the same file, and need `Microsoft.CodeAnalysis.Workspaces`, which only editors have.
using System.Collections.Immutable;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;
using System.Runtime.InteropServices;
using System.Security;

var there = new[] { RuntimeEnvironment.GetRuntimeDirectory(), args[0] }.SelectMany(d => Directory.GetFiles(d, "*.dll")).Concat(args.Skip(1)).Select(p => Path.GetFileNameWithoutExtension(p)).ToHashSet(StringComparer.OrdinalIgnoreCase);
var files = args.Skip(1).Select(p => new Assembly(new PEReader(File.OpenRead(p)), new(there))).ToArray();
// a type also goes if it is in, or made from, one that goes, in whatever file
while (files.Count(f => f.Sift()) > 0) { }
Console.WriteLine("<linker>");
foreach (var f in files)
{
    Console.WriteLine($"  <assembly fullname=\"{SecurityElement.Escape(f.Name)}\">");
    foreach (var n in f.Types) if (!f.Goes(n) && n != "<Module>") Console.WriteLine($"    <type fullname=\"{SecurityElement.Escape(n)}\" preserve=\"all\" />");
    Console.WriteLine("  </assembly>");
    if (f.Types.Count(f.Goes) is > 0 and var gone) Console.Error.WriteLine($"{f.Name}: {gone} of {f.Types.Count()} types left out");
}
Console.WriteLine("</linker>");

sealed class Assembly(PEReader pe, Needs needs)
{
    readonly MetadataReader r = pe.GetMetadataReader();
    public string Name => r.GetString(r.GetAssemblyDefinition().Name);
    public IEnumerable<string> Types => r.TypeDefinitions.Select(h => Needs.Full(r, h));
    public bool Goes(string type) => Needs.Left.Contains((Name, type));

    /// <summary>Finds more types that have to go.</summary>
    public bool Sift()
    {
        var more = false;
        foreach (var h in r.TypeDefinitions) if (Needs.Full(r, h) is var n && !Goes(n) && Misses(r.GetTypeDefinition(h))) more |= Needs.Left.Add((Name, n));
        return more;
    }

    bool Misses(TypeDefinition t) =>
        Of(t.GetDeclaringType()) || Of(t.BaseType) || t.GetInterfaceImplementations().Any(i => Of(r.GetInterfaceImplementation(i).Interface))
        || t.GetFields().Any(f => r.GetFieldDefinition(f).DecodeSignature(needs, null))
        || t.GetMethods().Any(m => r.GetMethodDefinition(m).DecodeSignature(needs, null) is var s && (s.ReturnType || s.ParameterTypes.Any(p => p)));

    bool Of(EntityHandle h) => !h.IsNil && h.Kind switch
    {
        HandleKind.TypeDefinition => needs.GetTypeFromDefinition(r, (TypeDefinitionHandle)h, 0),
        HandleKind.TypeReference => needs.GetTypeFromReference(r, (TypeReferenceHandle)h, 0),
        _ => needs.GetTypeFromSpecification(r, null, (TypeSpecificationHandle)h, 0),
    };
}

/// <summary>Does a type need an assembly that is not there, or a type that goes?</summary>
sealed class Needs(HashSet<string> there) : ISignatureTypeProvider<bool, object?>
{
    /// <summary>What goes, by assembly and name.</summary>
    public static readonly HashSet<(string, string)> Left = [];

    public static string Full(MetadataReader r, TypeDefinitionHandle h)
    {
        var t = r.GetTypeDefinition(h);
        return t.GetDeclaringType() is { IsNil: false } o ? $"{Full(r, o)}/{r.GetString(t.Name)}" : Full(r, t.Namespace, t.Name);
    }
    static string Full(MetadataReader r, StringHandle space, StringHandle name) => space.IsNil ? r.GetString(name) : $"{r.GetString(space)}.{r.GetString(name)}";

    public bool GetTypeFromDefinition(MetadataReader r, TypeDefinitionHandle h, byte kind) => Left.Contains((r.GetString(r.GetAssemblyDefinition().Name), Full(r, h)));
    public bool GetTypeFromReference(MetadataReader r, TypeReferenceHandle h, byte kind)
    {
        var inside = "";
        while (true)
        {
            var t = r.GetTypeReference(h);
            if (t.ResolutionScope.Kind == HandleKind.TypeReference) { inside = $"/{r.GetString(t.Name)}{inside}"; h = (TypeReferenceHandle)t.ResolutionScope; continue; }
            if (t.ResolutionScope.Kind != HandleKind.AssemblyReference) return false;
            var from = r.GetString(r.GetAssemblyReference((AssemblyReferenceHandle)t.ResolutionScope).Name);
            return !there.Contains(from) || Left.Contains((from, Full(r, t.Namespace, t.Name) + inside));
        }
    }
    public bool GetTypeFromSpecification(MetadataReader r, object? c, TypeSpecificationHandle h, byte kind) => r.GetTypeSpecification(h).DecodeSignature(this, c);
    public bool GetGenericInstantiation(bool of, ImmutableArray<bool> with) => of || with.Any(x => x);
    public bool GetFunctionPointerType(MethodSignature<bool> s) => s.ReturnType || s.ParameterTypes.Any(x => x);
    public bool GetModifiedType(bool modifier, bool of, bool required) => modifier || of;
    public bool GetArrayType(bool of, ArrayShape shape) => of;
    public bool GetByReferenceType(bool of) => of;
    public bool GetPinnedType(bool of) => of;
    public bool GetPointerType(bool of) => of;
    public bool GetSZArrayType(bool of) => of;
    public bool GetPrimitiveType(PrimitiveTypeCode code) => false;
    public bool GetGenericMethodParameter(object? c, int i) => false;
    public bool GetGenericTypeParameter(object? c, int i) => false;
}
