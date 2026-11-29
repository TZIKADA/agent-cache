#!/usr/bin/env python3
"""Locate the nearest .agents/cache directory starting from a target path.

Exit status: 0 if at least one cache was found (paths printed), 1 if none was found.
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
    DEFAULT_IGNORED_DIRS,
    warn_if_legacy_cache,
)


def find_cache_dir(
    start_path: Path, cache_dir_name: str = DEFAULT_CACHE_DIR
) -> list[Path]:
    start = start_path.resolve()
    base = start if start.is_dir() else start.parent

    # 1. Walk upward (starting at base itself) to find the nearest project-level cache.
    for ancestor in [base, *base.parents]:
        candidate = ancestor / cache_dir_name
        if candidate.is_dir():
            return [candidate]

    # 2. Search downward (useful when invoked from an outer workspace/monorepo root).
    matches: list[Path] = []
    cache_parts = Path(cache_dir_name).parts
    for current_root, dirnames, _ in os.walk(base, topdown=True):
        current_path = Path(current_root)
        candidate = current_path.joinpath(*cache_parts)
        if candidate.is_dir():
            matches.append(candidate)
        # Prune after the check so "<dir>/.agents/cache" is still found,
        # but we never descend into .agents, node_modules, and similar.
        dirnames[:] = [d for d in sorted(dirnames) if d not in DEFAULT_IGNORED_DIRS]

    return matches


def main() -> None:
    parser = argparse.ArgumentParser(
        description=f"Find existing {DEFAULT_CACHE_DIR} directories for a project."
    )
    parser.add_argument(
        "target_path",
        nargs="?",
        default=".",
        help="File or directory inside/near the project (default: current directory).",
    )
    parser.add_argument(
        "--cache-dir",
        default=DEFAULT_CACHE_DIR,
        help=f"Relative cache directory path to look for (default: {DEFAULT_CACHE_DIR}).",
    )
    args = parser.parse_args()

    target = Path(args.target_path)
    found = find_cache_dir(target, args.cache_dir)
    if not found:
        base = target.resolve()
        warn_if_legacy_cache(base if base.is_dir() else base.parent, args.cache_dir)
        raise SystemExit(1)

    for match in found:
        print(match)


if __name__ == "__main__":
    main()
