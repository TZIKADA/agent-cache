#!/usr/bin/env python3
"""Create the initial .agents/cache directory and empty .md placeholder layout."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from _common import (  # noqa: E402
    DEFAULT_CACHE_DIR,
    cache_path_for,
    collect_source_files,
    warn_if_legacy_cache,
)


def create_cache_layout(
    project_root: Path, cache_dir_name: str = DEFAULT_CACHE_DIR
) -> int:
    root = project_root.resolve()
    cache_root = (root / cache_dir_name).resolve()
    cache_root.mkdir(parents=True, exist_ok=True)

    created = 0
    for source_file in collect_source_files(root, cache_root):
        target_md = cache_path_for(root, cache_root, source_file)
        target_md.parent.mkdir(parents=True, exist_ok=True)
        if not target_md.exists():
            target_md.write_text("", encoding="utf-8")
            created += 1

    return created


def main() -> None:
    parser = argparse.ArgumentParser(
        description=f"Create the initial empty {DEFAULT_CACHE_DIR} layout for a project."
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

    project_root = Path(args.project_dir)
    warn_if_legacy_cache(project_root, args.cache_dir)
    count = create_cache_layout(project_root, args.cache_dir)
    print(f"Created {count} empty cache placeholder file(s) under {args.cache_dir}.")
    print("Next: fill each empty entry, then run check_cache.py (EMPTY lists what is left).")


if __name__ == "__main__":
    main()
