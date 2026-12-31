using System;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;

/// <summary>
/// Says which version Nerdbank.GitVersioning gives to folders: `Versions.dll FOLDER_OF_THE_PACKAGE FOLDER...`. For each
/// folder a line with its path, and then a line for every value, `NAME=VALUE`, as the task `GetBuildVersion` would have
/// it without a build server and without settings from project files. It is the package itself that is asked.
/// </summary>
static class Versions
{
    static readonly string[] Wanted =
    {
        "PublicRelease", "AssemblyVersion", "AssemblyFileVersion", "AssemblyInformationalVersion", "PrereleaseVersion", "NuGetPackageVersion", "GitCommitId",
        "GitCommitDate", "GitCommitAuthorDate",
    };

    static int Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += (_, e) =>
        {
            var file = Path.Combine(args[0], new AssemblyName(e.Name).Name + ".dll");
            return File.Exists(file) ? Assembly.LoadFrom(file) : null;
        };
        var package = Assembly.LoadFrom(Path.Combine(args[0], "Nerdbank.GitVersioning.dll"));
        Type context = package.GetType("Nerdbank.GitVersioning.GitContext", true)!, oracle = package.GetType("Nerdbank.GitVersioning.VersionOracle", true)!;
        // before 3.9 it was the same everywhere
        var engines = context.GetNestedType("Engine")!;
        var engine = context.GetMethod("GetEffectiveGitEngine")?.Invoke(null, new[] { Type.Missing }) ?? Enum.Parse(engines, "ReadOnly");
        var create = context.GetMethod("Create", new[] { typeof(string), typeof(string), engines })!;
        var make = oracle.GetConstructors().Single();
        var said = new StringBuilder();
        foreach (var folder in args.Skip(1))
        {
            using var at = (IDisposable)create.Invoke(null, new[] { folder, null, engine })!;
            var o = make.Invoke(make.GetParameters().Select((_, i) => i == 0 ? at : null).ToArray());
            said.Append(folder).Append('\n');
            foreach (var name in Wanted)
            {
                var v = oracle.GetProperty(name)!.GetValue(o);
                said.Append(name).Append('=').Append(v is DateTimeOffset d ? d.UtcTicks.ToString(CultureInfo.InvariantCulture) : Convert.ToString(v, CultureInfo.InvariantCulture)).Append('\n');
            }
        }
        Console.Out.Write(said);
        return 0;
    }
}
