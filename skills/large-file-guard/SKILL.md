---
name: large-file-guard
description: Find the biggest blobs in git history and the big files in the working tree, so a large file is caught before it is pushed. Use when a repository feels heavy or before adding binary assets. Trouve les gros fichiers de l'historique git.
---

# large-file-guard

Find the biggest blobs in git history and the big files in the working tree, so a large file is caught before it is pushed.

## Usage
`python3 scripts/big_blobs.py --dir <repo> [--limit 5] [--min-kb 100] [--json]`

## Steps
1. Run `python3 <this skill folder>/scripts/big_blobs.py --dir .`.
2. A file listed in history but missing from the working tree was deleted but still weighs on the repository.
3. Suggest `.gitignore` entries or Git LFS for assets; explain that rewriting history is the user's decision.
4. Do not run any history rewrite command.

## Example input
```
A repository where a 300 KB file `big.dat` was committed and then removed in the next commit.

    python3 scripts/big_blobs.py --dir <repo> --limit 5 --min-kb 100
```

## Example output
```
# Large files

## Biggest blobs in history (top 5)
- 293.0 KB  big.dat
- 2 B  a.txt
- 2 B  b.txt
- 2 B  c.txt

## Working tree files of 100 KB or more
- none

Advice: a big file that is already in history stays in the repository size even after you delete it;
rewriting history is your decision and is never done by this skill.
```

## En francais
Lance `scripts/big_blobs.py`. Un gros fichier present dans l'historique mais absent du dossier pese toujours. Propose .gitignore ou Git LFS ; ne reecris jamais l'historique sans decision de l'utilisateur.

## Made by

Made with AI assistance (cree avec l'aide de l'IA) by Loupe & Lettres. Independent; not affiliated with or endorsed by Anthropic. Python 3 standard library only, no network, no telemetry, nothing is written or deleted.
