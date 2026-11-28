#!/usr/bin/env python3
"""Shared constants, path mapping, ignore rules, and project-tree helpers for agent-cache scripts."""

from __future__ import annotations

import os
import sys
from pathlib import Path

DEFAULT_CACHE_DIR = ".agents/cache"
LEGACY_CACHE_DIR = ".agent/cache"

DEFAULT_IGNORED_DIRS: set[str] = {
    ".git",
    ".hg",
    ".svn",
    ".agents",
    ".agent",
    ".idea",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".parcel-cache",
    ".cache",
    ".gradle",
    ".tox",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    "out",
    "target",
    "vendor",
    "coverage",
}

DEFAULT_IGNORED_FILES: set[str] = {
    ".DS_Store",
    "Thumbs.db",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lockb",
    "Cargo.lock",
    "poetry.lock",
    "uv.lock",
    "Pipfile.lock",
    "composer.lock",
    "Gemfile.lock",
    "go.sum",
}

DEFAULT_IGNORED_SUFFIXES: tuple[str, ...] = (
    ".pyc",
    ".pyo",
    ".pyd",
    ".so",
    ".dylib",
    ".dll",
    ".exe",
    ".bin",
    ".class",
    ".jar",
    ".wasm",
    ".o",
    ".a",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".webp",
    ".avif",
    ".ico",
    ".svg",
    ".pdf",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".mp3",
    ".mp4",
    ".mov",
    ".zip",
    ".tar",
    ".gz",
    ".7z",
    ".rar",
    ".sqlite",
    ".db",
    ".map",
    ".min.js",
    ".min.css",
)

BINARY_SNIFF_BYTES = 8192


def warn_if_legacy_cache(project_root: Path, cache_dir_name: str) -> None:
    """Warn on stderr when the old .agent/cache exists but the current default is in use."""
    if cache_dir_name != DEFAULT_CACHE_DIR:
        return
    legacy = project_root.resolve() / LEGACY_CACHE_DIR
    if legacy.is_dir():
        print(
            f"warning: legacy cache found at {legacy}. The current location is "
            f"{DEFAULT_CACHE_DIR}. Tell the user; they can move it with: "
            f"mv {LEGACY_CACHE_DIR} {DEFAULT_CACHE_DIR}",
            file=sys.stderr,
        )


def cache_path_for(project_root: Path, cache_root: Path, source_file: Path) -> Path:
    """Map a project source file to its cache .md path without colliding on extensionless files."""
    rel = source_file.relative_to(project_root)
    if rel.suffix.lower() == ".md":
        mapped_rel = rel
    elif rel.suffix == "":
        mapped_rel = Path(f"{rel}._noext.md")
    else:
        mapped_rel = Path(f"{rel}.md")
    return cache_root / mapped_rel


def resolve_source_from_cache(
    project_root: Path, cache_root: Path, cache_file: Path
) -> Path:
    """Map a cache .md path back to its corresponding project source file path."""
    root = project_root.resolve()
    rel_cache = cache_file.resolve().relative_to(cache_root.resolve())
    rel_str = rel_cache.as_posix()

    if rel_str.endswith("._noext.md"):
        return root / rel_str[: -len("._noext.md")]

    if rel_str.endswith(".md"):
        stripped = rel_str[: -len(".md")]
        # Only cache entries for files WITH an extension get ".md" appended.
        # A stripped name without an extension means the source itself is a .md file.
        if Path(stripped).suffix != "" and (root / stripped).exists():
            return root / stripped

    return root / rel_cache


def is_binary_file(path: Path) -> bool:
    """Treat unreadable files and files containing NUL bytes as binary."""
    try:
        with path.open("rb") as handle:
            return b"\0" in handle.read(BINARY_SNIFF_BYTES)
    except OSError:
        return True


def should_ignore_file(path: Path) -> bool:
    if path.name in DEFAULT_IGNORED_FILES:
        return True
    if path.name.lower().endswith(DEFAULT_IGNORED_SUFFIXES):
        return True
    return is_binary_file(path)


def should_ignore_dir(dir_path: Path, cache_root: Path) -> bool:
    if dir_path.name in DEFAULT_IGNORED_DIRS or dir_path.name.endswith(".egg-info"):
        return True
    resolved = dir_path.resolve()
    return resolved == cache_root or cache_root in resolved.parents


def collect_source_files(project_root: Path, cache_root: Path) -> list[Path]:
    """Walk project_root and return eligible source files, excluding cache_root and ignored items.

    This function has no side effects: it never creates the cache directory.
    """
    root = project_root.resolve()
    c_root = cache_root.resolve()

    candidates: list[Path] = []
    for current_root, dirnames, filenames in os.walk(root, topdown=True):
        current_path = Path(current_root)
        dirnames[:] = [
            d for d in sorted(dirnames) if not should_ignore_dir(current_path / d, c_root)
        ]

        for filename in sorted(filenames):
            source_file = current_path / filename
            if source_file.is_symlink():
                continue
            if source_file == c_root or c_root in source_file.parents:
                continue
            if should_ignore_file(source_file):
                continue
            candidates.append(source_file)

    return candidates
