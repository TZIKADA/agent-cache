#!/usr/bin/env python3
"""Print the cache notes for source files (or directories), with each note's path and freshness.

This is the single entry point for READING notes and for LOCATING the path to write them.
Agents should not browse .agents/cache directly.

Exit status: 0 on success, 2 if any target was invalid (outside the project, or inside the cache).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from _common import (  # noqa: E402
    DEFAULT_CACHE_DIR,
    cache_path_for,
    collect_source_files,
    should_ignore_file,
)

ACTIONS = {
    "MISSING": "no note yet. Read the source file, then write the note at the path above.",
    "EMPTY": "empty placeholder. Read the source file, then fill the note at the path above.",
    "STALE": "source changed after the note. Verify against the source; update the note at the path above if outdated.",
    "NO_SOURCE": "the source file does not exist. If it was deleted or renamed, run prune_cache.py. If it is new, create the source first.",
}


def note_status(source: Path, note: Path) -> tuple[str, str]:
    """Return (status, note_text). Status is MISSING, EMPTY, STALE, FRESH, or NO_SOURCE."""
    text = note.read_text(encoding="utf-8", errors="replace") if note.exists() else ""
    if not source.exists():
        return "NO_SOURCE", text
    if not note.exists():
        return "MISSING", ""
    if not text.strip():
        return "EMPTY", ""
    if source.stat().st_mtime > note.stat().st_mtime:
        return "STALE", text
    return "FRESH", text


def print_entry(root: Path, cache_root: Path, source: Path, status_only: bool) -> None:
    note = cache_path_for(root, cache_root, source)
    rel_source = source.relative_to(root)
    rel_note = note.relative_to(root)
    status, text = note_status(source, note)

    print(f"=== {rel_source} [{status}] ===")
    print(f"note: {rel_note}")
    if status in ACTIONS:
        print(f"action: {ACTIONS[status]}")
    if text.strip() and not status_only:
        print()
        print(text.rstrip())
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Print the cache note (with its path and freshness) for each source file or directory."
    )
    parser.add_argument(
        "targets",
        nargs="+",
        help="Source files or directories, relative to the project directory.",
    )
    parser.add_argument(
        "--project-dir",
        default=".",
        help="Target project directory (default: current directory).",
    )
    parser.add_argument(
        "--cache-dir",
        default=DEFAULT_CACHE_DIR,
        help=f"Relative cache directory path inside the project (default: {DEFAULT_CACHE_DIR}).",
    )
    parser.add_argument(
        "--status-only",
        action="store_true",
        help="Print only the status and note path, not the note contents.",
    )
    args = parser.parse_args()

    root = Path(args.project_dir).resolve()
    cache_root = (root / args.cache_dir).resolve()
    errors = 0
    seen: set[Path] = set()

    for raw in args.targets:
        target = Path(os.path.normpath(root / raw))
        try:
            target.relative_to(root)
        except ValueError:
            print(f"error: {raw} is not inside the project {root}", file=sys.stderr)
            errors += 1
            continue
        if target == cache_root or cache_root in target.resolve().parents:
            print(
                f"error: {raw} is inside the cache. Pass the SOURCE file path; "
                "its note and note path are printed for you.",
                file=sys.stderr,
            )
            errors += 1
            continue

        if target.is_dir():
            sources = collect_source_files(target, cache_root)
        elif target.exists() and should_ignore_file(target):
            print(f"=== {target.relative_to(root)} [IGNORED] ===")
            print(
                "action: this file type is not cached (binary, lockfile, or generated)."
            )
            print()
            continue
        else:
            sources = [target]

        for source in sources:
            if source in seen:
                continue
            seen.add(source)
            print_entry(root, cache_root, source, args.status_only)

    if errors:
        sys.exit(2)


if __name__ == "__main__":
    main()
