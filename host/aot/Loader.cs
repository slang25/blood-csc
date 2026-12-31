using System.Collections.Immutable;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Diagnostics;

namespace Host;

/// <summary>
/// Takes the place of `../Loader.cs` where the analyzers are compiled in: Roslyn still reads each file to see what is in
/// it, and then gets the types that were made from the same file. `csc` has compared the files (`library_for` in host.blood).
/// </summary>
sealed class Loader : IAnalyzerAssemblyLoader
{
    public AnalyzerFileReference[] References { get; }

    public Loader(string[] paths, bool serving) => References = paths.Select(p => new AnalyzerFileReference(p, this)).ToArray();

    public void AddDependencyLocation(string fullPath) { }

    public Assembly LoadFromPath(string fullPath) => new BuiltIn(fullPath);

    /// <summary>
    /// An assembly that is compiled in, for what `AnalyzerFileReference` asks of one. Machine code does not know what it
    /// referred to, which Roslyn wants to know in order to refuse analyzers for a newer compiler, so the file tells that.
    /// </summary>
    sealed class BuiltIn : Assembly
    {
        readonly Assembly native;
        readonly AssemblyName[] references;

        public BuiltIn(string path)
        {
            using var pe = new PEReader(ImmutableArray.Create(File.ReadAllBytes(path)));
            var r = pe.GetMetadataReader();
            references = r.AssemblyReferences.Select(h => r.GetAssemblyReference(h).GetAssemblyName()).ToArray();
            native = Load(new AssemblyName(r.GetString(r.GetAssemblyDefinition().Name)));
        }

        public override AssemblyName[] GetReferencedAssemblies() => references;
        public override Type? GetType(string name, bool throwOnError, bool ignoreCase) => native.GetType(name, throwOnError, ignoreCase);
        public override object[] GetCustomAttributes(Type type, bool inherit) => native.GetCustomAttributes(type, inherit);
        public override IList<CustomAttributeData> GetCustomAttributesData() => native.GetCustomAttributesData();
        public override IEnumerable<CustomAttributeData> CustomAttributes => native.CustomAttributes;
        public override bool IsDefined(Type type, bool inherit) => native.IsDefined(type, inherit);
        public override AssemblyName GetName(bool copiedName) => native.GetName(copiedName);
        public override string? FullName => native.FullName;
    }
}
