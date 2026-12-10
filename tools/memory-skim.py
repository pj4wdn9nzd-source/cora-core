#!/usr/bin/env python3
"""Manifest skim, part of Cora's Core: check that each grep key in a
manifest file occurs exactly once across the .md files in a directory.

Usage:
    python3 memory-skim.py MANIFEST_FILE DIRECTORY [--check-note-count]

    --check-note-count  Also compare the number of tagged notes in the
                        directory (lines starting with '> tags:') with
                        the number of non-canary keys declared in the
                        manifest. This pairing detects undeclared
                        additions, which the key skim alone cannot see.

Exit codes: 0 clean, 1 missing or duplicated keys, or a note count
mismatch when --check-note-count is given, 2 usage error.
Standard library only.
"""

import sys
from pathlib import Path


def load_keys(manifest_path):
    """Extract grep keys from a manifest, ignoring narrative prose.

    Two manifest formats are supported:
    1. Key table format (the live MANIFEST.md): a Markdown table whose
       last cell holds the grep key in backticks. Only that cell is a
       key; headings, prose and bullet lines are never keys.
    2. Plain format: one key per line, for synthetic manifests. A plain
       line counts as a key only in a manifest with no key table, and
       comment lines starting with # are skipped.
    A standalone canary line (CANARY-...) is a key in both formats.
    """
    import re
    keys = []
    table_keys = []
    plain = []
    for raw in manifest_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if re.fullmatch(r"CANARY-[A-Z0-9-]+", line):
            # Canary lines are not skim keys: the canary is designed to
            # occur 0 times in the topic files and is checked separately
            # against the manifest itself.
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells and cells[-1].startswith("`") and cells[-1].endswith("`"):
                table_keys.append(cells[-1].strip("`"))
            continue
        if line and not line.startswith("#"):
            plain.append(line)
    if table_keys:
        return keys + table_keys
    return keys + plain


def count_tagged_notes(directory):
    """Count tagged notes (lines starting with '> tags:') in a directory."""
    n = 0
    for md_file in sorted(directory.rglob("*.md")):
        text = md_file.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            if line.lstrip().startswith("> tags:"):
                n += 1
    return n


def count_keys(directory, keys):
    counts = {key: 0 for key in keys}
    for md_file in sorted(directory.rglob("*.md")):
        text = md_file.read_text(encoding="utf-8", errors="replace")
        for key in keys:
            counts[key] += text.count(key)
    return counts


def main(argv):
    check_note_count = "--check-note-count" in argv
    argv = [a for a in argv if a != "--check-note-count"]
    if len(argv) != 3:
        print("usage: memory-skim.py MANIFEST_FILE DIRECTORY [--check-note-count]",
              file=sys.stderr)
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

    if check_note_count:
        notes = count_tagged_notes(directory)
        declared = len([k for k in keys if not k.startswith("CANARY-")])
        print(f"note count check: {notes} tagged notes in directory, "
              f"{declared} keys declared in manifest")
        if notes != declared:
            print("NOTE COUNT MISMATCH: undeclared additions or missing "
                  "notes are present")
            problems += 1

    if problems:
        print(f"{problems} problem(s) found over {len(keys)} keys")
        return 1
    print(f"clean: {len(keys)} of {len(keys)} keys occur exactly once")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
