#!/usr/bin/env python3
"""Pin the corpus manifest's deck URLs to the commits that hold the decks.

    python tools/pin_corpus_urls.py [--only NAME[,NAME...]] [--limit N] [--history N] [--write]

For each deck URL on raw.githubusercontent.com or media.githubusercontent.com (Git LFS) that
names a branch (or HEAD), GitHub is asked (``gh api``, read only; the GitHub CLI signed in) for
the commits of that branch which changed the file, newest first, until one holds the deck in
corpus/files: by git's blob id, or for an LFS file by the sha256 its pointer names.  Without
--write this only reports; --write puts those commit URLs into corpus/manifest.py.  A deck
that no commit holds is left as it is: its local copy was re-encoded when fetched
(docs/testing.md), or the source rewrote its history.  Two or three requests a deck.
"""
import argparse
import ast
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "corpus", "manifest.py")
FILES = os.path.join(ROOT, "corpus", "files")
_COMMIT = re.compile(r"[0-9a-f]{40}")


def gh(endpoint):
    """The JSON GitHub answers a read-only ``gh api`` request with."""
    p = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    if p.returncode:
        raise RuntimeError((p.stderr.strip().splitlines() or [f"gh exit {p.returncode}"])[-1])
    return json.loads(p.stdout)


def blob_id(data):
    """git's id of a file holding ``data``."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def split_url(url):
    """(is Git LFS, "owner/repository", ref, path as in the URL) of a GitHub file URL, or
    None for any other URL."""
    u = urllib.parse.urlsplit(url)
    parts = u.path.split("/")[1:]
    if u.netloc == "media.githubusercontent.com" and parts[:1] == ["media"]:
        parts, lfs = parts[1:], True
    elif u.netloc == "raw.githubusercontent.com":
        lfs = False
    else:
        return None
    if len(parts) > 4 and parts[2] == "refs" and parts[3] in ("heads", "tags"):
        del parts[2:4]
    if len(parts) < 4 or u.query or u.fragment:
        return None
    return lfs, f"{parts[0]}/{parts[1]}", parts[2], "/".join(parts[3:])


def pinned_url(url, commit):
    """``url`` with its ref replaced by ``commit``."""
    lfs, repo, ref, path = split_url(url)
    host = "https://media.githubusercontent.com/media" if lfs else "https://raw.githubusercontent.com"
    return f"{host}/{repo}/{commit}/{path}"


def resolve(url, data, history=10, api=gh):
    """(a status, the commit URL or None) for a deck at ``url`` whose local bytes are
    ``data``."""
    found = split_url(url)
    if not found:
        return "not on GitHub", None
    lfs, repo, ref, path = found
    if _COMMIT.fullmatch(ref):
        return "already pinned", None
    where = urllib.parse.quote(urllib.parse.unquote(path))
    commits = api(f"repos/{repo}/commits?sha={urllib.parse.quote(ref)}&path={where}"
                  f"&per_page={history}")
    for k, entry in enumerate(commits):
        file = api(f"repos/{repo}/contents/{where}?ref={entry['sha']}")
        if lfs:
            pointer = base64.b64decode(file.get("content", "")).decode("ascii", "replace")
            same = f"oid sha256:{hashlib.sha256(data).hexdigest()}" in pointer
        else:
            same = file.get("sha") == blob_id(data)
        if same:
            return ("pinned" if k == 0 else f"pinned ({k} commits back)",
                    pinned_url(url, entry["sha"]))
    return f"no match in {len(commits)} commit(s)", None


def manifest_urls(source):
    """{deck name: (its url, the url literal's (line, column, end line, end column))} of the
    manifest's CORPUS in ``source``."""
    tree = ast.parse(source)
    corpus = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                  and any(getattr(t, "id", "") == "CORPUS" for t in n.targets))
    found = {}
    for call in corpus.elts:
        kw = {k.arg: k.value for k in call.keywords}
        v = kw["url"]
        found[kw["name"].value] = (ast.literal_eval(v),
                                   (v.lineno, v.col_offset, v.end_lineno, v.end_col_offset))
    return found


def rewrite(source, new):
    """``source`` (the manifest, as bytes) with the url literal of each deck in ``new``
    ({name: url}) replaced."""
    places = manifest_urls(source)
    lines = source.split(b"\n")
    for name in sorted(new, key=lambda n: places[n][1], reverse=True):
        line, col, end_line, end_col = places[name][1]
        text = b"'" + new[name].encode() + b"'"
        lines[line - 1:end_line] = [lines[line - 1][:col] + text + lines[end_line - 1][end_col:]]
    return b"\n".join(lines)


def main(argv=None, api=gh):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", metavar="NAME[,NAME...]", help="only these decks")
    ap.add_argument("--limit", type=int, metavar="N", help="stop after N decks to resolve")
    ap.add_argument("--history", type=int, default=10, metavar="N",
                    help="commits of a file to look through (default 10, at most 100)")
    ap.add_argument("--write", action="store_true", help="rewrite corpus/manifest.py")
    args = ap.parse_args(argv)
    with open(MANIFEST, "rb") as fh:
        source = fh.read()
    urls = manifest_urls(source)
    names = list(urls)
    if args.only:
        names = [n.strip() for n in args.only.split(",") if n.strip()]
        unknown = [n for n in names if n not in urls]
        if unknown:
            ap.error(f"not in the manifest: {', '.join(unknown)}")
    new, failed, done = {}, 0, 0
    for name in names:
        if args.limit is not None and done >= args.limit:
            break
        url = urls[name][0]
        try:
            with open(os.path.join(FILES, name + ".inp"), "rb") as fh:
                data = fh.read()
            status, pin = resolve(url, data, args.history, api)
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
            status, pin = f"error: {exc}", None
            failed += 1
        done += status not in ("not on GitHub", "already pinned")
        if pin:
            new[name] = pin
        print(f"{name:40s} {status}" + (f"\n    {pin}" if pin else ""), flush=True)
    if args.write and new:
        with open(MANIFEST, "wb") as fh:
            fh.write(rewrite(source, new))
    print(f"\n{len(new)} of {done} URL(s) resolved to a commit"
          + (", written to corpus/manifest.py" if args.write and new else "")
          + ("" if args.write else " (nothing written: --write)") + f"; {failed} error(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
