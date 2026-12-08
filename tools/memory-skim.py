#!/usr/bin/env python3
"""Manifest skim, part of Cora's Core: check that each grep key in a
manifest file occurs exactly once across the .md files in a directory.

Usage:
    python3 memory-skim.py MANIFEST_FILE DIRECTORY

Exit codes: 0 clean, 1 missing or duplicated keys, 2 usage error.
Standard library only.
"""

import sys
from pathlib import Path


def load_keys(manifest_path):
    keys = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            keys.append(line)
    return keys


def count_keys(directory, keys):
    counts = {key: 0 for key in keys}
    for md_file in sorted(directory.rglob("*.md")):
        text = md_file.read_text(encoding="utf-8", errors="replace")
        for key in keys:
            counts[key] += text.count(key)
    return counts


def main(argv):
    if len(argv) != 3:
        print("usage: memory-skim.py MANIFEST_FILE DIRECTORY", file=sys.stderr)
        return 2
    manifest_path = Path(argv[1])
    directory = Path(argv[2])
    if not manifest_path.is_file():
        print(f"manifest not found: {manifest_path}", file=sys.stderr)
        return 2
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2

    keys = load_keys(manifest_path)
    counts = count_keys(directory, keys)

    problems = 0
    for key in keys:
        count = counts[key]
        if count == 0:
            print(f"MISSING (0): {key}")
            problems += 1
        elif count > 1:
            print(f"DUPLICATED ({count}): {key}")
            problems += 1

    if problems:
        print(f"{problems} of {len(keys)} keys have problems")
        return 1
    print(f"clean: {len(keys)} of {len(keys)} keys occur exactly once")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
