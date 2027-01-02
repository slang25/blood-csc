using System.Collections.Immutable;
using System.Globalization;
using System.Reflection;
using System.Text;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.Diagnostics;
using Microsoft.CodeAnalysis.Text;

namespace Host;

/// <summary>
/// One compilation: its generators, then its analyzers if they are wanted. All of it runs in the background from the
/// start, as the compiler has its own work to do. The steps are those of Roslyn's `CommonCompiler.CompileAndEmit`.
///
/// The request is the folder, the arguments as `csc` got them, whether analyzers run, and whether there will be a PDB.
/// The first reply has the generated files (path, bytes, bytes as a PDB embeds them, checksum), whether there was an error, what
/// is to be printed, and the ids of the compiler's own warnings that a suppressor may take away.
/// The second request has those ids that the compiler does warn of; its reply says what is to be printed instead, and
/// what the analyzers said.
/// </summary>
sealed class Session
{
    readonly CancellationTokenSource stop = new();
    readonly Task<Made> made;
    readonly Task<ImmutableArray<Diagnostic>>? analyzed;

    sealed record Made(Compilation Compilation, ImmutableArray<DiagnosticAnalyzer> Analyzers, AnalyzerOptions Options, ImmutableArray<Diagnostic> Said, string? From, byte[] Reply);

    public Session(byte[] request, bool serving)
    {
        var r = new BinaryReader(new MemoryStream(request));
        var folder = r.Text();
        var args = r.Texts();
        var analyze = r.ReadBoolean();
        var embed = r.ReadBoolean();
        made = Task.Run(() => Make(folder, args, analyze, embed, serving));
        if (analyze) analyzed = Task.Run(async () => await Analyze(await made));
    }

    public byte[] Generated() => made.Result.Reply;

    public byte[] Finish(byte[] request)
    {
        var ids = new BinaryReader(new MemoryStream(request)).Texts().ToHashSet();
        var m = made.Result;
        var all = new List<Diagnostic>();
        if (ids.Count > 0) all.AddRange(Unsuppressed(m, ids).Result);
        if (analyzed != null) all.AddRange(analyzed.Result);
        return Wire.Reply(w => Print(w, all, m.Compilation, m.From));
    }

    public void Cancel() => stop.Cancel();

    // ---- Generators ----

