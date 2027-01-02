using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using Microsoft.Build.Framework;

/// <summary>
/// Writes what a build did, one fact a line, its fields apart by tabs; `accel/facts.blood` reads them.
/// It decides nothing: which facts matter, and what they mean, is settled on the other side.
/// </summary>
public sealed class Recorder : ILogger
{
    public LoggerVerbosity Verbosity { get; set; } = LoggerVerbosity.Diagnostic;
    public string? Parameters { get; set; }

    readonly StringBuilder line = new();
    readonly HashSet<string> said = new();
    readonly Dictionary<int, string> projects = new();
    readonly Dictionary<int, string> projectDirs = new();
    readonly Dictionary<(int, int), string> targets = new();
    readonly Dictionary<(int, int), string> tasks = new();
    readonly Dictionary<string, bool> exists = new();
    /// <summary>The `Copy` tasks that are to make links, and of which kind.</summary>
    readonly Dictionary<(int, int), string> links = new();
    /// <summary>Whether tasks that are not told otherwise make symbolic links. Those that are told not to go by this too, as MSBuild can do them all.</summary>
    readonly bool symbolic = Environment.GetEnvironmentVariable("MSBuildUseSymboliclinksIfPossible") != null;
    /// <summary>F# compilations that have not said their command yet.</summary>
    readonly HashSet<(int, int)> unsaid = new();
    /// <summary>The projects that have what they refer to: an error in one of those stops MSBuild before this.</summary>
    readonly HashSet<int> referencesDone = new();
    /// <summary>Properties that say where no sources are looked for.</summary>
    static readonly HashSet<string> Places = new(StringComparer.OrdinalIgnoreCase)
    {
        "DefaultItemExcludes", "DefaultExcludesInProjectFolder", "OutputPath", "OutDir", "BaseOutputPath", "IntermediateOutputPath", "BaseIntermediateOutputPath",
        "PublishDir", "ArtifactsPath", "PackageOutputPath", "CompilerGeneratedFilesOutputPath",
    };
    StreamWriter? to;

    public void Initialize(IEventSource source)
    {
        to = new StreamWriter(Parameters ?? throw new LoggerException("Recorder needs a file to write to"), false, new UTF8Encoding(false), 1 << 16);
        Say("user", Environment.UserName);
        if (source is IEventSource4 more) more.IncludeEvaluationPropertiesAndItems();
        source.AnyEventRaised += (_, e) => { lock (line) Take(e); };
    }

    public void Shutdown() { to?.Dispose(); to = null; }

    void Format(params string[] fields)
    {
        line.Clear();
        for (var i = 0; i < fields.Length; i++)
        {
            if (i > 0) line.Append('\t');
            foreach (var c in fields[i])
                switch (c)
                {
                    case '\\': line.Append("\\\\"); break;
                    case '\t': line.Append("\\t"); break;
                    case '\n': line.Append("\\n"); break;
                    case '\r': line.Append("\\r"); break;
                    default: line.Append(c); break;
                }
        }
        line.Append('\n');
    }

    /// <summary>The task of MarkdownSnippets, which writes documents: what was written while it ran is its own work.</summary>
    const string Quoting = "MarkdownSnippets.DocoTask";

