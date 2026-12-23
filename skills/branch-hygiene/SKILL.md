---
name: branch-hygiene
description: Report local git branches that are merged, stale or without upstream, and print the delete command without running it. Use when the branch list is long or before opening a pull request. Rapporte les branches locales fusionnees ou perimees.
---

# branch-hygiene

Report local git branches that are merged, stale or without upstream, and print the delete command without running it.

## Usage
`python3 scripts/branch_report.py --dir <repo> [--base main] [--stale-days 30] [--json]`

## Steps
1. Run `python3 <this skill folder>/scripts/branch_report.py --dir .`.
2. Check the base branch on the first line; pass `--base` if it is wrong.
3. For each branch flagged merged, confirm with the user, then show the printed `git branch -d` command. Do not run it unless the user says so.
4. Branches flagged stale and not merged may hold unfinished work: list them, never delete them.

## Example input
```
A repository with three local branches: `main`, `feature-done` (merged into main, no upstream) and
`old-idea` (one commit dated 2020, never merged).

    python3 scripts/branch_report.py --dir <repo>
```

## Example output
```
# Branch report

Base: main | stale after 30 days

  feature-done            0d  merged,no-upstream         feature done
* main                    0d  base                       remove big file
  old-idea             2501d  stale,no-upstream          old idea

Merged and safe to delete after you check them: feature-done
Command (run it yourself): git branch -d feature-done

(The ages in days depend on the day you run it.)
```

## En francais
Lance `scripts/branch_report.py`. Les branches fusionnees peuvent etre supprimees apres accord de l'utilisateur (commande affichee, jamais lancee). Les branches perimees non fusionnees ne se suppriment jamais seules.

## Made by

Made with AI assistance (cree avec l'aide de l'IA) by Loupe & Lettres. Independent; not affiliated with or endorsed by Anthropic. Python 3 standard library only, no network, no telemetry, nothing is written or deleted.