    Made Make(string folder, string[] args, bool analyze, bool embed, bool serving)
    {
        var a = CSharpCommandLineParser.Default.Parse(args, folder, null);
        var said = new List<Diagnostic>();
        var set = AnalyzerConfigSet.Create(a.AnalyzerConfigPaths.Select(p => AnalyzerConfig.Parse(Read(p, a), p)).ToList(), out var wrong);
        said.AddRange(wrong);
        var trees = new SyntaxTree[a.SourceFiles.Length];
        var results = new AnalyzerConfigOptionsResult[trees.Length];
        Parallel.For(0, trees.Length, i =>
        {
            var path = a.SourceFiles[i].Path;
            trees[i] = CSharpSyntaxTree.ParseText(Read(path, a), a.ParseOptions, path, stop.Token);
            results[i] = set.GetOptionsForSourcePath(path);
        });
        var severities = new Severities(set.GlobalConfigOptions, trees, results);
        var options = a.CompilationOptions
            .WithStrongNameProvider(new DesktopStrongNameProvider(a.KeyFileSearchPaths))
            .WithSourceReferenceResolver(new SourceFileResolver([], a.BaseDirectory, a.PathMap))
            .WithXmlReferenceResolver(new XmlFileResolver(a.BaseDirectory))
            .WithAssemblyIdentityComparer(DesktopAssemblyIdentityComparer.Default)
            .WithSyntaxTreeOptionsProvider(severities);
        Compilation c = CSharpCompilation.Create(a.CompilationName, trees, a.MetadataReferences.Select(r => Shared.Reference(Find(r.Reference, a), r.Properties)), options);

        var loader = Shared.Loader(a.AnalyzerReferences.Select(r => Find(r.FilePath, a)).Distinct().ToArray(), serving);
        var analyzers = ImmutableArray.CreateBuilder<DiagnosticAnalyzer>();
        var generators = ImmutableArray.CreateBuilder<ISourceGenerator>();
        foreach (var r in loader.References)
        {
            void Failed(object? sender, AnalyzerLoadFailureEventArgs e) { if (Unloadable(r, e) is { } d) said.Add(d); }
            r.AnalyzerLoadFailed += Failed;
            // without the others, suppressors still have their say
            analyzers.AddRange(r.GetAnalyzers(LanguageNames.CSharp).Where(x => analyze || x is DiagnosticSuppressor));
            generators.AddRange(r.GetGenerators(LanguageNames.CSharp));
            r.AnalyzerLoadFailed -= Failed;
        }

        var texts = a.AdditionalFiles.Select(f => (AdditionalText)new Extra(f.Path, a)).ToImmutableArray();
        var provider = new Provider(set);
        var files = new List<SyntaxTree>();
        if (generators.Count > 0)
        {
            var to = string.IsNullOrWhiteSpace(a.GeneratedFilesOutputDirectory) ? a.OutputDirectory : a.GeneratedFilesOutputDirectory;
            GeneratorDriver driver = CSharpGeneratorDriver.Create(generators, texts, a.ParseOptions, provider, OptionsOf(to, a));
            driver.RunGeneratorsAndUpdateCompilation(c, out c, out var errors, stop.Token);
            said.AddRange(errors);
            files.AddRange(c.SyntaxTrees.Skip(trees.Length));
            if (to == a.GeneratedFilesOutputDirectory) foreach (var t in files) Write(t);
        }
        var shown = CompilationWithAnalyzers.GetEffectiveDiagnostics(said.Where(d => d.Location == Location.None), c).Concat(said.Where(d => d.Location != Location.None)).ToImmutableArray();
        var from = a.PrintFullPaths ? null : a.BaseDirectory!.TrimEnd('/') + "/";
        var reply = Wire.Reply(w =>
        {
            w.Write(files.Count);
            foreach (var t in files)
            {
                w.Put(t.FilePath);
                w.Put(Bytes(t));
                w.Put(embed ? Embedded(t) : []);
                // SHA-1 if the generator did not say otherwise in time, and that shows in the PDB
                w.Put(t.GetText().GetChecksum().ToArray());
            }
            Print(w, shown, c, from);
            var ids = analyzers.OfType<DiagnosticSuppressor>().SelectMany(s => s.SupportedSuppressions).Select(s => s.SuppressedDiagnosticId).Where(i => i.StartsWith("CS")).Distinct().ToArray();
            w.Write(ids.Length);
            foreach (var i in ids) w.Put(i);
        });
        return new(c, analyzers.ToImmutable(), new(texts, provider), shown, from, reply);
    }

    static GeneratorDriverOptions OptionsOf(string to, CommandLineArguments a)
    {
        object o = new GeneratorDriverOptions(IncrementalGeneratorOutputKind.Host, false, to);
        // newer ones have this, but only for `csc` itself
        typeof(GeneratorDriverOptions).GetProperty("ChecksumAlgorithm", BindingFlags.Instance | BindingFlags.NonPublic)?.SetValue(o, a.ChecksumAlgorithm);
        return (GeneratorDriverOptions)o;
    }

    static string Find(string path, CommandLineArguments a)
    {
        var first = Path.GetFullPath(path, a.BaseDirectory!);
        return File.Exists(first) ? first : a.ReferencePaths.Select(p => Path.GetFullPath(path, Path.GetFullPath(p, a.BaseDirectory!))).FirstOrDefault(File.Exists) ?? first;
    }

    static SourceText Read(string path, CommandLineArguments a)
    {
        using var f = File.OpenRead(path);
        return SourceText.From(f, a.Encoding, a.ChecksumAlgorithm, canBeEmbedded: true);
    }

    static byte[] Bytes(SyntaxTree t)
    {
        var text = t.GetText();
        if (text.Encoding is { } e && e.CodePage != Encoding.UTF8.CodePage) throw new NotSupportedException($"{t.FilePath}: generated in {e.WebName}, not UTF-8");
        var m = new MemoryStream();
        using (var w = new StreamWriter(m, text.Encoding ?? new UTF8Encoding(false), leaveOpen: true)) text.Write(w);
        return m.ToArray();
    }

