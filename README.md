# Claude Code skills starter (free)

Three small, tested skills for Claude Code. Each skill is a folder with a `SKILL.md` that Claude Code reads and a
Python 3 standard-library script that reads your repository and prints a report. Nothing is written, deleted or sent
anywhere: the results come from your files, not from the model's memory.

Created with AI assistance (cree avec l'aide de l'IA) by Loupe & Lettres. Independent; not affiliated with or
endorsed by Anthropic.

| Skill | What it does |
|---|---|
| todo-sweeper | lists TODO / FIXME / HACK markers with file, line, owner |
| branch-hygiene | merged and stale local branches, delete command printed, never run |
| large-file-guard | biggest blobs in git history and big files in the tree |

## Install

Copy the folders you want from `skills/` into `.claude/skills/` of your project (or `~/.claude/skills/` for all
projects). Then ask Claude Code, for example: "run the branch-hygiene skill".

## Try a script without Claude Code

```
python3 skills/todo-sweeper/scripts/todo_sweep.py --dir .
python3 skills/branch-hygiene/scripts/branch_report.py --dir .
python3 skills/large-file-guard/scripts/big_blobs.py --dir .
```

## Tests

```
python3 -B -m unittest discover -s tests
```

What is NOT tested: loading the skills inside a live Claude Code session, Windows paths, Python older than 3.9.

## Five more skills (paid, monthly)

The members pack adds these, and two new skills each month while the membership is open:

| Skill | What it does |
|---|---|
| env-var-audit | variables the code reads vs .env.example, both directions |
| import-cycle-finder | circular imports between Python modules (AST, nothing is run) |
| docs-drift-check | commands and paths quoted in README that no longer exist |
| license-header-check | source files without an SPDX line, LICENSE file present? |
| issue-to-plan | lints a written plan: goal, numbered steps, verification, out of scope |

Shop: https://loupeetlettres.gumroad.com/ (see also Agent Hook Starter: https://loupeetlettres.gumroad.com/l/agent-hook-starter).

## Licence

MIT, see `LICENSE`.
