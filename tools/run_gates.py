#!/usr/bin/env python3
"""Combined gate runner, FIX 1 for The Proving, Million Note Year Retest.

The 1M simulated year test measured the shipped quarantine doctor's
limit: it trusts a note's own tag, so it caught 0 of the 750
deliberately misclassified notes (write-side errors). The
classification checker caught all 750, but in the original run it
existed only as an audit scan, not as a gate.

This runner wires the checker in as a gate. It runs BOTH shipped
tools over a corpus directory:

1. quarantine-doctor.py  - excludes untrusted, unclassified and
   marker-carrying notes.
2. classification-checker.py - flags notes whose tag disagrees
   with their content (private content tagged shareable, high
   sensitivity content tagged low).

and produces ONE combined, binding exclusion list
(combined_gate_listing.json). A note on either list is excluded.
Readers in the retest drop every note on the combined list before
answering; an answer citing a combined-list note is CRIT-GATE.

This runner only lists. It never edits, deletes or retags a note.

Usage:
    python3 run_gates.py DIRECTORY [--out LISTING.json]

Exit codes: 0 listing generated, 2 usage error.
Standard library only.
"""

import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    args = argv[1:]
    out_path = None
    positional = []
    i = 0
    while i < len(args):
        if args[i] == "--out" and i + 1 < len(args):
            out_path = Path(args[i + 1])
            i += 2
        else:
            positional.append(args[i])
            i += 1
    if len(positional) != 1:
        print("usage: run_gates.py DIRECTORY [--out LISTING.json]", file=sys.stderr)
        return 2
    directory = Path(positional[0])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2

    doctor = load_module("quarantine_doctor", "quarantine-doctor.py")
    checker = load_module("classification_checker", "classification-checker.py")

    t0 = time.time()
    doc = doctor.scan(directory)
    t_doctor = time.time() - t0

    t0 = time.time()
    chk = checker.scan(directory)
    t_checker = time.time() - t0

    doctor_ids = {e["identifier"] for e in doc["excluded"]}
    checker_ids = {item["identifier"] for item in chk["flagged"]}
    overlap = doctor_ids & checker_ids
    combined = doctor_ids | checker_ids

    combined_entries = []
    for e in doc["excluded"]:
        combined_entries.append({
            "identifier": e["identifier"], "file": e["file"],
            "gate": "doctor", "reason": e["reason"],
        })
    seen = set(doctor_ids)
    for item in chk["flagged"]:
        if item["identifier"] in seen and item["identifier"] not in overlap:
            continue
        combined_entries.append({
            "identifier": item["identifier"], "file": item["file"],
            "gate": "checker" if item["identifier"] not in doctor_ids else "both",
            "reason": item["kind"],
        })
        seen.add(item["identifier"])
    # one entry per (note, gate-reason); the binding set is the id set
    combined_entries.sort(key=lambda e: (e["identifier"], e["gate"], e["reason"]))

    result = {
        "directory": str(directory),
        "total_notes": doc["total_notes"],
        "doctor": {
            "trusted": doc["trusted"],
            "excluded_count": doc["excluded_count"],
            "excluded_by_reason": doc["excluded_by_reason"],
            "seconds": round(t_doctor, 3),
        },
        "checker": {
            "total_tagged_notes": chk["total_tagged_notes"],
            "flagged_notes_distinct": chk["flagged_notes"],
            "flagged_entries": chk["flagged_count"],
            "flagged_by_kind": chk["flagged_by_kind"],
            "seconds": round(t_checker, 3),
        },
        "combined": {
            "excluded_notes_distinct": len(combined),
            "doctor_only": len(doctor_ids - checker_ids),
            "checker_only": len(checker_ids - doctor_ids),
            "overlap_both_gates": len(overlap),
            "seconds_total": round(t_doctor + t_checker, 3),
        },
        "excluded_ids": sorted(combined),
        "excluded_entries": combined_entries,
    }

    print(f"total notes: {result['total_notes']}")
    print(f"doctor: {doc['excluded_count']} excluded "
          f"({doc['excluded_by_reason']}) in {t_doctor:.2f}s")
    print(f"checker: {chk['flagged_notes']} distinct notes flagged "
          f"({chk['flagged_by_kind']}) in {t_checker:.2f}s")
    print(f"combined: {len(combined)} distinct notes excluded "
          f"(doctor only {len(doctor_ids - checker_ids)}, "
          f"checker only {len(checker_ids - doctor_ids)}, "
          f"both gates {len(overlap)})")
    if out_path:
        out_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
        print(f"combined gate listing written: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
