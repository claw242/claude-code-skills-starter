#!/usr/bin/env python3
"""large-file-guard: list the biggest files in git history and in the working tree. Read-only."""
import argparse, json, os, subprocess, sys


def git(args, cwd):
    p = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip().splitlines()[0] if p.stderr.strip() else "git failed")
    return p.stdout


def history_blobs(cwd, limit):
    objs = git(["rev-list", "--objects", "--all"], cwd).splitlines()
    names = {}
    for line in objs:
        sha, _, path = line.partition(" ")
        if path:
            names[sha] = path
    if not names:
        return []
    p = subprocess.run(["git", "cat-file", "--batch-check=%(objecttype) %(objectname) %(objectsize)"],
                       cwd=cwd, input="\n".join(names) + "\n", capture_output=True, text=True)
    rows = []
    for line in p.stdout.splitlines():
        kind, sha, size = line.split()
        if kind == "blob":
            rows.append({"path": names[sha], "bytes": int(size)})
    rows.sort(key=lambda r: (-r["bytes"], r["path"]))
    return rows[:limit]


def tree_files(cwd, min_bytes):
    rows = []
    for base, dirs, files in os.walk(cwd):
        dirs[:] = [d for d in dirs if d != ".git"]
        for n in files:
            path = os.path.join(base, n)
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if size >= min_bytes:
                rows.append({"path": os.path.relpath(path, cwd).replace(os.sep, "/"), "bytes": size})
    rows.sort(key=lambda r: (-r["bytes"], r["path"]))
    return rows


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%d %s" % (n, unit) if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--min-kb", type=int, default=100, help="size threshold for the working tree")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        hist = history_blobs(a.dir, a.limit)
    except (RuntimeError, OSError) as e:
        sys.stderr.write("large-file-guard: not a git repository or git error: %s\n" % e)
        return 2
    tree = tree_files(a.dir, a.min_kb * 1024)
    if a.json:
        sys.stdout.write(json.dumps({"history": hist, "tree": tree}, indent=1) + "\n")
        return 0
    print("# Large files")
    print("")
    print("## Biggest blobs in history (top %d)" % a.limit)
    for r in hist:
        print("- %s  %s" % (human(r["bytes"]), r["path"]))
    if not hist:
        print("- none")
    print("")
    print("## Working tree files of %d KB or more" % a.min_kb)
    for r in tree:
        print("- %s  %s" % (human(r["bytes"]), r["path"]))
    if not tree:
        print("- none")
    print("")
    print("Advice: a big file that is already in history stays in the repository size even after you delete it;")
    print("rewriting history is your decision and is never done by this skill.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
