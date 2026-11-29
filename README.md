# agent-cache

An agent skill that gives your AI coding agent a persistent, per-file memory of your project.

It maintains a `.agents/cache/` directory that mirrors your source tree. Each source file gets a short `.md` note describing its purpose, interfaces, dependencies, and risks. The agent reads these notes first instead of re-reading raw source on every task, and keeps them in sync as the code changes.

## Features

- **Faster context:** the agent starts from distilled notes rather than raw files.
- **Mirrored layout:** `src/app.py` is cached at `.agents/cache/src/app.py.md`.
- **Drift detection:** finds files that are uncached, newer than their note, empty, orphaned, or filled with pasted code.
- **Safe by design:** the skill relies on bundled scripts, and the scripts skip binaries, lockfiles, build output, and `.agents` itself.
- **No dependencies:** pure Python standard library.

## Requirements

- Python 3.8 or newer, available as `python3`
- An agent harness that supports skills in `.agents/skills/`

## Installation



## How it works

On every task, the agent's first command is:

```sh
python3 .agents/skills/agent-cache/scripts/find_cache.py .
```

| Exit code | Meaning | What the agent does |
| --- | --- | --- |
| `0` | Cache found | Reads notes through `read_cache.py` before opening source files, and updates them after edits |
| `1` | No cache | Offers to generate one, and builds it only if you agree |
| other | Skill not installed or broken | Stops and tells you |

## Scripts

All scripts live in `scripts/` and run from the project root.

| Script | Purpose |
| --- | --- |
| `find_cache.py` | Locate `.agents/cache` (exit `1` if absent) |
| `read_cache.py` | Print the note for each source file or directory, with its path and status (FRESH, STALE, EMPTY, MISSING). The single way agents read notes and find where to write them |
| `resolve_cache_path.py` | Map a source path to its cache path (`--reverse` for the opposite) |
| `changed_since_cache.py` | List files that are uncached or newer than their note |
| `check_cache.py` | Report missing, empty, stale, orphaned, and raw-code entries. Exits `1` if issues are found |
| `init_cache.py` | Create the mirrored hierarchy with empty `.md` placeholders |
| `prune_cache.py` | Remove orphaned notes and empty directories (`--dry-run` to preview) |

Every script accepts `--cache-dir` to override the default `.agents/cache` location.

## Cache format

Path mapping:

| Source file | Cache note |
| --- | --- |
| `src/app.py` | `.agents/cache/src/app.py.md` |
| `docs/guide.md` | `.agents/cache/docs/guide.md` |
| `Makefile` | `.agents/cache/Makefile._noext.md` |

Each note uses this template:

- **Purpose & Role:** what the file does and why it exists
- **Key Interfaces & Exports:** public functions, classes, types, routes, schemas, config keys
- **Dependencies & Data Flow:** imports, files read, downstream callers, data flow
- **Invariants, Edge Cases & Risks:** assumptions, failure modes, side effects, gotchas

Notes should contain distilled reasoning, never copies of source code. `check_cache.py` flags entries that look like raw code dumps.

## What is ignored

The scripts skip version control and tool directories (`.git`, `.agents`, `.agent`, `.idea`), dependency and build directories (`node_modules`, `.venv`, `dist`, `build`, `target`, `vendor`, and similar), lockfiles, common binary and media extensions, minified files, and any file containing NUL bytes. Symlinked files are skipped.

## Git

Add `.agents/cache` to `.gitignore` if you want the notes to stay local and personal, or commit it to share the notes with your team. If it annoys you, add `__pycache__/` to `.gitignore` as well.

## Limitations

- Staleness is based on file modification times, so saving a note marks it fresh even if its content is outdated.
- A source file `foo.py.md` and a source file `foo.py` would both map to the note `foo.py.md`.
- `find_cache.py` walks upward through parent directories, so a stray `.agents/cache` above your project would be picked up.
- The raw-code check is a heuristic and can miss or misflag unusual notes.
