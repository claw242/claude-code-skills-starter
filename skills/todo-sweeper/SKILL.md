---
name: todo-sweeper
description: Collect every TODO, FIXME, HACK and XXX marker in a repository with file, line and owner, then rank them. Use when the user asks what is left to do, before a release, or when cleaning up. Liste les marqueurs TODO/FIXME du depot avec fichier et ligne.
---

# todo-sweeper

Collect every TODO, FIXME, HACK and XXX marker in a repository with file, line and owner, then rank them.

## Usage
`python3 scripts/todo_sweep.py --dir <project folder> [--json]`

## Steps
1. Run `python3 <this skill folder>/scripts/todo_sweep.py --dir .` (add `--json` for data).
2. Read the totals line first, then the FIXME lines: they are listed before the others.
3. Group the result for the user in three short lists: blocks a release, can wait, belongs in an issue tracker.
4. Never edit or delete a marker yourself unless the user asks; the report is the deliverable.

## Example input
```
src/app.py
    # TODO(ana): handle empty input
    # FIXME: writes are not atomic
src/util.js
    // HACK: remove once the API returns ISO dates
    // TODO write tests
```

## Example output
```
# TODO sweep

Totals: FIXME=1, HACK=1, TODO=2
Without an owner, e.g. TODO(name): 3 of 4

- FIXME src/app.py:6 writes are not atomic
- TODO src/app.py:2 handle empty input [ana]
- HACK src/util.js:1 remove once the API returns ISO dates
- TODO src/util.js:3 write tests
```

## En francais
Lance `scripts/todo_sweep.py`, lis d'abord les FIXME, puis classe les marqueurs : bloque la sortie, peut attendre, a mettre dans un ticket. Ne supprime rien sans demande.

## Made by

Made with AI assistance (cree avec l'aide de l'IA) by Loupe & Lettres. Independent; not affiliated with or endorsed by Anthropic. Python 3 standard library only, no network, no telemetry, nothing is written or deleted.
