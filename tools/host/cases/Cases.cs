// Analyzers and generators that do what is awkward. Which of them do something is said by names in the source.
using System;
using System.Collections.Immutable;
using System.Linq;
using System.Text;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp.Syntax;
using Microsoft.CodeAnalysis.Diagnostics;
using Microsoft.CodeAnalysis.Text;

[DiagnosticAnalyzer(LanguageNames.CSharp)]
public sealed class Names : DiagnosticAnalyzer
{
    static readonly DiagnosticDescriptor Bad = new("T001", "t", "'{0}' is a bad name", "Test", DiagnosticSeverity.Error, true);
    static readonly DiagnosticDescriptor Poor = new("T002", "t", "'{0}' is a poor name", "Test", DiagnosticSeverity.Warning, true, helpLinkUri: "https://example.com/T002");
    static readonly DiagnosticDescriptor Quiet = new("T003", "t", "'{0}' is a quiet name", "Test", DiagnosticSeverity.Info, true);
    static readonly DiagnosticDescriptor Off = new("T004", "t", "'{0}' is a name", "Test", DiagnosticSeverity.Warning, false);
    static readonly DiagnosticDescriptor End = new("T005", "t", "seen {0} types", "Test", DiagnosticSeverity.Warning, true);
    public override ImmutableArray<DiagnosticDescriptor> SupportedDiagnostics => [Bad, Poor, Quiet, Off, End];
    public override void Initialize(AnalysisContext context)
    {
        context.EnableConcurrentExecution();
        context.ConfigureGeneratedCodeAnalysis(GeneratedCodeAnalysisFlags.None);
        context.RegisterSymbolAction(c =>
        {
            var name = c.Symbol.Name;
            if (name == "Throws") throw new InvalidOperationException("thrown on purpose");
            var d = name.StartsWith("Bad") ? Bad : name.StartsWith("Poor") ? Poor : name.StartsWith("Quiet") ? Quiet : name.StartsWith("Off") ? Off : null;
            if (d != null) c.ReportDiagnostic(Diagnostic.Create(d, c.Symbol.Locations[0], name));
        }, SymbolKind.NamedType);
        context.RegisterCompilationAction(c =>
        {
            if (c.Compilation.GetTypeByMetadataName("Count") != null) c.ReportDiagnostic(Diagnostic.Create(End, Location.None, c.Compilation.Assembly.GlobalNamespace.GetTypeMembers().Length));
        });
    }
}

[DiagnosticAnalyzer(LanguageNames.CSharp)]
public sealed class Calm : DiagnosticSuppressor
{
    static readonly SuppressionDescriptor Field = new("S001", "CS0169", "calm"), Null = new("S002", "CS8618", "calm"), Own = new("S003", "T002", "calm");
    public override ImmutableArray<SuppressionDescriptor> SupportedSuppressions => [Field, Null, Own];
    public override void ReportSuppressions(SuppressionAnalysisContext context)
    {
        foreach (var d in context.ReportedDiagnostics)
            if (d.Location.SourceTree?.GetText().ToString().Contains("calm" + d.Id) == true)
                context.ReportSuppression(Suppression.Create(SupportedSuppressions.First(s => s.SuppressedDiagnosticId == d.Id), d));
    }
}

[Generator]
public sealed class Texts : IIncrementalGenerator
{
    static readonly DiagnosticDescriptor No = new("G001", "t", "no text for '{0}'", "Test", DiagnosticSeverity.Error, true);
    public void Initialize(IncrementalGeneratorInitializationContext context)
    {
        context.RegisterPostInitializationOutput(c => c.AddSource("Marker.g.cs", "class GeneratedMarker { }\n"));
        var classes = context.SyntaxProvider.CreateSyntaxProvider((n, _) => n is ClassDeclarationSyntax, (c, _) => ((ClassDeclarationSyntax)c.Node).Identifier.Text).Collect();
        var texts = context.AdditionalTextsProvider.Combine(context.AnalyzerConfigOptionsProvider).Select((x, _) =>
            (Name: System.IO.Path.GetFileNameWithoutExtension(x.Left.Path), Text: x.Left.GetText()?.ToString().Trim(),
             Kind: x.Right.GetOptions(x.Left).TryGetValue("build_metadata.AdditionalFiles.Kind", out var k) ? k : "none",
             Root: x.Right.GlobalOptions.TryGetValue("build_property.RootNamespace", out var r) ? r : "none")).Collect();
        context.RegisterSourceOutput(classes.Combine(texts), (c, x) =>
        {
            if (x.Left.Contains("GeneratorThrows")) throw new InvalidOperationException("thrown on purpose");
            if (x.Left.Contains("NoText")) c.ReportDiagnostic(Diagnostic.Create(No, Location.None, "NoText"));
            if (x.Left.Contains("WrongText")) c.AddSource("Wrong.g.cs", "class Wrong { int x = \"\"; }\n");
            foreach (var t in x.Right) c.AddSource(t.Name + ".g.cs", SourceText.From($"static class {t.Name} {{ public const string Text = \"{t.Text}\", Kind = \"{t.Kind}\", Root = \"{t.Root}\"; }}\n", Encoding.UTF8));
        });
    }
}
