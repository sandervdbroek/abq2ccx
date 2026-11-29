#!/usr/bin/env python3
"""Run the corpus decks in one or more ccx binaries and compare what they give.

    python3 -I tools/corpus_census.py --ccx 223=PATH --ccx 224=PATH
    python3 -I tools/corpus_census.py --compare ccx-census/223.jsonl ccx-census/224.jsonl

The corpus gate (tests/test_corpus.py) asks whether each gated deck still solves in one ccx.
This asks what changes between two: another ccx version or build, or another converter.

The gated decks (expect_solve, parse_only; --all: every deck in corpus/files) are converted
once each, and the same converted deck runs in every --ccx (default: the one the gate finds) as
the gate runs it: validate_with_ccx.ccx_job, one thread, --timeout seconds (300), 100 MB of
output, files of at most 4 GB (POSIX); --jobs decks at once (3).  Corpus decks are untrusted
data (python -I), and one deck's run can need 7 GB of memory.

Each binary has its own result file, <--out>/<NAME>.jsonl (NAME: --ccx NAME=PATH, else
ccx-VERSION), one JSON line per deck and run: the solve judge's verdict ("status"), the one the
gate wants ("want", "ok"), ccx's first *ERROR lines, its *WARNING count, the seconds, a
fingerprint of the results ("fp", see fingerprint) and the check of a published answer ("ref").
A later run of the same command goes on where the last one stopped: it skips the decks the file
already holds for this abq2ccx.py, this ccx binary and this --timeout, and appends the others
(the last line of a deck counts).

--compare A B prints the verdicts that changed from file A to file B and the results that differ
by more than --tol (1e-4, relative; values below --floor, 1e-12, count as equal).  It exits 0
when the two agree on every deck, 1 otherwise.
"""

import argparse
import collections
import concurrent.futures
import fnmatch
import hashlib
import json
import math
import os
import shutil
import signal
import sys
import tempfile
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, ROOT)
import test_corpus as T  # noqa: E402  (the gate's decks, conversion and published answers)
from test_corpus import A, V  # noqa: E402  (abq2ccx, validate_with_ccx)

FSIZE = 4 << 30                         # bytes each file ccx writes may reach (POSIX)
RETRY = ("census-error",)               # verdicts a later run tries again
INTERRUPTS = (-signal.SIGINT, -signal.SIGTERM, 0xC000013A)       # (the last: Windows' Ctrl-C)
Binary = collections.namedtuple("Binary", "name path env version ident")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def fingerprint(job):
    """What the results of ``job`` (its path without extension) hold, small enough to keep: for
    each .frd result block name of the last step (the last block of that name) [rows, largest
    |value|, time, root mean square], and the first ten eigenvalues ("eig") and buckling factors
    ("buckle") of the .dat."""
    out = {}
    index = A.frd_index(job + ".frd")
    last = max((step for step, _, _, _ in index), default=0)
    blocks = {name: (time, offset) for step, time, name, offset in index
              if step == last and name not in ("NODES", "ELEMENTS")}
    for name, (time, offset) in blocks.items():
        rows, big, squares, count = 0, 0.0, 0.0, 0
        for _, values in A.frd_rows(job + ".frd", offset):
            rows += 1
            for v in values:
                if math.isfinite(v):
                    big, squares, count = max(big, abs(v)), squares + v * v, count + 1
        out[name] = [rows, big, time, math.sqrt(squares / count) if count else 0.0]
    if os.path.exists(job + ".dat"):
        for key, values in (("eig", T.eigenvalues(job + ".dat")),
                            ("buckle", V.dat_eigen_table(job + ".dat",
                                                         "B U C K L I N G   F A C T O R"))):
            if values:
                out[key] = values[:10]
    return out


# --- running --------------------------------------------------------------------

def binaries_of(specs, parser):
    """The Binary of each --ccx [NAME=]PATH in ``specs`` (none: the gate's ccx), each one run
    once (ccx -v) so that a binary that cannot start fails here, not on every deck."""
    out = []
    for spec in specs or [None]:
        name, path = None, spec
        if spec and "=" in spec and not os.path.isfile(spec):
            name, path = spec.split("=", 1)
        exe, extra = A.find_ccx(path)
        if not exe:
            parser.error(f"no ccx at {path}" if path else "no ccx found: give --ccx PATH")
        env = {**os.environ, **extra}
        try:
            probe = A.run_ccx_job([exe, "-v"], env=env, timeout=60, log_limit=1 << 20,
                                  stop_at_limit=True)
        except OSError as exc:
            parser.error(f"cannot start {exe}: {exc}")
        said = (probe.stdout + probe.stderr).strip()
        if "Version" not in said:                       # (a development build: "DEVELOPMENT")
            parser.error(f"{exe} -v names no version (exit code {probe.returncode}): {said[:400]}")
        version = A.ccx_version(exe, env)
        out.append(Binary(name or f"ccx-{version or 'unknown'}", exe, extra, version, sha256(exe)))
    names = [b.name for b in out]
    if len(set(names)) < len(names):
        parser.error(f"two binaries are named {names}: give each a name with --ccx NAME=PATH")
    bad = [n for n in names if n != os.path.basename(n) or n in ("", ".", "..")]
    if bad:
        parser.error(f"--ccx NAME=PATH: {bad[0]!r} is no file name")
    return out


