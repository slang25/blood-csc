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
    /// <summary>The projects that have what they refer to: an error in one of those stops MSBuild before this.</summary>
    readonly HashSet<int> referencesDone = new();
    StreamWriter? to;

    public void Initialize(IEventSource source)
    {
        to = new StreamWriter(Parameters ?? throw new LoggerException("Recorder needs a file to write to"), false, new UTF8Encoding(false), 1 << 16);
        Say("user", Environment.UserName);
        (source as IEventSource4)?.IncludeEvaluationPropertiesAndItems();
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
                Say("project", id, pf, framework);
                break;
            case ProjectEvaluationFinishedEventArgs { Properties: not null } v: Program(v); break;
            case ProjectImportedEventArgs i:
                if (i.ImportedProjectFile != null) SayOnce("import", i.ImportedProjectFile);
                else SayOnce("noimport", i.Message ?? "");
                break;
            case TargetStartedEventArgs t: targets[(c!.NodeId, c.TargetId)] = t.TargetName; break;
            case TargetFinishedEventArgs t when t.TargetName == "ResolveProjectReferences": referencesDone.Add(c!.ProjectContextId); break;
            case TargetSkippedEventArgs s when s.SkipReason == TargetSkipReason.OutputsUpToDate: Say("skipped", id, s.TargetName ?? "", s.TargetFile ?? ""); break;
            case TaskStartedEventArgs t:
                tasks[(c!.NodeId, c.TaskId)] = t.TaskName;
                SayOnce("task", t.TaskName, t.TaskAssemblyLocation ?? "", t.TaskFile ?? "");
                break;
            case TaskCommandLineEventArgs l: Say("command", id, l.TaskName ?? "", l.CommandLine ?? ""); break;
            case TaskParameterEventArgs p: Given(p, c); break;
            case BuildWarningEventArgs w: Say("warning", id, Task(c), Text(w), w.ProjectFile ?? "", c != null && referencesDone.Contains(c.ProjectContextId) ? "" : "early"); break;
            case BuildMessageEventArgs m:
                var task = Task(c);
                if (task == "Copy") Say("copy", id, Target(c), ProjectDir(c), m.Message ?? "");
                else if (m.Importance == MessageImportance.High) Say("said", id, task, m.Message ?? "");
                break;
            case BuildFinishedEventArgs f: Say("finished", f.Succeeded ? "yes" : "no"); break;
        }
    }

    /// <summary>What `dotnet run` would start.</summary>
    void Program(ProjectEvaluationFinishedEventArgs e)
    {
        var program = Value(e.Properties, "RunCommand");
        if (program != "") SayOnce("program", e.ProjectFile ?? "", Value(e.GlobalProperties, "TargetFramework"), program);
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

    static string Text(BuildWarningEventArgs w)
    {
        var at = string.IsNullOrEmpty(w.File) ? "MSBUILD" : w.File;
        var place = w.LineNumber == 0 ? at + " " : w.ColumnNumber == 0 ? $"{at}({w.LineNumber})" : $"{at}({w.LineNumber},{w.ColumnNumber})";
        return $"{place}: warning {w.Code}: {w.Message}";
    }

    /// <summary>The files given to a task, and for items whether they are to be copied to the output.</summary>
    void Given(TaskParameterEventArgs p, BuildEventContext? c)
    {
        if (p.Kind != TaskParameterMessageKind.TaskInput || p.Items == null) return;
        var task = Task(c);
        var dir = ProjectDir(c);
        foreach (var o in p.Items)
        {
            if (o is not ITaskItem i || i.ItemSpec.Length is 0 or > 4096 || i.ItemSpec.IndexOf('\n') >= 0) continue;
            string path;
            try { path = Path.GetFullPath(Path.Combine(dir, i.ItemSpec.Replace('\\', Path.DirectorySeparatorChar))); } catch (ArgumentException) { continue; }
            if (!exists.TryGetValue(path, out var there)) exists[path] = there = File.Exists(path);
            if (!there) continue;
            var copied = task == "AssignTargetPath" && i.GetMetadata("CopyToOutputDirectory") is not ("" or "Never");
            SayOnce("given", task, p.ParameterName ?? p.ItemType ?? "", path, copied ? "copied" : "");
        }
    }
}
