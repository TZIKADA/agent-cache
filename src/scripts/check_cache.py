#!/usr/bin/env python3
"""Audit .agents/cache against the project tree for missing, empty, stale, orphaned, or raw-code entries.

Exit status: 0 if no issues were found, 1 if any issue was reported.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import DEFAULT_CACHE_DIR, cache_path_for, collect_source_files  # noqa: E402

RAW_CODE_MAX_FENCE_LINES = 15
RAW_CODE_MIN_LINE_LENGTH = 20
RAW_CODE_MIN_MATCHES = 5
RAW_CODE_MATCH_RATIO = 0.3


def looks_like_raw_code(entry_text: str, source_text: str) -> bool:
    """Heuristic: long fenced code blocks, or many entry lines copied verbatim from the source."""
    in_fence = False
    fence_lines = 0
    for line in entry_text.splitlines():
        if line.lstrip().startswith("```"):
            if in_fence and fence_lines > RAW_CODE_MAX_FENCE_LINES:
                return True
            in_fence = not in_fence
            fence_lines = 0
        elif in_fence:
            fence_lines += 1
    if in_fence and fence_lines > RAW_CODE_MAX_FENCE_LINES:
        return True

    source_lines = {
        line.strip()
        for line in source_text.splitlines()
        if len(line.strip()) >= RAW_CODE_MIN_LINE_LENGTH
    }
    entry_lines = [
        line.strip()
        for line in entry_text.splitlines()
        if len(line.strip()) >= RAW_CODE_MIN_LINE_LENGTH
    ]
    if not entry_lines:
        return False
    matches = sum(1 for line in entry_lines if line in source_lines)
    return (
        matches >= RAW_CODE_MIN_MATCHES
        and matches / len(entry_lines) >= RAW_CODE_MATCH_RATIO
    )


def audit_cache(
    project_root: Path, cache_dir_name: str = DEFAULT_CACHE_DIR
) -> dict[str, list[str]]:
    root = project_root.resolve()
    cache_root = (root / cache_dir_name).resolve()

    missing: list[str] = []
    empty: list[str] = []
    stale: list[str] = []
    orphans: list[str] = []
    raw_code: list[str] = []

    expected_cache_files: set[Path] = set()

    for source_file in collect_source_files(root, cache_root):
        rel_source = str(source_file.relative_to(root))
        target_md = cache_path_for(root, cache_root, source_file)
        expected_cache_files.add(target_md)

        if not target_md.exists():
            missing.append(rel_source)
            continue

        content = target_md.read_text(encoding="utf-8", errors="replace")
        if not content.strip():
            empty.append(str(target_md.relative_to(root)))
        else:
            source_text = source_file.read_text(encoding="utf-8", errors="ignore")
            if looks_like_raw_code(content, source_text):
                raw_code.append(str(target_md.relative_to(root)))

        if source_file.stat().st_mtime > target_md.stat().st_mtime:
            stale.append(rel_source)

    if cache_root.exists():
        for current_root, _, filenames in os.walk(cache_root):
            current_path = Path(current_root)
            for filename in sorted(filenames):
                candidate = current_path / filename
                if (
                    candidate.suffix.lower() == ".md"
                    and candidate not in expected_cache_files
                ):
                    orphans.append(str(candidate.relative_to(root)))

    return {
        "missing": missing,
        "empty": empty,
        "stale": stale,
        "orphans": orphans,
        "raw_code": raw_code,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            f"Check {DEFAULT_CACHE_DIR} coverage, empty placeholders, staleness, "
            "orphans, and raw code dumps."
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

    report = audit_cache(Path(args.project_dir), args.cache_dir)
    total = 0
    for category, items in report.items():
        total += len(items)
        print(f"{category.upper()} ({len(items)}):")
        for item in items:
            print(f"  - {item}")

    if total:
        print(f"Issues found: {total}")
        sys.exit(1)
    print("OK: cache is consistent with the project tree.")


if __name__ == "__main__":
    main()