    static string Time(DateTime t) => ((t.ToUniversalTime() - new DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc)).Ticks * 100).ToString();

    void Say(params string[] fields)
    {
        Format(fields);
        to?.Write(line);
    }

    void SayOnce(params string[] fields)
    {
        Format(fields);
        if (said.Add(line.ToString())) to?.Write(line);
    }

    string ProjectDir(BuildEventContext? c) => c != null && projectDirs.TryGetValue(c.ProjectContextId, out var d) ? d : "";
    string Task(BuildEventContext? c) => c != null && tasks.TryGetValue((c.NodeId, c.TaskId), out var t) ? t : "";
    string Links(BuildEventContext? c) => symbolic ? "symbolic" : c != null && links.TryGetValue((c.NodeId, c.TaskId), out var l) ? l : "";
    string Target(BuildEventContext? c) => c != null && targets.TryGetValue((c.NodeId, c.TargetId), out var t) ? t : "";

    void Take(BuildEventArgs e)
    {
        var c = e.BuildEventContext;
        var id = (c?.ProjectContextId ?? -1).ToString();
        switch (e)
        {
            case ProjectStartedEventArgs p:
                var pf = p.ProjectFile ?? "";
                projects[c!.ProjectContextId] = pf;
                projectDirs[c.ProjectContextId] = Path.GetDirectoryName(pf) ?? "";
                var framework = "";
                if (p.GlobalProperties != null)
                    foreach (var g in p.GlobalProperties) if (g.Key == "TargetFramework") framework = g.Value;
                Say("project", id, pf, framework, c.EvaluationId.ToString());
                break;
            case ProjectEvaluationFinishedEventArgs v:
                if (v.Properties == null) break;
                Program(v);
                if (c == null) break;
                foreach (var o in v.Properties)
                {
                    var (name, value) = Property(o);
                    if (name != null && Places.Contains(name)) Say("place", c.EvaluationId.ToString(), name, value ?? "");
                }
                break;
            case ProjectImportedEventArgs i:
                if (i.ImportedProjectFile != null) SayOnce("import", i.ImportedProjectFile);
                else SayOnce("noimport", i.Message ?? "");
                break;
            case TargetStartedEventArgs t:
                targets[(c!.NodeId, c.TargetId)] = t.TargetName;
                SayOnce("target", t.TargetName);
                break;
            case TargetFinishedEventArgs t when t.TargetName == "ResolveProjectReferences": referencesDone.Add(c!.ProjectContextId); break;
            case TargetSkippedEventArgs s when s.SkipReason == TargetSkipReason.OutputsUpToDate: Say("skipped", id, s.TargetName ?? "", s.TargetFile ?? ""); break;
            case TaskStartedEventArgs t:
                tasks[(c!.NodeId, c.TaskId)] = t.TaskName;
                SayOnce("task", t.TaskName, t.TaskAssemblyLocation ?? "", t.TaskFile ?? "");
                if (t.TaskName == "Fsc") unsaid.Add((c.NodeId, c.TaskId));
                if (t.TaskName == Quoting) Say("quoting", Time(t.Timestamp));
                break;
            case TaskFinishedEventArgs t when t.TaskName == Quoting: Say("quoted", Time(t.Timestamp)); break;
            // a compilation of which we do not know the command must not go unnoticed
            case TaskFinishedEventArgs t when t.TaskName == "Fsc" && unsaid.Remove((c!.NodeId, c.TaskId)): Say("command", id, t.TaskName, ""); break;
            case TaskCommandLineEventArgs l: Say("command", id, l.TaskName ?? "", l.CommandLine ?? ""); break;
            case TaskParameterEventArgs p: Given(p, c); break;
            case BuildWarningEventArgs w: Say("warning", id, Task(c), Text(w), w.ProjectFile ?? "", c != null && referencesDone.Contains(c.ProjectContextId) ? "" : "early"); break;
            case BuildMessageEventArgs m:
                var task = Task(c);
                if (task == "Copy") Say("copy", id, Target(c), ProjectDir(c), m.Message ?? "", Links(c));
                // F#'s task says its command as a message like any other, one argument a line
                else if (task == "Fsc" && m.Message is { } f && f.Contains("fsc.dll\"") && f.IndexOf('\n') > 0)
                {
                    unsaid.Remove((c!.NodeId, c.TaskId));
                    Say("command", id, task, f);
                }
                else if (m.Importance == MessageImportance.High) Say("said", id, task, m.Message ?? "", Target(c));
                break;
            case BuildFinishedEventArgs f: Say("finished", f.Succeeded ? "yes" : "no"); break;
        }
    }

    /// <summary>A property as it comes from another node, or from this one as MSBuild itself has it: that type is not in the assembly for loggers.</summary>
    static (string?, string?) Property(object? o)
    {
        if (o is DictionaryEntry d) return (d.Key as string, d.Value as string);
        if (o is KeyValuePair<string, string> k) return (k.Key, k.Value);
        var t = o?.GetType();
        if (t == null) return (null, null);
        if (nameOf?.DeclaringType != t) (nameOf, valueOf) = (t.GetProperty("Name"), t.GetProperty("EvaluatedValue"));
        var name = nameOf?.GetValue(o) as string;
        return name != null && Places.Contains(name) ? (name, valueOf?.GetValue(o) as string) : (null, null);
    }

    static PropertyInfo? nameOf, valueOf;

    /// <summary>What `dotnet run` would start.</summary>
    void Program(ProjectEvaluationFinishedEventArgs e)
    {
        var program = Value(e.Properties, "RunCommand");
        if (program != "") SayOnce("program", e.ProjectFile ?? "", Value(e.GlobalProperties, "TargetFramework"), program);

        // what `dotnet test` would start; not for a project with several frameworks as a whole, nor
        // before its packages are there
        bool Is(string name) => Value(e.Properties, name).Trim().Equals("true", StringComparison.OrdinalIgnoreCase);
        bool Not(string name) => Value(e.Properties, name).Trim().Equals("false", StringComparison.OrdinalIgnoreCase);
        if (!Is("IsTestProject") && !Is("IsTestingPlatformApplication") || Value(e.GlobalProperties, "MSBuildIsRestoring") != "") return;
        string framework = Value(e.Properties, "TargetFramework"), frameworks = Value(e.Properties, "TargetFrameworks");
        if (framework == "" && frameworks != "") return;
        var serial = Not("TestTfmsInParallel") || !Is("TestTfmsInParallel") && Not("BuildInParallel");
        SayOnce("suite", e.ProjectFile ?? "", framework, (Is("IsTestingPlatformApplication") ? "platform " : "") + (serial ? "serial " : "") + (Is("UseArtifactsOutput") ? "artifacts " : ""),
            Value(e.Properties, "TargetPath"), program, Value(e.Properties, "RunArguments"), frameworks);
    }

    /// <summary>
    /// MSBuild gives properties as pairs, or from its own process as a type of an assembly that we do not refer to.
    /// </summary>
    static string Value(IEnumerable? properties, string name)
    {
        PropertyInfo? key = null, value = null;
        foreach (var o in properties ?? Array.Empty<object>())
        {
            if (o == null) continue;
            if (key?.DeclaringType != o.GetType())
            {
                key = o.GetType().GetProperty("Key") ?? o.GetType().GetProperty("Name");
                value = o.GetType().GetProperty("Value") ?? o.GetType().GetProperty("EvaluatedValue");
            }
            if (string.Equals(key?.GetValue(o) as string, name, StringComparison.OrdinalIgnoreCase)) return value?.GetValue(o) as string ?? "";
        }
        return "";
    }

    /// <summary>The items of a parameter, each followed by U+2028; each with its version and whether it is published, after U+2029.</summary>
    static string Joined(TaskParameterEventArgs p, bool whole)
    {
        var all = new StringBuilder();
        foreach (var o in p.Items)
        {
            if (o is ITaskItem i)
            {
                all.Append(i.ItemSpec);
                if (whole) all.Append('\u2029').Append(i.GetMetadata("Version")).Append('\u2029').Append(i.GetMetadata("Publish"));
            }
            else all.Append(o);
            all.Append('\u2028');
        }
        return all.ToString();
    }

    static string Text(BuildWarningEventArgs w)
    {
        var at = string.IsNullOrEmpty(w.File) ? "MSBUILD" : w.File;
        var place = w.LineNumber == 0 ? at + " " : w.ColumnNumber == 0 ? $"{at}({w.LineNumber})" : $"{at}({w.LineNumber},{w.ColumnNumber})";
        return $"{place}: warning {w.Code}: {w.Message}";
    }

    /// <summary>The files given to a task, and for items whether they are to be copied to the output.</summary>
    void Given(TaskParameterEventArgs p, BuildEventContext? c)
    {
        // what a package is made of, when it is not made again
        if (p.Items != null && p.Kind == TaskParameterMessageKind.AddItem && p.ItemType is "NuGetPackInput" or "NuGetPackOutput")
        {
            foreach (var o in p.Items) if (o is ITaskItem x && x.ItemSpec.Length > 0) SayOnce("packed", (c?.ProjectContextId ?? -1).ToString(), p.ItemType!, Path.GetFullPath(Path.Combine(ProjectDir(c), x.ItemSpec.Replace('\\', Path.DirectorySeparatorChar))));
            return;
        }
        // what is to be copied if it is newer: when nothing is, the target is skipped and names none of it
        var later = p.Kind == TaskParameterMessageKind.AddItem && p.ItemType == "_SourceItemsToCopyToOutputDirectory";
        if (p.Kind != TaskParameterMessageKind.TaskInput && !later || p.Items == null) return;
        var task = later ? "AddItem" : Task(c);
        var dir = ProjectDir(c);
        // `Copy` does not say this of what was there already. If it may make both kinds, that is for MSBuild to do
        if (task == "Copy" && p.ParameterName is "UseHardlinksIfPossible" or "UseSymboliclinksIfPossible" && Links(c) != "symbolic" && Joined(p, false).StartsWith("true", StringComparison.OrdinalIgnoreCase))
            links[(c!.NodeId, c.TaskId)] = p.ParameterName == "UseSymboliclinksIfPossible" ? "symbolic" : "hard";
        // what MSBuild's caches are hashes of: whole, as the order and the spelling count
        if (task == "Hash" && p.ParameterName == "ItemsToHash") Say("hash", (c?.ProjectContextId ?? -1).ToString(), Joined(p, false));
        if (task == "ResolvePackageAssets") Say("asset", $"{c!.NodeId}:{c.TaskId}", p.ParameterName ?? "", Joined(p, true));
        // what decides about a package, and where the SDK notes that it has checked one
        if (task == "PackTask" || task.EndsWith("ValidatePackageTask")) Say("pack", (c?.ProjectContextId ?? -1).ToString(), $"{task}.{p.ParameterName}", Joined(p, false));
        if (task == "Touch" && Target(c) == "RunPackageValidation" && p.Items.Count == 1 && p.Items[0] is ITaskItem seal) Say("pack", (c?.ProjectContextId ?? -1).ToString(), $"{task}.{p.ParameterName}", Path.GetFullPath(Path.Combine(dir, seal.ItemSpec)));
        foreach (var o in p.Items)
        {
            if (o is not ITaskItem i || i.ItemSpec.Length is 0 or > 4096 || i.ItemSpec.IndexOf('\n') >= 0) continue;
            string path;
            try { path = Path.GetFullPath(Path.Combine(dir, i.ItemSpec.Replace('\\', Path.DirectorySeparatorChar))); } catch (ArgumentException) { continue; }
            if (!exists.TryGetValue(path, out var there)) exists[path] = there = File.Exists(path);
            if (!there) continue;
            SayOnce("given", task, p.ParameterName ?? p.ItemType ?? "", path, later ? "copied" : "");
            if (later) Say("later", (c?.ProjectContextId ?? -1).ToString(), i.GetMetadata("TargetPath"), path);
        }
    }
}

