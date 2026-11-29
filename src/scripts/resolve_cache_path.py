#!/usr/bin/env python3
"""Resolve between a project source file path and its .agents/cache .md path."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from _common import (
    DEFAULT_CACHE_DIR,
    cache_path_for,
    resolve_source_from_cache,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Resolve a source path to its cache .md path or a cache path to its source path."
    )
    parser.add_argument(
        "target", help=f"Source file path or {DEFAULT_CACHE_DIR} .md file path."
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
        "--reverse",
        action="store_true",
        help="Resolve from a cache .md path back to the source file path.",
    )
    args = parser.parse_args()

    project_root = Path(args.project_dir).resolve()
    cache_root = (project_root / args.cache_dir).resolve()
    target_path = Path(args.target)
    if not target_path.is_absolute():
        target_path = (project_root / target_path).resolve()

    try:
        if args.reverse:
            resolved = resolve_source_from_cache(project_root, cache_root, target_path)
        else:
            resolved = cache_path_for(project_root, cache_root, target_path)
    except ValueError:
        where = (
            f"the cache directory {cache_root}"
            if args.reverse
            else f"the project {project_root}"
        )
        parser.error(f"{target_path} is not inside {where}")

    print(resolved)


if __name__ == "__main__":
    main()
