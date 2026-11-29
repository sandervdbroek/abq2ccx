#!/usr/bin/env python3
"""Check the built distributions before they are uploaded (CI and the release run it).

    python -m build
    python tools/check_dist.py dist

The wheel is installed into a fresh virtual environment (without a package index: abq2ccx has no
dependencies), where ``abq2ccx --version`` and the conversion of one example must work.  The
sdist is unpacked into an empty folder and the unit tests run from there, so that it holds every
file they read (MANIFEST.in); with pytest installed the corpus tests that need no corpus run too.
Exit status 1 at the first step that fails.
"""
import argparse
import glob
import importlib.util
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv

EXAMPLE = "nle10_thickplate"


class Failed(Exception):
    pass


def one(dist, pattern):
    """The only file of ``dist`` that matches ``pattern``: a second one would be uploaded
    unchecked."""
    found = sorted(glob.glob(os.path.join(glob.escape(dist), pattern)))
    if len(found) != 1:
        raise Failed(f"{dist}: {len(found)} files match {pattern}, expected one")
    return os.path.abspath(found[0])


def run(args, cwd, env):
    """Run ``args``; return what it printed, or fail with the end of it."""
    p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, errors="replace")
    if p.returncode:
        tail = "\n".join((p.stdout + p.stderr).splitlines()[-40:])
        raise Failed(f"{' '.join(args)}: exit {p.returncode}\n{tail}")
    return p.stdout


def unpack(sdist, folder):
    """Unpack ``sdist`` into ``folder``; return its single top folder."""
    with tarfile.open(sdist) as tar:
        if hasattr(tarfile, "data_filter"):
            tar.extractall(folder, filter="data")
        else:                                   # Python before the extraction filters
            tar.extractall(folder)
    top = os.listdir(folder)
    if len(top) != 1:
        raise Failed(f"{sdist}: unpacks to {len(top)} entries, expected one folder")
    return os.path.join(folder, top[0])


def check(dist, work, say):
    wheel, sdist = one(dist, "*.whl"), one(dist, "*.tar.gz")
    version = os.path.basename(wheel).split("-")[1]
    # nothing of the source tree this script runs from may be imported
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    src = unpack(sdist, os.path.join(work, "sdist"))

    say(f"installing {os.path.basename(wheel)} into a fresh environment")
    home = os.path.join(work, "env")
    venv.create(home, with_pip=True)
    bin_dir = os.path.join(home, "Scripts" if os.name == "nt" else "bin")
    python = os.path.join(bin_dir, "python")
    run([python, "-m", "pip", "install", "--no-index", "--no-deps",
         "--disable-pip-version-check", wheel], work, env)
    command = os.path.join(bin_dir, "abq2ccx")
    said = run([command, "--version"], work, env).strip()
    if said.split() != ["abq2ccx", version]:
        raise Failed(f"abq2ccx --version says {said!r}, the wheel is version {version}")
    example = os.path.join("examples", EXAMPLE + ".inp")
    if not os.path.isfile(os.path.join(src, example)):
        raise Failed(f"the sdist lacks {example} (MANIFEST.in)")
    shutil.copy(os.path.join(src, example), work)
    run([command, EXAMPLE + ".inp", "--outdir", "converted", "--quiet"], work, env)
    deck = os.path.join(work, "converted", EXAMPLE + "_ccx.inp")
    if not (os.path.isfile(deck) and os.path.getsize(deck)):
        raise Failed(f"the installed abq2ccx wrote no {os.path.basename(deck)}")

    say(f"running the unit tests from the unpacked {os.path.basename(sdist)}")
    out = run([sys.executable, os.path.join("tests", "test_convert.py")], src, env)
    say("  " + (out.strip().splitlines() or ["(no output)"])[-1])
    if importlib.util.find_spec("pytest") is None:
        say("pytest is not installed: the corpus tests that need no corpus were not run")
        return
    out = run([sys.executable, "-m", "pytest", os.path.join("tests", "test_corpus.py"), "-q",
               "-p", "no:cacheprovider"], src, env)
    say("  " + (out.strip().splitlines() or ["(no output)"])[-1])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dist", help="the folder with one wheel and one sdist (dist/)")
    args = ap.parse_args(argv)
    say = lambda line: print(line, flush=True)  # noqa: E731
    with tempfile.TemporaryDirectory(prefix="abq2ccx-dist-") as work:
        try:
            check(os.path.abspath(args.dist), work, say)
        except Failed as e:
            print(f"check_dist: FAILED: {e}", file=sys.stderr)
            return 1
    say("check_dist: the wheel installs and converts, and the tests run from the sdist")
    return 0


if __name__ == "__main__":
    sys.exit(main())
