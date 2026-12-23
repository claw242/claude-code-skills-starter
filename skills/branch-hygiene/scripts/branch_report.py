#!/usr/bin/env python3
"""branch-hygiene: report local branches that are merged, stale or without upstream. Read-only (never deletes)."""
import argparse, json, subprocess, sys, time


def git(args, cwd):
    p = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip().splitlines()[0] if p.stderr.strip() else "git failed")
    return p.stdout


def current_branch(cwd):
    return git(["rev-parse", "--abbrev-ref", "HEAD"], cwd).strip()


def base_branch(cwd, wanted):
    if wanted:
        return wanted
    names = git(["for-each-ref", "--format=%(refname:short)", "refs/heads"], cwd).split()
    for cand in ("main", "master", "trunk", "develop"):
        if cand in names:
            return cand
    return current_branch(cwd)


def report(cwd, base=None, stale_days=30, now=None):
    now = now or time.time()
    base = base_branch(cwd, base)
    merged = set(git(["branch", "--merged", base, "--format=%(refname:short)"], cwd).split())
    cur = current_branch(cwd)
    rows = []
    fmt = "%(refname:short)|%(committerdate:unix)|%(upstream:short)|%(subject)"
    for line in git(["for-each-ref", "--format=" + fmt, "refs/heads"], cwd).splitlines():
        name, ts, upstream, subject = (line.split("|", 3) + ["", "", "", ""])[:4]
        age = int((now - int(ts)) // 86400) if ts else 0
        status = []
        if name == base:
            status.append("base")
        elif name in merged:
            status.append("merged")
        if name != base and age >= stale_days and "merged" not in status:
            status.append("stale")
        if not upstream and name != base:
            status.append("no-upstream")
        rows.append({"branch": name, "age_days": age, "status": status, "current": name == cur,
                     "subject": subject[:70]})
    return {"base": base, "stale_days": stale_days, "branches": rows}


def render(rep):
    out = ["# Branch report", "", "Base: %s | stale after %d days" % (rep["base"], rep["stale_days"]), ""]
    for r in rep["branches"]:
        flag = "*" if r["current"] else " "
        out.append("%s %-20s %4dd  %-26s %s" % (flag, r["branch"], r["age_days"], ",".join(r["status"]) or "-", r["subject"]))
    cand = [r["branch"] for r in rep["branches"] if "merged" in r["status"] and not r["current"]]
    out.append("")
    if cand:
        out.append("Merged and safe to delete after you check them: " + ", ".join(cand))
        out.append("Command (run it yourself): git branch -d " + " ".join(cand))
    else:
        out.append("No merged branch to delete.")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--base")
    ap.add_argument("--stale-days", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        rep = report(a.dir, a.base, a.stale_days)
    except (RuntimeError, OSError) as e:
        sys.stderr.write("branch-hygiene: not a git repository or git error: %s\n" % e)
        return 2
    sys.stdout.write(json.dumps(rep, indent=1) + "\n" if a.json else render(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