/// <summary>
/// Stand in for the tasks that start the tests, so that everything `dotnet test` does before them can be
/// recorded without them. The parameters are those that `Microsoft.TestPlatform.targets` gives; with
/// one that is not here the build fails, and the real `dotnet test` is used.
/// </summary>
namespace Microsoft.TestPlatform.Build.Tasks
{
    public abstract class NoTests : ITask
    {
        public IBuildEngine? BuildEngine { get; set; }
        public ITaskHost? HostObject { get; set; }
        public bool Execute() => true;

        public ITaskItem? TestFileFullPath { get; set; }
        public string? VSTestSetting { get; set; }
        public ITaskItem[]? VSTestTestAdapterPath { get; set; }
        public string? VSTestFramework { get; set; }
        public string? VSTestPlatform { get; set; }
        public string? VSTestTestCaseFilter { get; set; }
        public string[]? VSTestLogger { get; set; }
        public string? VSTestListTests { get; set; }
        public string? VSTestDiag { get; set; }
        public string[]? VSTestCLIRunSettings { get; set; }
        public ITaskItem? VSTestConsolePath { get; set; }
        public ITaskItem? VSTestResultsDirectory { get; set; }
        public string? VSTestVerbosity { get; set; }
        public string[]? VSTestCollect { get; set; }
        public string? VSTestBlame { get; set; }
        public string? VSTestBlameCrash { get; set; }
        public string? VSTestBlameCrashDumpType { get; set; }
        public string? VSTestBlameCrashCollectAlways { get; set; }
        public string? VSTestBlameHang { get; set; }
        public string? VSTestBlameHangDumpType { get; set; }
        public string? VSTestBlameHangTimeout { get; set; }
        public ITaskItem? VSTestTraceDataCollectorDirectoryPath { get; set; }
        public string? VSTestArtifactsProcessingMode { get; set; }
        public string? VSTestSessionCorrelationId { get; set; }
        public string? VSTestNoLogo { get; set; }
    }

    public sealed class VSTestTask : NoTests { }
    public sealed class VSTestTask2 : NoTests { }

    public sealed class VSTestLogsTask : ITask
    {
        public IBuildEngine? BuildEngine { get; set; }
        public ITaskHost? HostObject { get; set; }
        public string? LogType { get; set; }
        public string? ProjectFilePath { get; set; }
        public bool Execute() => true;
    }
}
