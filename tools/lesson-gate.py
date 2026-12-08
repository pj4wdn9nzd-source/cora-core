#!/usr/bin/env python3
"""Personality lesson gate checker, part of Cora's Core: stamp a
verdict on a proposed personality lesson against the five gates in
the personality lessons register, counting what can be counted and
refusing to auto-pass what cannot.

Gates 1 to 4 are counted mechanically from the proposal file:
  Gate 1  at least 5 episodes, in different kinds of situation, each
          with a verbatim quote.
  Gate 2  at least 2 counter examples recorded.
  Gate 3  episodes in at least 3 distinct weeks.
  Gate 4  owner approval waited at least 24 hours
          (the approval_wait_hours field).
Gate 5, behaviour proof, is NOT machine checkable. This tool always
reports it as MANUAL. The proposal file may attest it with
behaviour_proof_attested: true, and only then can the verdict be
ADOPTABLE. The attestation is the owner's, not the tool's finding.

This tool stamps a verdict. It never edits a lessons file.

Usage:
    python3 lesson-gate.py PROPOSAL.json

Proposal format:
    {"name": "...",
     "episodes": [{"week": "2026-W48", "situation_kind": "...",
                   "quote": "..."}],
     "counter_examples": ["...", "..."],
     "approval_wait_hours": 24,
     "behaviour_proof_attested": false}

Exit codes: 0 ADOPTABLE, 1 NOT_ADOPTED, 2 usage error.
Standard library only.
"""

import json
import sys
from pathlib import Path


def check(proposal):
    episodes = proposal.get("episodes") or []
    with_quotes = [e for e in episodes if (e.get("quote") or "").strip()]
    kinds = {(e.get("situation_kind") or "").strip() for e in episodes}
    kinds.discard("")
    gate1 = len(episodes) >= 5 and len(with_quotes) == len(episodes) and len(kinds) >= 2
    gate1_detail = (
        f"{len(episodes)} episodes, {len(with_quotes)} with verbatim quotes, "
        f"{len(kinds)} distinct situation kinds (need 5, all quoted, at least 2 kinds)"
    )

    counter = proposal.get("counter_examples") or []
    gate2 = len(counter) >= 2
    gate2_detail = f"{len(counter)} counter examples recorded (need at least 2)"

    weeks = {(e.get("week") or "").strip() for e in episodes}
    weeks.discard("")
    gate3 = len(weeks) >= 3
    gate3_detail = f"{len(weeks)} distinct weeks (need at least 3)"

    wait = proposal.get("approval_wait_hours")
    gate4 = isinstance(wait, (int, float)) and wait >= 24
    gate4_detail = f"approval wait {wait} hours (need at least 24)"

    attested = proposal.get("behaviour_proof_attested") is True
    gate5_detail = (
        "MANUAL, attested by the owner in the proposal file"
        if attested
        else "MANUAL, not attested, the tool cannot check behaviour proof"
    )

    gates = [
        ("Gate 1 pattern", "PASS" if gate1 else "FAIL", gate1_detail),
        ("Gate 2 counter evidence", "PASS" if gate2 else "FAIL", gate2_detail),
        ("Gate 3 spread", "PASS" if gate3 else "FAIL", gate3_detail),
        ("Gate 4 approval wait", "PASS" if gate4 else "FAIL", gate4_detail),
        ("Gate 5 behaviour proof", "MANUAL", gate5_detail),
    ]
    adoptable = gate1 and gate2 and gate3 and gate4 and attested
    return gates, adoptable


def main(argv):
    if len(argv) != 2:
        print("usage: lesson-gate.py PROPOSAL.json", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"proposal not found: {path}", file=sys.stderr)
        return 2
    try:
        proposal = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"proposal is not valid JSON: {exc}", file=sys.stderr)
        return 2

    gates, adoptable = check(proposal)
    print(f"proposal: {proposal.get('name', '(unnamed)')}")
    for name, verdict, detail in gates:
        print(f"{name}: {verdict} ({detail})")
    if adoptable:
        print("verdict: ADOPTABLE")
        return 0
    print("verdict: NOT_ADOPTED")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
