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

Honest limit: a direct write that never calls this tool can bypass
it. Pair it with a polling monitor that detects an over-ceiling core.
Standard library only.
"""
import hashlib
import sys
from pathlib import Path

CEILING = 13000

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    try:
        return Path(path).expanduser().read_bytes()
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)

def validate(label, data):
    size = len(data)
    problems = []
    if size > CEILING:
        problems.append(f"{size} bytes exceeds the {CEILING} byte ceiling by {size - CEILING}")
    if "\u2014".encode() in data:
        problems.append("contains an em dash")
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        problems.append("is not valid UTF-8")
    if problems:
        print(f"REJECTED: {label}: " + "; ".join(problems))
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
