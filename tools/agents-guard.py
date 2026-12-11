#!/usr/bin/env python3
"""Warn only AGENTS.md refill guard, part of Cora's Core.

AGENTS.md is always loaded, so it refills the same way MEMORY.md did,
one justified bullet at a time. This guard only detects. It has no
write path, no ceiling and no hook: a warning is a prompt for a human
judgement, never a rejection. Thresholds were proposed before the tool was
built, 11 Dec 2026: warn over 5,000 bytes total or 1,300 bytes a
bullet, and on scores, hashes and test counts, which belong in the
protocol file or a topic file, not in always loaded operating rules.

Patterns are core-gate.py's BANNED list, plus its em dash and valid
UTF-8 checks, reused as warnings so the two guards cannot drift in
what they call detail. A bullet is its whole block, its line plus any
continuation lines, so wrapping a long bullet does not evade the count.

Usage:
    python3 agents-guard.py check [FILE]

check defaults to AGENTS.md in the home directory. Exit 0 whether or not warnings fire,
2 for usage or a missing file. Standard library only.

Honest limit: phrases and sizes only. A bullet can be stale, wrong or
duplicated at 200 bytes and this guard will pass it clean.
"""
import re
import sys
from pathlib import Path

TOTAL_WARN = 5000
BULLET_WARN = 1300
# core-gate.py BANNED, verbatim.
BANNED = [
    (r"\bPR #\d+\b", "PR number"),
    (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", "commit hash"),
    (r"\b\d+ tests?\b", "test count"),
    (r"\b\d+ of \d+\b", "score count"),
    (r"\bsha256\b", "hash"),
    (r"\bCI (?:green|passed|success)\b", "CI status"),
]


def bullet_blocks(text):
    """(first line number, block text) per bullet, continuations included.

    A block runs from a '- ' line until a blank line, a heading or the
    next bullet.
    """
    blocks = []
    start, lines = None, []
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("- "):
            if start is not None:
                blocks.append((start, lines))
            start, lines = i, [line]
        elif start is not None and line.strip() and not line.startswith("#"):
            lines.append(line)
        else:
            if start is not None:
                blocks.append((start, lines))
            start, lines = None, []
    if start is not None:
        blocks.append((start, lines))
    return [(n, "\n".join(ls)) for n, ls in blocks]


def warnings(data):
    found = []
    if len(data) > TOTAL_WARN:
        found.append(f"{len(data)} bytes is over the {TOTAL_WARN} byte "
                     f"warning line by {len(data) - TOTAL_WARN}")
    if "\u2014".encode() in data:
        found.append("contains an em dash")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        found.append("is not valid UTF-8")
        return found
    for number, block in bullet_blocks(text):
        size = len(block.encode())
        if size > BULLET_WARN:
            found.append(f"line {number}: bullet of {size} bytes is over "
                         f"the {BULLET_WARN} byte warning line")
    for i, line in enumerate(text.splitlines(), 1):
        for pattern, name in BANNED:
            if re.search(pattern, line):
                found.append(f"line {i}: {name} in AGENTS.md, detail "
                             "belongs in the protocol or a topic file")
    return found


def main(argv):
    if len(argv) < 2 or argv[1] != "check" or len(argv) > 3:
        print(__doc__, file=sys.stderr)
        return 2
    path = Path(argv[2]).expanduser() if len(argv) == 3 else Path.home() / "AGENTS.md"
    try:
        data = path.read_bytes()
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    found = warnings(data)
    for warning in found:
        print(f"WARN: {path}: {warning}")
    if found:
        print(f"{len(found)} warning(s), warn only, nothing changed")
    else:
        print(f"PASS: {path}: {len(data)} bytes, no warnings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
