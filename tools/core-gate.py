#!/usr/bin/env python3
"""Write-time core size gate, part of Cora's Core.

The always-loaded core has a hard operating ceiling of 13,000 bytes,
well below the 19,500 byte warning line. Detail belongs in topic
files. A core addition that would cross the ceiling must be offset
in the same edit, after verbatim preservation of anything shortened.

Usage:
    python3 core-gate.py check [FILE]
    python3 core-gate.py propose BEFORE AFTER
    python3 core-gate.py apply PROPOSED [TARGET] [--expect-sha256 HASH]

check defaults to ~/MEMORY.md. propose validates the after file and
reports the net change. apply validates first, optionally refuses if
the target changed since it was read, then writes the target. Exit 0 pass, 1 rejected, 2 usage or file error.

Version 2, 11 Dec 2026: also rejects any
bullet line over 340 bytes, and project detail in core, PR numbers,
commit hashes, test counts, score counts, hash mentions and CI
status, on any line. One line per project in core, status plus
pointer, replaced in place, never appended to. Known false positive
class: a legitimate count such as 2 of 3 in core is rejected, counts
belong in topic files. Version 1 is kept beside this file as
core-gate-v1.py for rollback.

Honest limit: a direct write that never calls this tool can bypass
it. Pair it with a polling monitor that runs this gate, so a breach
under the ceiling is detected too. It detects rather than prevents.
Standard library only.
"""
import hashlib
import re
import sys
from pathlib import Path

CEILING = 13000
LINE_CAP = 340
BANNED = [
    (r"\bPR #\d+\b", "PR number"),
    (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", "commit hash"),
    (r"\b\d+ tests?\b", "test count"),
    (r"\b\d+ of \d+\b", "score count"),
    (r"\bsha256\b", "hash"),
    (r"\bCI (?:green|passed|success)\b", "CI status"),
]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    try:
        return Path(path).expanduser().read_bytes()
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)

def problems(data):
    size = len(data)
    found = []
    if size > CEILING:
        found.append(f"{size} bytes exceeds the {CEILING} byte ceiling by {size - CEILING}")
    if "\u2014".encode() in data:
        found.append("contains an em dash")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        found.append("is not valid UTF-8")
        return found
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("- ") and len(line.encode()) > LINE_CAP:
            found.append(f"line {i}: {len(line.encode())} bytes over {LINE_CAP} cap")
        for pat, name in BANNED:
            if re.search(pat, line):
                found.append(f"line {i}: {name} in core")
    return found

def validate(label, data):
    size = len(data)
    problems_list = problems(data)
    if problems_list:
        print(f"REJECTED: {label}: " + "; ".join(problems_list))
        return False
    print(f"PASS: {label}: {size} bytes, {CEILING - size} bytes under the {CEILING} byte ceiling")
    return True

def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr); return 2
    cmd, args = argv[1], argv[2:]
    if cmd == "check" and len(args) <= 1:
        path = Path(args[0]).expanduser() if args else Path.home() / "MEMORY.md"
        return 0 if validate(str(path), read(path)) else 1
    if cmd == "propose" and len(args) == 2:
        before, after = read(args[0]), read(args[1])
        print(f"net change: {len(after) - len(before):+d} bytes ({len(before)} to {len(after)})")
        return 0 if validate(args[1], after) else 1
    if cmd == "apply" and args:
        expect = None
        if "--expect-sha256" in args:
            i = args.index("--expect-sha256")
            if i + 1 >= len(args): return 2
            expect = args[i + 1]; args = args[:i] + args[i + 2:]
        if len(args) not in (1, 2): return 2
        proposed = Path(args[0]).expanduser()
        target = Path(args[1]).expanduser() if len(args) == 2 else Path.home() / "MEMORY.md"
        data = read(proposed)
        if not validate(str(proposed), data):
            print("target unchanged"); return 1
        if expect and digest(read(target)) != expect:
            print("REJECTED: target changed since it was read; target unchanged"); return 1
        target.write_bytes(data)
        print(f"APPLIED: {target}: {len(data)} bytes, sha256 {digest(data)}")
        return 0
    print(__doc__, file=sys.stderr); return 2

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