    static void Write(SyntaxTree t)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(t.FilePath)!);
        File.WriteAllBytes(t.FilePath, Bytes(t));
    }

    /// <summary>Roslyn's own bytes, since how they are packed shows in the PDB.</summary>
    static byte[] Embedded(SyntaxTree t)
    {
        var blob = typeof(EmbeddedText).GetProperty("Blob", BindingFlags.Instance | BindingFlags.NonPublic) ?? throw new MissingMemberException("this Roslyn embeds sources in another way");
        return ((ImmutableArray<byte>)blob.GetValue(EmbeddedText.FromSource(t.FilePath, t.GetText()))!).ToArray();
    }

    static Diagnostic? Unloadable(AnalyzerFileReference r, AnalyzerLoadFailureEventArgs e)
    {
        var why = e.Exception?.ToString() ?? e.Message;
        var (id, text) = e.ErrorCode switch
        {
            AnalyzerLoadFailureEventArgs.FailureErrorCode.UnableToLoadAnalyzer => ("CS8034", $"Unable to load Analyzer assembly {r.FullPath} : {why}"),
            AnalyzerLoadFailureEventArgs.FailureErrorCode.UnableToCreateAnalyzer => ("CS8032", $"An instance of analyzer {e.TypeName} cannot be created from {r.FullPath} : {why}."),
            AnalyzerLoadFailureEventArgs.FailureErrorCode.NoAnalyzers => ("CS8033", $"The assembly {r.FullPath} does not contain any analyzers."),
            AnalyzerLoadFailureEventArgs.FailureErrorCode.ReferencesFramework => ("CS8850", $"The assembly '{r.FullPath}' containing type '{e.TypeName}' references .NET Framework, which is not supported."),
            AnalyzerLoadFailureEventArgs.FailureErrorCode.ReferencesNewerCompiler => ("CS9057", $"Analyzer assembly '{r.FullPath}' cannot be used because it references version '{e.ReferencedCompilerVersion}' of the compiler, which is newer than the currently running version '{typeof(SyntaxTree).Assembly.GetName().Version}'."),
            _ => ("", ""),
        };
        return id == "" ? null : Diagnostic.Create(id, "Compiler", text, DiagnosticSeverity.Warning, DiagnosticSeverity.Warning, true, 1);
    }

    // ---- Analyzers ----

    async Task<ImmutableArray<Diagnostic>> Analyze(Made m)
    {
        // Roslyn says nothing more either after an error of a generator
        if (m.Said.Any(d => d.Severity == DiagnosticSeverity.Error)) return [];
        var some = m.Analyzers.Where(a => a is DiagnosticSuppressor || Matters(a, m)).ToImmutableArray();
        if (!some.Any(a => a is not DiagnosticSuppressor)) return [];
        var all = await m.Compilation.WithAnalyzers(some, new CompilationWithAnalyzersOptions(m.Options, null, true, false, true)).GetAnalyzerDiagnosticsAsync(stop.Token);
        return all.Where(d => d.Severity >= DiagnosticSeverity.Warning).ToImmutableArray();
    }

    /// <summary>
    /// Could an analyzer say anything that a build shows? As in `AnalyzerManager.IsDiagnosticAnalyzerSuppressed`,
    /// with what is hidden or only information left out.
    /// </summary>
    static bool Matters(DiagnosticAnalyzer analyzer, Made m)
    {
        ImmutableArray<DiagnosticDescriptor> all;
        try { all = analyzer.SupportedDiagnostics; }
        catch { return true; }
        var severities = (Severities)m.Compilation.Options.SyntaxTreeOptionsProvider!;
        foreach (var d in all)
        {
            if (d.CustomTags.Contains(WellKnownDiagnosticTags.NotConfigurable)) { if (d.IsEnabledByDefault) return true; continue; }
            if (d.CustomTags.Contains("CustomSeverityConfigurable") || severities.Bulk) return true;
            if (!(m.Compilation.Options.SpecificDiagnosticOptions.TryGetValue(d.Id, out var how) && how != ReportDiagnostic.Default) && !severities.TryGetGlobalDiagnosticValue(d.Id, default, out how))
                how = !d.IsEnabledByDefault ? ReportDiagnostic.Suppress : d.DefaultSeverity switch { DiagnosticSeverity.Error => ReportDiagnostic.Error, DiagnosticSeverity.Warning => ReportDiagnostic.Warn, _ => ReportDiagnostic.Info };
            if (IsShown(how) || severities.ShownSomewhere(d.Id)) return true;
        }
        return false;
    }

    static bool IsShown(ReportDiagnostic r) => r is ReportDiagnostic.Error or ReportDiagnostic.Warn or ReportDiagnostic.Default;

    /// <summary>
    /// The compiler's own warnings of some ids, without those that a suppressor takes away. Only Roslyn can say, as a
    /// suppressor asks it about the code, so it looks for these warnings itself.
    /// </summary>
    async Task<IEnumerable<Diagnostic>> Unsuppressed(Made m, HashSet<string> ids)
    {
        var suppressors = m.Analyzers.Where(a => a is DiagnosticSuppressor s && s.SupportedSuppressions.Any(x => ids.Contains(x.SuppressedDiagnosticId))).ToImmutableArray();
        var all = await m.Compilation.WithAnalyzers(suppressors, new CompilationWithAnalyzersOptions(m.Options, null, true, false, true)).GetAllDiagnosticsAsync(stop.Token);
        return all.Where(d => ids.Contains(d.Id));
    }

    /// <summary>What Roslyn says of a diagnostic: itself, or who suppressed it if that was not the source.</summary>
    static IEnumerable<Diagnostic> Told(Diagnostic d, Compilation c)
    {
        if (!d.IsSuppressed) return d.Severity == DiagnosticSeverity.Hidden ? [] : [d];
        var by = d.GetSuppressionInfo(c)?.ProgrammaticSuppressions ?? [];
        return by.Select(s => Diagnostic.Create("SP0001", "Compiler", $"Diagnostic '{d.Id}: {d.GetMessage(CultureInfo.InvariantCulture)}' was programmatically suppressed by a DiagnosticSuppressor with suppression ID '{s.Descriptor.Id}' and justification '{s.Descriptor.Justification}'", DiagnosticSeverity.Info, DiagnosticSeverity.Info, true, 1, location: d.Location));
    }

    /// <summary>`from`: what is left out of paths.</summary>
    static void Print(BinaryWriter w, IEnumerable<Diagnostic> all, Compilation c, string? from)
    {
        var text = new StringBuilder();
        var bad = false;
        foreach (var d in all.SelectMany(d => Told(d, c)).Distinct().OrderBy(d => d.Location.SourceTree?.FilePath, StringComparer.Ordinal).ThenBy(d => d.Location.SourceSpan.Start).ThenBy(d => d.Id, StringComparer.Ordinal))
        {
            bad |= d.Severity == DiagnosticSeverity.Error;
            var s = CSharpDiagnosticFormatter.Instance.Format(d, CultureInfo.InvariantCulture);
            text.Append(from != null && d.Location.IsInSource && s.StartsWith(from) ? s[from.Length..] : s).Append('\n');
        }
        w.Write(bad);
        w.Put(text.ToString());
    }

    // ---- What the command line and `.editorconfig` say ----

    sealed class Extra(string path, CommandLineArguments a) : AdditionalText
    {
        readonly Lazy<SourceText?> text = new(() => { try { return Read(path, a); } catch (IOException) { return null; } });
        public override string Path => path;
        public override SourceText? GetText(CancellationToken stop = default) => text.Value;
    }

    sealed class Values(ImmutableDictionary<string, string> all) : AnalyzerConfigOptions
    {
        public override bool TryGetValue(string key, out string value) => all.TryGetValue(key, out value!);
        public override IEnumerable<string> Keys => all.Keys;
    }

    sealed class Provider(AnalyzerConfigSet set) : AnalyzerConfigOptionsProvider
    {
        readonly System.Collections.Concurrent.ConcurrentDictionary<string, Values> all = new();
        Values At(string path) => all.GetOrAdd(path, p => new(set.GetOptionsForSourcePath(p).AnalyzerOptions));
        public override AnalyzerConfigOptions GlobalOptions { get; } = new Values(set.GlobalConfigOptions.AnalyzerOptions);
        public override AnalyzerConfigOptions GetOptions(SyntaxTree tree) => At(tree.FilePath);
        public override AnalyzerConfigOptions GetOptions(AdditionalText text) => At(text.Path);
    }

    sealed class Severities : SyntaxTreeOptionsProvider
    {
        readonly AnalyzerConfigOptionsResult everywhere;
        readonly Dictionary<SyntaxTree, AnalyzerConfigOptionsResult> trees = [];
        readonly HashSet<string> shown = [];
        /// <summary>Is there a setting for a whole category, or for all analyzers?</summary>
        public bool Bulk { get; }

        public Severities(AnalyzerConfigOptionsResult everywhere, SyntaxTree[] all, AnalyzerConfigOptionsResult[] results)
        {
            this.everywhere = everywhere;
            var seen = new HashSet<object>(ReferenceEqualityComparer.Instance);
            for (var i = 0; i < all.Length; i++)
            {
                trees[all[i]] = results[i];
                if (seen.Add(results[i].TreeOptions)) foreach (var x in results[i].TreeOptions) if (IsShown(x.Value)) shown.Add(x.Key);
                if (seen.Add(results[i].AnalyzerOptions)) Bulk |= results[i].AnalyzerOptions.Keys.Any(k => k.StartsWith("dotnet_analyzer_diagnostic.", StringComparison.OrdinalIgnoreCase));
            }
        }

        public bool ShownSomewhere(string id) => shown.Contains(id);

        public override GeneratedKind IsGenerated(SyntaxTree tree, CancellationToken stop) =>
            trees.TryGetValue(tree, out var r) && r.AnalyzerOptions.TryGetValue("generated_code", out var v) && bool.TryParse(v, out var yes) ? yes ? GeneratedKind.MarkedGenerated : GeneratedKind.NotGenerated : GeneratedKind.Unknown;
        public override bool TryGetDiagnosticValue(SyntaxTree tree, string id, CancellationToken stop, out ReportDiagnostic how)
        {
            if (trees.TryGetValue(tree, out var r)) return r.TreeOptions.TryGetValue(id, out how);
            how = ReportDiagnostic.Default;
            return false;
        }
        public override bool TryGetGlobalDiagnosticValue(string id, CancellationToken stop, out ReportDiagnostic how) => everywhere.TreeOptions.TryGetValue(id, out how);
    }
}

