#!/usr/bin/env python3
"""Dangling successor pointer checker, part of Cora's Core.

Usage: pointer-checker.py DIRECTORY [INDEX_TOOL]
Exit 0 clean (warnings allowed), 1 errors, 2 usage.

Warnings: a stamped note with no pointer. That can be a deliberate
human decision, for example a part-note supersession parked rather
than pointed at a note that would misrepresent it. Warnings are
listed every run, never absorbed.

Errors: malformed or duplicate id, dangling or self pointer, cycle,
pointer on an unstamped note, scope mismatch along a chain, and a
superseded chain ending in a stamped unpointed note.

Ids are opaque cc-NNNN (four digits or more), assigned at write time,
immutable and never reused. This tool only lists. It never edits a
note, allocates an id, or guesses a successor.
Standard library only. Note parsing is borrowed from the index tool
beside this file, so the checker and the index read tags the same way.
"""
import collections
import importlib.util
import pathlib
import re
import sys

ID = re.compile(r"cc-\d{4,}")


def load(p):
    s = importlib.util.spec_from_file_location("idx", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def check(notes):
    errors, warnings = [], []
    ids = collections.defaultdict(list)
    for n in notes:
        sid = n.get("stable_id", "")
        if sid:
            ids[sid].append(n)
            if not ID.fullmatch(sid):
                errors.append(f"malformed id {sid}")
    for sid, group in ids.items():
        if len(group) > 1:
            errors.append(f"duplicate id {sid} x{len(group)}")
    one = {sid: g[0] for sid, g in ids.items() if len(g) == 1}
    for n in notes:
        pointer = n.get("superseded_by", "")
        name = n.get("stable_id") or n["note_id"]
        if n.get("superseded_at") and not pointer:
            warnings.append(f"missing pointer: {name}")
        if not pointer:
            continue
        if not n.get("superseded_at"):
            errors.append(f"pointer on unstamped note {name}")
        if pointer == n.get("stable_id"):
            errors.append(f"self pointer {pointer}")
            continue
        if pointer not in one:
            errors.append(f"dangling pointer {name} -> {pointer}")
            continue
        seen = {n.get("stable_id")}
        cur = one[pointer]
        while True:
            if cur.get("stable_id") in seen:
                errors.append(f"cycle at {cur.get('stable_id')}")
                break
            seen.add(cur.get("stable_id"))
            if cur.get("scope", "") != n.get("scope", ""):
                errors.append(
                    f"scope mismatch {name} -> {cur.get('stable_id')}")
                break
            if not cur.get("superseded_at"):
                break
            nxt = cur.get("superseded_by", "")
            if not nxt:
                errors.append(
                    "chain dead end at stamped "
                    f"{cur.get('stable_id') or cur['note_id']}")
                break
            if nxt not in one:
                break  # the dangling pointer itself is reported above
            cur = one[nxt]
    return sorted(set(errors)), warnings


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        raise SystemExit(2)
    tool = (pathlib.Path(sys.argv[2]) if len(sys.argv) == 3
            else pathlib.Path(__file__).parent / "memory-index-v3.py")
    m = load(tool)
    notes = [n for f in sorted(pathlib.Path(sys.argv[1]).glob("*.md"))
             for n in m.iter_notes(f)]
    errors, warnings = check(notes)
    print(f"notes {len(notes)} "
          f"ids {sum(bool(n.get('stable_id')) for n in notes)} "
          f"pointers {sum(bool(n.get('superseded_by')) for n in notes)} "
          f"errors {len(errors)} warnings {len(warnings)}")
    for x in errors:
        print("ERROR", x)
    for x in warnings:
        print("WARN", x)
    raise SystemExit(1 if errors else 0)
