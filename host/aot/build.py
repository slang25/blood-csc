#!/usr/bin/env python3
"""build.py FOLDER RSP...: compiles Roslyn and the analyzers and generators that some command lines have into one native
library, for the `csc` in FOLDER (what host/build.sh made). An RSP is a response file of `csc`, or a file with only
`/analyzer:PATH` lines, and `/r:PATH` for what generated code needs. `/roslyn:FOLDER` in it says which Roslyn; otherwise it
is that of the SDK that the paths are in.

It goes to FOLDER/aot/NAME.so, with NAME.list beside it: the SHA-256 of csc-host.dll, which is what else it was made from, of
the two files of Roslyn and of all analyzers. `csc` uses it for every command line whose files are all in that list. Takes
minutes and several GB. A library is only kept if all of its analyzers say the same about a small source as with .NET."""
import collections, glob, hashlib, json, os, re, shutil, signal, subprocess, sys, tempfile
from xml.sax.saxutils import quoteattr

here = os.path.dirname(os.path.realpath(__file__))
ROSLYN = ['Microsoft.CodeAnalysis.dll', 'Microsoft.CodeAnalysis.CSharp.dll']

def sha(path):
    with open(path, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def options(rsp):
    """The analyzers, the Roslyn and the references of a response file."""
    found, roslyn, refs = [], None, []
    for l in open(rsp, encoding='utf-8-sig'):
        l = l.strip().replace('"', '')
        m = re.match(r'[/-](a|analyzer|roslyn|r|reference):(.*)', l, re.I)
        if not m: continue
        if m[1].lower() == 'roslyn': roslyn = m[2]
        elif m[1].lower().startswith('r'): refs.append(os.path.abspath(m[2].split('=')[-1]))
        else: found += [os.path.abspath(p) for p in re.split('[,;]', m[2]) if p]
    return found, roslyn, refs

def roslyn_of(paths):
    """As `roslyn_folder` in host.blood."""
    for p in paths:
        m = re.match(r'(.*?/sdk/[^/]+)/', p)
        if m and os.path.exists(f'{m[1]}/Roslyn/bincore/{ROSLYN[1]}'): return f'{m[1]}/Roslyn/bincore'
    sys.exit('no SDK in the paths of the analyzers: say which Roslyn with /roslyn:FOLDER')

def dotnet(*args, **how):
    # .NET only takes three quarters of what a job may have if it is not told to take more: 90%, in hexadecimal
    if subprocess.run(['dotnet', *args], env={**os.environ, 'BLOOD_DOTNET': 'off', 'DOTNET_GCHeapHardLimitPercent': '5A'}, **how).returncode: sys.exit(f'dotnet {args[0]} failed')

SOURCE = """using System; using System.Collections.Generic; using System.Linq; using System.Text.Json.Serialization; using System.Text.RegularExpressions;
using System.Runtime.InteropServices; using System.Threading.Tasks;
namespace Trial {
    public class thing : IDisposable {
        private int unused; public static List<int> Items = new List<int>(); public string Name { get; set; }
        public async Task<int> Get(string text) { if (text == null) throw new Exception(); try { await Task.Delay(1); } catch (Exception e) { throw e; } return Items.Where(x => x > 1).Count(); }
        public void Dispose() { GC.Collect(); Console.WriteLine(string.Format("{0}", Name.ToLower())); }
    }
}
"""
# what wakes a generator, for those that there are
WAKES = {
    'System.Text.RegularExpressions.Generator.dll': 'partial class One { [GeneratedRegex("a+b")] private static partial Regex Pattern(); }',
    'Microsoft.Interop.LibraryImportGenerator.dll': 'partial class Two { [LibraryImport("libc", StringMarshalling = StringMarshalling.Utf8)] private static partial int puts(string s); }',
    'System.Text.Json.SourceGeneration.dll': '[JsonSerializable(typeof(Trial.thing))] partial class Three : JsonSerializerContext { }',
}

def trial(csc, library, listed, roslyn, files, refs, folder):
    """Do they all do the same as with .NET, as errors and as warnings that are off otherwise? With `refs`, as what some generators
    write needs the library that they come with."""
    os.makedirs(f'{folder}/aot'); os.makedirs(f'{folder}/out')
    os.symlink(library, f'{folder}/aot/it.so'); os.symlink(listed, f'{folder}/aot/it.list')
    with open(f'{folder}/a.cs', 'w') as f: f.write(SOURCE + '\n'.join(v for k, v in WAKES.items() if k in map(os.path.basename, files)))
    with open(f'{folder}/.globalconfig', 'w') as f: f.write('is_global = true\ndotnet_analyzer_diagnostic.severity = warning\n')
    root = os.path.dirname(os.path.realpath(shutil.which('dotnet')))
    pack = max(glob.glob(f'{root}/packs/Microsoft.NETCore.App.Ref/*/ref/net*'), key=lambda p: [int(x) for x in re.findall(r'\d+', p.split('/')[-3])])
    own = glob.glob(f'{pack}/*.dll')
    refs = {n: r for n, r in refs.items() if n not in map(os.path.basename, own) and os.path.exists(r)}
    said = []
    for how in ('/aot-', '/aot+'):
        p = subprocess.run([csc, '/target:library', '/unsafe+', '/langversion:preview', '/deterministic+', '/debug:portable', '/optimize+', '/analyzerconfig:.globalconfig', f'/roslyn:{roslyn}', f'/aot:{folder}/aot', how, '/out:out/a.dll', f'/generatedfilesout:{folder}/out',
                            *('/r:' + r for r in [*own, *refs.values()]), *('/analyzer:' + x for x in files), 'a.cs'], cwd=folder, capture_output=True, text=True)
        made = {f: sha(f) for f in sorted(glob.glob(f'{folder}/out/**', recursive=True)) if os.path.isfile(f)}
        for f in made: os.remove(f)
        said.append((p.returncode, sorted((p.stdout + p.stderr).splitlines()), made))
    # the assembly, its PDB, and if there was something to say or to write, that
    if said[0][0] != 0 or len(said[0][2]) < 2: sys.exit('the trial does not even work with .NET:\n' + '\n'.join(said[0][1][:20]))
    if said[0] == said[1]: return len(said[0][1]), len(said[0][2]) - 2
    one, two = set(said[0][1]), set(said[1][1])
    for l in sorted(one - two)[:20]: print('only with .NET: ' + l, file=sys.stderr)
    for l in sorted(two - one)[:20]: print('only native:    ' + l, file=sys.stderr)
    sys.exit(f'not the same as with .NET, so not kept: exit codes {said[0][0]} and {said[1][0]}, files {"the same" if said[0][2] == said[1][2] else "different"}')

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    to = os.path.join(os.path.abspath(sys.argv[1]), 'aot')
    files, folders, refs = {}, set(), {}     # hash -> path, name -> path
    for rsp in sys.argv[2:]:
        found, roslyn, needs = options(rsp)
        refs.update((os.path.basename(r), r) for r in needs)
        folders.add(os.path.realpath(roslyn or roslyn_of(found)))
        for p in found: files.setdefault(sha(p), p)
    if len(folders) != 1: sys.exit('one Roslyn for each library, not ' + ' and '.join(sorted(folders)))
    roslyn = folders.pop()
    # There can be one assembly of a name in a library.
    names = collections.defaultdict(list)
    for p in files.values(): names[os.path.basename(p).lower()].append(p)
    twice = [p for ps in names.values() if len(ps) > 1 for p in ps]
    if twice: sys.exit('different files of one name cannot be in one library:\n  ' + '\n  '.join(twice))
    # Those that come with Roslyn are Roslyn's, whatever an analyzer brings along.
    own = {f.lower() for f in os.listdir(roslyn) if f.endswith('.dll')}
    extras = sorted((p for p in files.values() if os.path.basename(p).lower() not in own), key=os.path.basename)
    version = json.load(open(f'{roslyn}/csc.runtimeconfig.json'))['runtimeOptions']['framework']['version']
    listed = [f'host {sha(f"{sys.argv[1]}/csc-host.dll")} csc-host.dll'] + [f'roslyn {sha(f"{roslyn}/{f}")} {f}' for f in ROSLYN] + sorted(f'analyzer {h} {os.path.basename(p)}' for h, p in files.items())
    name = hashlib.sha256('\n'.join(listed).encode()).hexdigest()[:16]

    os.makedirs(to, exist_ok=True)
    made = tempfile.mkdtemp(prefix='.made.', dir=to)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit('stopped'))       # so that `made` goes then, too
    try:
        with open(f'{made}/roots.xml', 'w') as f: dotnet('run', f'{here}/roots.cs', '--', roslyn, *extras, stdout=f, cwd=made)
        def reference(p, alias=None):
            n = os.path.splitext(os.path.basename(p))[0]
            return f'    <Reference Include={quoteattr(n)} HintPath={quoteattr(p)}' + (f' Aliases="{alias}"' if alias else '') + ' />\n'
        with open(f'{made}/extras.props', 'w') as f:
            f.write(f'<Project>\n  <PropertyGroup>\n    <TargetFramework>net{version.split(".")[0]}.0</TargetFramework>\n  </PropertyGroup>\n  <ItemGroup>\n')
            for x in sorted(os.listdir(roslyn)):
                if x.lower() in own - {'csc.dll', 'vbc.dll', 'vbcscompiler.dll'}: f.write(reference(f'{roslyn}/{x}'))
            # all of Roslyn, too, as analyzers look there for what only newer ones have
            for x in ROSLYN: f.write(f'    <TrimmerRootAssembly Include="{x[:-4]}" />\n')
            f.write(f'    <TrimmerRootDescriptor Include="{made}/roots.xml" />\n')
            for i, p in enumerate(extras): f.write(reference(p, f'extra{i}'))
            f.write('  </ItemGroup>\n</Project>\n')
        dotnet('publish', f'{here}/Aot.csproj', '-c', 'Release', '-r', 'linux-x64', '-v', 'q', '--nologo', '--disable-build-servers',
               f'-p:Extras={made}/extras.props', '--artifacts-path', f'{made}/obj', '-o', f'{made}/out', stdout=sys.stderr, cwd=made)
        library, = glob.glob(f'{made}/out/*csc-aot.so')         # .NET 11 puts `lib` before it
        with open(f'{made}/list', 'w') as f: f.write('\n'.join(listed) + '\n')
        messages, wrote = trial(os.path.abspath(f'{sys.argv[1]}/csc'), library, f'{made}/list', roslyn, sorted(files.values()), refs, f'{made}/trial')
        os.replace(library, f'{to}/{name}.so')
        # last, as it is what `csc` looks for
        os.replace(f'{made}/list', f'{to}/{name}.list')
    finally: shutil.rmtree(made, ignore_errors=True)
    print(f'{to}/{name}.so: {os.path.getsize(f"{to}/{name}.so") >> 20} MB, Roslyn and {len(files)} files; {messages} messages and {wrote} files in a trial are the same as with .NET')

if __name__ == '__main__': main()