/// <summary>What one compilation can leave for the next: references, and analyzers that are loaded.</summary>
static class Shared
{
    static readonly Dictionary<(string, MetadataReferenceProperties), (string Stamp, MetadataReference Reference)> references = [];
    static readonly Dictionary<string, Loader> loaders = [];

    static string Stamp(string path) { var f = new FileInfo(path); return f.Exists ? $"{f.LastWriteTimeUtc.Ticks} {f.Length}" : ""; }

    public static MetadataReference Reference(string path, MetadataReferenceProperties p)
    {
        var stamp = Stamp(path);
        lock (references)
        {
            if (references.TryGetValue((path, p), out var x) && x.Stamp == stamp) return x.Reference;
            var r = MetadataReference.CreateFromFile(path, p);
            references[(path, p)] = (stamp, r);
            return r;
        }
    }

    /// <summary>One for each list of files as they are now: if one of them changes, all are loaded again.</summary>
    public static Loader Loader(string[] paths, bool serving)
    {
        var key = string.Join('\n', paths.Select(p => $"{p} {Stamp(p)}"));
        lock (loaders)
        {
            if (loaders.TryGetValue(key, out var x)) return x;
            return loaders[key] = new(paths, serving);
        }
    }

    /// <summary>Has so much been loaded that it is better to start again? Nothing that was loaded can be unloaded.</summary>
    public static bool Full { get { lock (loaders) return loaders.Count > 24; } }
}
