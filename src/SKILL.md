---
name: agent-cache
description: Maintains a .agents/cache directory of per-file .md reasoning notes so the AI can read project context faster and keep notes synced with code changes. Before reading any project files, run `python3 .agents/skills/agent-cache/scripts/find_cache.py .` from the project root. Use when working in any project codebase, or when asked to check, create, read, or update the agent reasoning cache.
---

# STEP 0: RUN THIS FIRST

Your first command in any project task MUST be, from the project root:

```sh
python3 .agents/skills/agent-cache/scripts/find_cache.py .
```

Run no `ls`, `find`, `cat`, or other command before it.

* Exit `0`: cache found. Go to "When `.agents/cache` exists".
* Exit `1`: no cache. Go to "When `.agents/cache` is missing". If the output contains a "legacy cache" warning, tell the user about it first.
* Any other result, including "No such file": STOP and tell the user to install the skill at `.agents/skills/agent-cache` in the project. Do not improvise.

<EXTREMELY-IMPORTANT>
Every script lives in `.agents/skills/agent-cache/scripts/`, relative to the PROJECT ROOT. Always run it by that full path from the project root. Never use a bare `scripts/` path, never shorten the path, and ignore any other skill path supplied by the harness.

Use ONLY these bundled scripts. Never write or run custom AI-authored scripts, one-liners, or loops to find, map, check, create, or prune cache entries. If a bundled script cannot do what is needed, STOP and tell the user.

Cache notes are written ONLY inside `.agents/cache/`. Never create or edit a note next to its source file (for example `src/app.py.md`) or anywhere outside `.agents/cache/`. Never build a note's path yourself: get it from `resolve_cache_path.py` and write to exactly that path.
</EXTREMELY-IMPORTANT>

## Scripts

All run from the project root as `python3 .agents/skills/agent-cache/scripts/<name>.py`.

| Script | Purpose | Example |
| --- | --- | --- |
| `find_cache.py` | Locate `.agents/cache` (exit `1` if absent). Always run first. | `python3 .agents/skills/agent-cache/scripts/find_cache.py .` |
| `resolve_cache_path.py` | Map a source path to its cache path (`--reverse` for the opposite). | `python3 .agents/skills/agent-cache/scripts/resolve_cache_path.py <path>` |
| `changed_since_cache.py` | List files that are uncached or newer than their entry. | `python3 .agents/skills/agent-cache/scripts/changed_since_cache.py .` |
| `check_cache.py` | Report MISSING, EMPTY, STALE, ORPHANS, RAW_CODE, and STRAY entries (notes written outside the cache). Exit `0` if clean, `1` if issues were found. | `python3 .agents/skills/agent-cache/scripts/check_cache.py .` |
| `init_cache.py` | Create the mirrored hierarchy with empty `.md` placeholders. | `python3 .agents/skills/agent-cache/scripts/init_cache.py .` |
| `prune_cache.py` | Remove orphaned entries and empty cache directories (`--dry-run` to preview). | `python3 .agents/skills/agent-cache/scripts/prune_cache.py .` |

## Red Flags

These thoughts mean STOP, you are rationalizing around the workflow:

| Thought | Reality |
| --- | --- |
| "I'll run `python3 scripts/find_cache.py .`" | Bare relative path, does not exist. Use `.agents/skills/agent-cache/scripts/`. |
| "I'll just `ls` to see if `.agents` exists" | Step 0 already answers this. Run it first. |
| "I'll write a quick script to map or check cache files" | Use the bundled scripts only. If they can't do it, tell the user. |
| "I'll read the source file directly first" | Read the matching cache `.md` entry first when a cache exists. |
| "I'll save the note next to the source file" | Notes live only under `.agents/cache/`. Run `resolve_cache_path.py <source>` and write to the path it prints. |
| "I'll update the cache later" | Update the entry whenever you modify a file. |
| "I'll copy the code into the cache file" | Store distilled reasoning, never source code. `check_cache.py` flags it as RAW_CODE. |

## When `.agents/cache` exists

* Before reading or writing any note, run `resolve_cache_path.py <source-path>` and use the path it prints. Never guess a note's path. When going from a note back to its source, use `--reverse`.
* Read the matching entry as initial context instead of re-reading raw source.
* Read the source file directly when the entry is missing, stale, or ambiguous, or when you need exact line-level edits or verification.
* During multi-file work or drift checks, run `changed_since_cache.py` and `check_cache.py` to find modified, missing, empty, stale, orphaned, or raw-code entries.
* After modifying a file, update its note at the path from `resolve_cache_path.py` (create the folders first if the file is new). After deletions or renames, run `prune_cache.py`.

## When `.agents/cache` is missing

* Tell the user the project has no `.agents/cache` and offer to generate one. Build it only if they agree or ask.
* Run `init_cache.py` on the project directory. It creates the mirrored hierarchy with empty `.md` placeholders and skips ignored directories, lockfiles, binary files, and build output.
* Fill each note concisely using the template below. Use the EMPTY list from `check_cache.py` as your to-do list.
* Run `check_cache.py` until it reports no issues: every included file has an entry, no placeholder is empty, and no entry is a raw code dump, and nothing is reported as STRAY.

## Cache Structure

* **Root:** `.agents/cache/` in the project. Add it to `.gitignore` to keep notes personal, or commit it to share.
* **Layout:** Mirrors the project's relative directory tree.
* **Naming:** `<rel-path>/<name>.<ext>` maps to `.agents/cache/<rel-path>/<name>.<ext>.md`. Files already ending in `.md` keep their name. Extensionless files become `<name>._noext.md`.
* **Per-file template:**
  * **Purpose & Role:** What the file does and why it exists.
  * **Key Interfaces & Exports:** Public functions, classes, types, routes, schemas, config keys.
  * **Dependencies & Data Flow:** Imports, files read, downstream callers, data flow.
  * **Invariants, Edge Cases & Risks:** Assumptions, failure modes, side effects, gotchas.

## Gotchas

* **No raw code:** Store distilled reasoning, not copies of source.
* **Scripts skip `.agents` automatically:** `.agents/cache` and `.agents/skills` are never indexed. Write notes only inside `.agents/cache`, never in a legacy `.agent/` directory.
* **One location only:** Every note lives at the path `resolve_cache_path.py` prints, inside `.agents/cache/`. A `.md` file beside a source file is a mistake: `check_cache.py` reports it as STRAY with the correct location. Move it there.
* **Staleness is mtime-based:** Saving an entry marks it fresh. Only update an entry after verifying it against the current source.
* **Verify before recording:** Only note behaviors, signatures, and dependencies confirmed from the files, and flag uncertain inferences.
* **Cache is a hint, not ground truth:** Verify against the real file when behavior looks stale or you are making precise edits.
