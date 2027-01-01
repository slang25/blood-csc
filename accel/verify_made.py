"""Makes a small repository, and runs several checks at the same time, each on a clone of its own.

For the scripts `accel/verify_*.py FOLDER WORK` that check one kind of project. FOLDER holds the stand-in
(accel/build.sh), and WORK must not exist yet. SDK chooses the version (11.0.101), and WORKERS (8) how many run
at the same time. ONLY: the names of the checks to run instead of all, with semicolons between them, as in `ONLY="build; build, a commit further"`.
"""
import concurrent.futures, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
tool, work = map(os.path.abspath, sys.argv[1:3])
sdk = os.environ.get("SDK", "11.0.101")
new = f"net{sdk.split('.')[0]}.0"
repo = work + "/repo"

# the two halves of what `verify.py` does
EARLY = "nothing,body,body again,public,touch,error,error again,mended,lost output,new file,edit new file,file gone,settings"
LATE = "project,after project,environment,environment back,commit,body after commit,branch,switch back,as it was"


def put_bytes(path, data):
    os.makedirs(os.path.dirname(f"{repo}/{path}"), exist_ok=True)
    with open(f"{repo}/{path}", "wb") as f:
        f.write(data)


def put(path, text): put_bytes(path, text.encode())


def proj(framework, properties="", items=""):
    which = "TargetFrameworks" if ";" in framework else "TargetFramework"
    return f'<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup><{which}>{framework}</{which}>{properties}</PropertyGroup>\n  <ItemGroup>{items}</ItemGroup>\n</Project>\n'


def refer(*to): return "".join(f'<ProjectReference Include="../{t}" />' for t in to)
def take(*files): return "".join(f'<Compile Include="{f}" />' for f in files)
def solution(*projects): put("All.slnx", "<Solution>" + "".join(f'<Project Path="{p}" />' for p in projects) + "</Solution>\n")


def commit():
    for a in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "one"]):
        subprocess.run(["git", "-C", repo, "-c", "user.name=v", "-c", "user.email=v@localhost", *a], check=True, capture_output=True)


def verify(jobs, remote=""):
    """Each of `jobs` is a script, what it is given after the clone, and variables for it. `remote`: where the clones say they are from."""
    if only := [x.strip() for x in os.environ.get("ONLY", "").split(";") if x.strip()]:
        if unknown := [x for x in only if x not in jobs]: sys.exit(f"ONLY names no check of ours: {'; '.join(unknown)}. There are: {'; '.join(jobs)}")
        jobs = {k: v for k, v in jobs.items() if k in only}

    def do(name):
        script, args, variables = jobs[name]
        clone = work + "/" + "".join(c for c in name if c.isalnum())
        subprocess.run(["git", "clone", "-q", repo, clone], check=True)
        if remote: subprocess.run(["git", "-C", clone, "remote", "set-url", "origin", remote], check=True)
        between = [clone + ".w"] if script == "verify_adopt.py" else []
        with open(clone + ".txt", "w") as out:
            code = subprocess.run([sys.executable, "-u", f"{here}/{script}", tool, clone, *between, *args], stdout=out, stderr=subprocess.STDOUT,
                env=dict(os.environ, NuGetAudit="false", WORK=work, **variables)).returncode
        # left to MSBuild it is always right
        if any(s in open(clone + ".txt").read() for s in ("left to MSBuild", "cannot be replayed")): code = code or 1
        return name, code, clone + ".txt"

    bad = 0
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("WORKERS", "8"))) as pool:
        for name, code, log in pool.map(do, jobs):
            print(f"{'right' if code == 0 else 'WRONG'}  {name}  ({log})", flush=True)
            bad += code != 0
    print("RIGHT" if not bad else f"{bad} WRONG")
    sys.exit(bool(bad))


if os.path.exists(work): sys.exit(f"{work} is there already")
put("global.json", '{"sdk":{"version":"%s","rollForward":"disable"},"test":{"runner":"Microsoft.Testing.Platform"}}' % sdk)
put(".gitignore", "bin/\nobj/\n")
