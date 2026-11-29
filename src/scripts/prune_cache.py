#!/usr/bin/env python3
"""Remove orphaned .md files and empty directories under .agents/cache."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from _common import (
    DEFAULT_CACHE_DIR,
    cache_path_for,
    collect_source_files,
)


def prune_cache(
    project_root: Path,
    cache_dir_name: str = DEFAULT_CACHE_DIR,
    dry_run: bool = False,
) -> tuple[list[str], list[str]]:
    root = project_root.resolve()
    cache_root = (root / cache_dir_name).resolve()

    if not cache_root.exists():
        return [], []

    expected_cache_files: set[Path] = {
        cache_path_for(root, cache_root, src)
        for src in collect_source_files(root, cache_root)
    }

    removed_files: list[Path] = []
    removed_dirs: list[Path] = []
    gone: set[Path] = set()  # Paths removed (or that would be removed in a dry run).

    # Bottom-up, so children are handled before their parent directories.
    for current_root, _, filenames in os.walk(cache_root, topdown=False):
        current_path = Path(current_root)

        for filename in sorted(filenames):
            candidate = current_path / filename
            # Only orphaned .md entries are removed; other files (e.g. .gitkeep) are left alone.
            if (
                candidate.suffix.lower() == ".md"
                and candidate not in expected_cache_files
            ):
                removed_files.append(candidate)
                gone.add(candidate)
                if not dry_run:
                    candidate.unlink()

        if current_path == cache_root:
            continue

        try:
            remaining = [child for child in current_path.iterdir() if child not in gone]
            if not remaining:
                removed_dirs.append(current_path)
                gone.add(current_path)
                if not dry_run:
                    current_path.rmdir()
        except OSError:
            pass

    return (
        [str(p.relative_to(root)) for p in removed_files],
        [str(p.relative_to(root)) for p in removed_dirs],
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            f"Remove orphaned cache .md files and empty directories under {DEFAULT_CACHE_DIR}."
        )
    )
    parser.add_argument(
        "project_dir",
        nargs="?",
        default=".",
        help="Target project directory (default: current directory).",
    )
    parser.add_argument(
        "--cache-dir",
        default=DEFAULT_CACHE_DIR,
        help=f"Relative cache directory path inside the project (default: {DEFAULT_CACHE_DIR}).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List orphaned files and empty directories without deleting them.",
    )
    args = parser.parse_args()

    files, dirs = prune_cache(
        Path(args.project_dir), args.cache_dir, dry_run=args.dry_run
    )
    action = "Would remove" if args.dry_run else "Removed"
    print(f"{action} {len(files)} orphaned file(s) and {len(dirs)} empty dir(s).")
    for f in files:
        print(f"  file: {f}")
    for d in dirs:
        print(f"  dir:  {d}")


if __name__ == "__main__":
    main()
