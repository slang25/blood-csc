using System.Collections.Concurrent;
using System.Reflection;
using System.Runtime.Loader;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.Diagnostics;

namespace Host;

/// <summary>
/// Loads the analyzers of one command line as Roslyn's `AnalyzerAssemblyLoader` does: a context for each folder,
/// where what the compiler itself has comes first, then what is in the folder, then the best there is elsewhere.
/// </summary>
sealed class Loader : IAnalyzerAssemblyLoader
{
    readonly AssemblyLoadContext compiler = AssemblyLoadContext.GetLoadContext(typeof(SyntaxTree).Assembly)!;
    readonly HashSet<string> known;
    readonly ConcurrentDictionary<string, Folder> folders = new();
    readonly bool serving;

    public AnalyzerFileReference[] References { get; }

    public Loader(string[] paths, bool serving)
    {
        this.serving = serving;
        known = new(paths);
        References = paths.Select(p => new AnalyzerFileReference(p, this)).ToArray();
    }

    public void AddDependencyLocation(string fullPath) { }

    public Assembly LoadFromPath(string fullPath) =>
        folders.GetOrAdd(Path.GetDirectoryName(fullPath)!, d => new(this, d)).LoadFromAssemblyName(AssemblyName.GetAssemblyName(fullPath));

    string? Best(AssemblyName name)
    {
        string? best = null;
        Version? of = null;
        foreach (var p in known.Order(StringComparer.Ordinal))
        {
            if (Path.GetFileNameWithoutExtension(p) != name.Name) continue;
            var n = AssemblyName.GetAssemblyName(p);
            if (n.Version == name.Version) return p;
            if (best == null || n.Version > of) (best, of) = (p, n.Version);
        }
        return best;
    }

    /// <summary>A file that someone may write over must not stay open for as long as a server lives.</summary>
    bool Stays(string path) => !serving || path.Contains("/.nuget/packages/") || path.Contains("/packs/") || path.Contains("/sdk/");

    sealed class Folder(Loader loader, string directory) : AssemblyLoadContext
    {
        protected override Assembly? Load(AssemblyName name)
        {
            try { return loader.compiler.LoadFromAssemblyName(name); }
            catch { }
            var path = $"{directory}/{name.Name}.dll";
            if (name.CultureInfo is { Name: not "" } c && name.Name!.EndsWith(".resources"))
            {
                path = $"{directory}/{c.Name}/{name.Name}.dll";
                if (!File.Exists(path)) return null;
            }
            else if (!loader.known.Contains(path))
            {
                if (loader.Best(name) is not { } best) return null;
                path = best;
            }
            if (loader.Stays(path)) return LoadFromAssemblyPath(path);
            using var s = File.OpenRead(path);
            // for the lines in what is said if it throws
            var symbols = Path.ChangeExtension(path, ".pdb");
            using var t = File.Exists(symbols) ? File.OpenRead(symbols) : null;
            return LoadFromStream(s, t);
        }

        protected override nint LoadUnmanagedDll(string name)
        {
            var path = $"{directory}/{name}.dll";
            return loader.known.Contains(path) ? LoadUnmanagedDllFromPath(path) : 0;
        }
    }
}