def records(path):
    """{deck: its last record} of a result file; a line cut short by a stopped run is skipped."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
                out[rec["name"]] = rec
            except (ValueError, KeyError, TypeError):
                pass
    return out


def append(path, rec):
    with open(path, "a+b") as fh:
        end = fh.seek(0, os.SEEK_END)
        if end:                             # a line a stopped run cut short stays its own
            fh.seek(end - 1)
            if fh.read(1) != b"\n":
                fh.write(b"\n")
        fh.write((json.dumps(rec) + "\n").encode("utf-8"))


class Interrupted(Exception):
    pass


def run_binary(entry, binary, text, want, timeout):
    """One converted deck in one ccx: the record's fields."""
    rec = {"status": "census-error", "errors": [], "nwarn": 0, "sec": 0.0}
    d = tempfile.mkdtemp(prefix="census_")
    try:
        job = os.path.join(d, "job")
        with open(job + ".inp", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        run = V.ccx_job(binary.path, binary.env, d, timeout, fsize=FSIZE)
        if run.returncode in INTERRUPTS:
            raise Interrupted
        rec.update(status=run.status(job), sec=round(run.seconds, 2),
                   errors=[line[:160] for (kind, line) in run.messages if kind == "*ERROR"][:3],
                   nwarn=run.counts["*WARNING"])
        if rec["status"] == "solved":
            try:
                rec["fp"] = fingerprint(job)
            except Exception as exc:  # noqa: BLE001  (a census goes on)
                rec["fp_error"] = f"{type(exc).__name__}: {exc}"[:200]
        if entry.get("reference") and entry["expect_solve"]:
            try:
                values = T.reference_values(job, entry["reference"]["read"]) \
                    if rec["status"] == "solved" else None
            except (OSError, LookupError, ValueError) as exc:
                values = exc
            rec["ref"] = list(T.reference_check(entry, values))
    except Interrupted:
        raise
    except Exception as exc:  # noqa: BLE001  (a full disk, no memory: tried again later)
        rec["errors"] = [f"{type(exc).__name__}: {exc}"[:300]]
    finally:
        shutil.rmtree(d, ignore_errors=True)
    if want is not None:
        rec["ok"] = (rec["status"] in want) and rec.get("ref", [""])[0] != "MISS"
    return rec


def census(args, parser):
    decks = sorted(T.present(), key=lambda e: e["name"])
    if not decks:
        parser.error("corpus/files/ is empty: run python corpus/fetch.py")
    if args.only:
        patterns = [p.strip() for p in ",".join(args.only).split(",") if p.strip()]
        for p in patterns:
            if not any(fnmatch.fnmatchcase(e["name"], p) for e in decks):
                parser.error(f"no deck in corpus/files is named or matches {p!r}")
        if not patterns:
            parser.error("--only names no deck")
        decks = [e for e in decks if any(fnmatch.fnmatchcase(e["name"], p) for p in patterns)]
    elif not args.all:
        decks = [e for e in decks if e["expect_solve"] or e.get("parse_only")]
    binaries = binaries_of(args.ccx, parser)
    converter = sha256(A.__file__)
    os.makedirs(args.out, exist_ok=True)
    files = {b.name: os.path.join(args.out, b.name + ".jsonl") for b in binaries}
    done = {b.name: records(files[b.name]) if os.path.exists(files[b.name]) else {} for b in binaries}

    def pending(entry):
        out = []
        for b in binaries:
            rec = done[b.name].get(entry["name"])
            if not rec or rec.get("status") in RETRY or (
                    rec.get("converter"), rec.get("ccx_id"), rec.get("timeout")) != (
                    converter, b.ident, args.timeout):
                out.append(b)
        return out
    todo = [(e, p) for e, p in ((e, pending(e)) for e in decks) if p]
    for b in binaries:
        print(f"{b.name}: {b.path} (ccx {b.version or 'version unknown'}) -> {files[b.name]}")
    print(f"{len(decks)} deck(s), {len(decks) - len(todo)} of them done before; converter "
          f"{converter}; {args.jobs} at once", flush=True)

    stop, converting, writing = threading.Event(), threading.Lock(), threading.Lock()

    def one(entry, runs):
        """Convert ``entry`` once, run it in each of ``runs``; returns the records."""
        if stop.is_set():
            raise Interrupted
        base = {"name": entry["name"], "converter": converter, "timeout": args.timeout,
                "kind": "solve" if entry["expect_solve"] else
                "parse" if entry.get("parse_only") else "other"}
        texts, wants, errors = {}, {}, {}     # per target: each binary gets the deck for its
        for target in sorted({A.ccx_target_for(b.version) for b in runs}):     # version (--run's)
            try:
                with converting:            # (one at a time: the GIL would serialize them)
                    texts[target] = T.convert(entry["name"], ccx_version=target)[0]
                wants[target] = [T.expected_solve(texts[target])] if entry["expect_solve"] else \
                    ["accepted", "solved"] if entry.get("parse_only") else None
            except Exception as exc:  # noqa: BLE001
                errors[target] = f"{type(exc).__name__}: {exc}"[:300]
        out = []
        for b in runs:
            target = A.ccx_target_for(b.version)
            want = wants.get(target)
            if target not in errors:
                rec = run_binary(entry, b, texts[target], want, args.timeout)
            else:
                rec = {"status": "convert-error", "errors": [errors[target]], "nwarn": 0,
                       "sec": 0.0, "ok": False}
            if stop.is_set():
                raise Interrupted
            rec = {**base, "ccx": b.version, "target": target, "ccx_id": b.ident,
                   "want": want[0] if want else None, **rec}
            with writing:
                append(files[b.name], rec)
            out.append((b, rec))
        return out

    summary = {b.name: collections.Counter() for b in binaries}
    odd = {b.name: [] for b in binaries}
    pool = concurrent.futures.ThreadPoolExecutor(args.jobs)
    futures = [pool.submit(one, e, runs) for e, runs in todo]
    try:
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            results = future.result()
            parts = []
            for b, rec in results:
                summary[b.name][rec["status"]] += 1
                bad = rec.get("ok") is False
                if bad:
                    odd[b.name].append(rec["name"])
                parts.append(f"{b.name} {rec['status']}{' (!)' if bad else ''} {rec['sec']:.1f} s")
            print(f"[{i}/{len(todo)}] {results[0][1]['name']}: {', '.join(parts)}", flush=True)
    except (KeyboardInterrupt, Interrupted):
        stop.set()
        pool.shutdown(wait=False, cancel_futures=True)
        print("stopped; the same command goes on from here", file=sys.stderr)
        return 130
    pool.shutdown()
    for b in binaries:
        print(f"{b.name}: this run: " + (", ".join(f"{n} {s}" for s, n in sorted(summary[b.name].items()))
                                          or "nothing to do"))
        if odd[b.name]:
            print(f"  not what the gate wants (!): {', '.join(sorted(odd[b.name]))}")
    return 1 if any(s["census-error"] for s in summary.values()) else 0


# --- comparing ------------------------------------------------------------------

def relative(a, b, floor):
    """|a - b| over the larger of the two, 0 where both are below ``floor``."""
    big = max(abs(a), abs(b))
    return 0.0 if big <= floor else abs(a - b) / big


def differences(a, b, tol, floor):
    """[(relative difference, text)] of two fingerprints, largest first; a block or list only
    one of them has, or of another length, counts as a difference of 1."""
    out = []
    for key in sorted(set(a) | set(b)):
        if key not in a or key not in b:
            out.append((1.0, f"{key} only in {'A' if key in a else 'B'}"))
        elif key in ("eig", "buckle"):
            x, y = a[key], b[key]
            if len(x) != len(y):
                out.append((1.0, f"{key}: {len(x)} -> {len(y)} values"))
                continue
            # (a rigid-body mode's eigenvalue is round-off: judged against the largest one)
            low = max(floor, 1e-6 * max(map(abs, x + y), default=0.0))
            worst = max(((relative(u, v, low), k) for k, (u, v) in enumerate(zip(x, y))),
                        default=(0.0, 0))
            if worst[0] > tol:
                k = worst[1]
                out.append((worst[0], f"{key} {k + 1}: {x[k]:.6g} -> {y[k]:.6g} ({worst[0]:.1e})"))
        else:
            x, y = a[key], b[key]
            if x[0] != y[0]:
                out.append((1.0, f"{key}: {x[0]} -> {y[0]} rows"))
            # (x[3], y[3]: the root mean square, which sees what the largest value does not)
            for what, k in (("largest", 1), ("rms", 3), ("time", 2)):
                if len(x) > k and len(y) > k and x[k] is not None and y[k] is not None:
                    r = relative(x[k], y[k], floor)
                    if r > tol:
                        out.append((r, f"{key} {what} {x[k]:.6g} -> {y[k]:.6g} ({r:.1e})"))
    return sorted(out, key=lambda p: -p[0])


def compare(path_a, path_b, tol, floor, show=4, echo=print):
    """Print what changed from result file ``path_a`` to ``path_b``; 0 if nothing did."""
    a, b = records(path_a), records(path_b)
    for tag, path, recs in (("A", path_a, a), ("B", path_b, b)):
        versions = sorted({str(r.get("ccx") or "unknown") for r in recs.values()})
        echo(f"{tag}: {path}: {len(recs)} deck(s), ccx {', '.join(versions) or '-'}")
    converters = [{r.get("converter") for r in recs.values()} for recs in (a, b)]
    if converters[0] != converters[1] or any(len(c) > 1 for c in converters):
        echo("note: not all of these runs used one abq2ccx.py: a difference can be the converter's")
    both = sorted(set(a) & set(b))
    verdicts, results = [], []
    for name in both:
        x, y = a[name], b[name]
        ref = [r.get("ref", [None])[0] for r in (x, y)]
        if x["status"] != y["status"] or ref[0] != ref[1]:
            said = (y.get("errors") or [""])[0]
            line = f"{name}: {x['status']} -> {y['status']}"
            if ref[0] != ref[1]:
                line += f"; published answer {ref[0]} -> {ref[1]}"
            verdicts.append(line + (f"  [B: {said}]" if said else ""))
        if "fp" in x and "fp" in y:
            found = differences(x["fp"], y["fp"], tol, floor)
            if found:
                results.append((found[0][0], name, found))
        elif x["status"] == y["status"] == "solved":
            results.append((1.0, name, [(1.0, "a run has no result fingerprint")]))
    echo(f"\nVerdicts changed ({len(verdicts)}):")
    for line in verdicts:
        echo(f"  {line}")
    echo(f"\nResults differ by more than {tol:g} ({len(results)} deck(s)):")
    for _, name, found in sorted(results, key=lambda r: (-r[0], r[1])):
        more = f"; and {len(found) - show} more" if len(found) > show else ""
        echo(f"  {name}: {'; '.join(text for _, text in found[:show])}{more}")
    alone = {tag: sorted(set(one) - set(other)) for tag, one, other in (("A", a, b), ("B", b, a))}
    for tag, names in alone.items():
        if names:
            echo(f"\nOnly in {tag} ({len(names)}): {', '.join(names)}")
    times = [sum(r[n].get("sec", 0.0) for n in both) for r in (a, b)]
    echo(f"\n{len(both)} deck(s) in both: {len(verdicts)} verdict change(s), {len(results)} with "
         f"other results; ccx ran {times[0]:.0f} s in A, {times[1]:.0f} s in B.")
    return 1 if verdicts or results or alone["A"] or alone["B"] else 0


def positive(kind):
    def read(text):
        value = kind(text)
        if not 0 < value < math.inf:
            raise argparse.ArgumentTypeError(f"{text} is not a positive number")
        return value
    return read


def main(argv=None):
    ap = argparse.ArgumentParser(prog="corpus_census.py", description=__doc__.split("\n")[0],
                                 epilog="The script's head says what the result files hold.")
    ap.add_argument("--ccx", action="append", metavar="[NAME=]PATH",
                    help="a ccx binary to run, once for each (default: the corpus gate's)")
    ap.add_argument("--out", default="ccx-census", metavar="DIR",
                    help="folder of the result files (default: %(default)s)")
    ap.add_argument("--all", action="store_true", help="also the decks the gate does not gate")
    ap.add_argument("--only", action="append", metavar="NAME[,NAME...]",
                    help="only these decks (names or globs), gated or not")
    ap.add_argument("--jobs", type=positive(int), default=3, help="decks at once (default 3)")
    ap.add_argument("--timeout", type=positive(float), default=300.0,
                    help="seconds each ccx run gets (default 300)")
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"), help="compare two result files")
    ap.add_argument("--tol", type=positive(float), default=1e-4,
                    help="--compare: relative difference reported (default 1e-4)")
    ap.add_argument("--floor", type=positive(float), default=1e-12,
                    help="--compare: values below this count as equal (default 1e-12)")
    args = ap.parse_args(argv)
    A._tolerant_stdio()                 # ccx's error lines may hold what cp1252 cannot show
    if args.compare:
        for path in args.compare:
            if not os.path.isfile(path):
                ap.error(f"no result file {path}")
        return compare(args.compare[0], args.compare[1], args.tol, args.floor)
    return census(args, ap)


if __name__ == "__main__":
    sys.exit(main())
