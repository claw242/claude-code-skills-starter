#!/usr/bin/env python3
"""todo-sweeper: list TODO / FIXME / HACK / XXX markers with file and line. Read-only."""
import argparse, json, os, re, sys

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "target"}
MARK = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b(?:\(([A-Za-z0-9_.-]+)\))?[:\s]*(.*)")
MAX_BYTES = 1_000_000


def iter_files(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            path = os.path.join(base, name)
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    continue
            except OSError:
                continue
            yield path


def sweep(root):
    found = []
    for path in iter_files(root):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for no, line in enumerate(fh, 1):
                    m = MARK.search(line)
                    if m:
                        found.append({
                            "file": os.path.relpath(path, root).replace(os.sep, "/"),
                            "line": no,
                            "kind": m.group(1),
                            "text": m.group(3).strip()[:100],
                            "owner": m.group(2) or "",
                        })
        except (UnicodeDecodeError, OSError):
            continue
    return found


def render(found):
    out = ["# TODO sweep", ""]
    if not found:
        out.append("No markers found.")
        return "\n".join(out) + "\n"
    counts = {}
    for f in found:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    out.append("Totals: " + ", ".join("%s=%d" % (k, counts[k]) for k in sorted(counts)))
    no_owner = [f for f in found if not f["owner"]]
    out.append("Without an owner, e.g. TODO(name): %d of %d" % (len(no_owner), len(found)))
    out.append("")
    for f in sorted(found, key=lambda x: (x["kind"] != "FIXME", x["file"], x["line"])):
        out.append("- %s %s:%d %s%s" % (f["kind"], f["file"], f["line"], f["text"] or "(no text)",
                                        " [%s]" % f["owner"] if f["owner"] else ""))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    found = sweep(a.dir)
    sys.stdout.write(json.dumps(found, indent=1) + "\n" if a.json else render(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
