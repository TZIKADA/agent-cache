#!/usr/bin/env python3
"""Find project files changed relative to cache entries using file mtimes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from _common import (
    DEFAULT_CACHE_DIR,
    cache_path_for,
    collect_source_files,
)


def changed_since_cache(
    project_root: Path,
    cache_dir_name: str = DEFAULT_CACHE_DIR,
) -> list[tuple[str, str, str]]:
    root = project_root.resolve()
    cache_root = (root / cache_dir_name).resolve()

    results: list[tuple[str, str, str]] = []
    for source_file in collect_source_files(root, cache_root):
        cache_file = cache_path_for(root, cache_root, source_file)
        rel_src = str(source_file.relative_to(root))
        rel_cache = str(cache_file.relative_to(root))

        if not cache_file.exists():
            results.append(("uncached", rel_src, rel_cache))
        elif source_file.stat().st_mtime > cache_file.stat().st_mtime:
            results.append(("newer-than-cache", rel_src, rel_cache))

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            f"List project files uncached or newer than their {DEFAULT_CACHE_DIR} .md entries."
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
    args = parser.parse_args()

    entries = changed_since_cache(Path(args.project_dir), args.cache_dir)
    for status, rel_src, rel_cache in entries:
        print(f"[{status}] {rel_src} -> {rel_cache}")
    if not entries:
        print("No changes: every cache entry is up to date.")


if __name__ == "__main__":
    main()
