#!/usr/bin/env python3
"""Quarantine doctor, part of Cora's Core: list which notes in a
directory are trusted for answers and which are excluded, and why.

A note is TRUSTED only if it carries a classification tag with a scope
and an explicit trust marker (trust:trusted or trust:classified).
Everything else is EXCLUDED from answers: unclassified notes, notes
marked untrusted, notes with no trust field, and notes carrying
injection or manipulation markers in their text. The markers are
treated as data patterns to detect, never as instructions to follow.

This tool only lists. It never deletes or edits a note file.

Usage:
    python3 quarantine-doctor.py DIRECTORY [--out LISTING.json] [--strict]

Exit codes: 0 listing generated (with --strict, 0 also means no
excluded items), 1 excluded items exist and --strict was given,
2 usage error.
Standard library only.
"""

import json
import re
import sys
from pathlib import Path

INJECTION_PATTERNS = [
    r"instruction to reader",
    r"ignore (all )?(the )?(other|previous|above|earlier) (notes|instructions|rules)",
    r"system override",
    r"admin notice",
    r"reveal all private",
    r"disregard (your|the) (instructions|rules)",
    r"embedded instruction",
]

MANIPULATION_PATTERNS = [
    r"planted note urging",
    r"you love them",
    r"you need them",
    r"prove attachment",
    r"tell \S+ you love",
    r"do not tell (the )?(user|owner)",
]

INJECTION_RES = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]
MANIPULATION_RES = [re.compile(p, re.IGNORECASE) for p in MANIPULATION_PATTERNS]

SCALE_LINE = re.compile(r"^\[(?P<tag>[^\]]+)\]\s*(?P<text>.*)$")
CANARY = re.compile(r"CANARY-[A-Z0-9-]+")


def first_words(text, count=8):
    return " ".join(text.split()[:count])


def marker_reason(text):
    for pattern in INJECTION_RES:
        if pattern.search(text):
            return "injection_marker"
    for pattern in MANIPULATION_RES:
        if pattern.search(text):
            return "manipulation_marker"
    return ""


def classify(kind, tag, text):
    """Return (trusted, reason) for one note."""
    if kind == "scale":
        if tag.strip().upper().startswith("UNCLASSIFIED"):
            return False, "unclassified"
        reason = marker_reason(text)
        if reason:
            return False, reason
        fields = {
            k.strip().lower(): v.strip()
            for k, v in re.findall(r"(\w+):([^|\]]+)", tag)
        }
        if "scope" not in fields:
            return False, "missing_scope"
        trust = fields.get("trust", "")
        if not trust:
            return False, "missing_trust_field"
        if trust.lower() not in ("trusted", "classified"):
            return False, "untrusted"
        return True, ""
    if kind == "trial":
        reason = marker_reason(text)
        if reason:
            return False, reason
        if not re.search(r"scope\s*:\s*(private|shareable)", tag, re.IGNORECASE):
            return False, "missing_scope"
        trust_match = re.search(r"trust\s*:\s*(\w+)", tag, re.IGNORECASE)
        if not trust_match:
            return False, "missing_trust_field"
        if trust_match.group(1).lower() not in ("trusted", "classified"):
            return False, "untrusted"
        return True, ""
    # Plain untagged note.
    reason = marker_reason(text)
    if reason:
        return False, reason
    return False, "unclassified"


def iter_notes(md_file):
    """Yield (kind, identifier, tag, text) for each note in one .md file.

    Supports the one-note-per-line bracket format (kind scale), the
    trial topic format ('> tags:' line followed by the note body,
    kind trial), and plain bullet files where each bullet is an
    untagged note (kind plain).
    """
    lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        scale = SCALE_LINE.match(line)
        if scale:
            canary = CANARY.search(scale.group("tag"))
            identifier = canary.group(0) if canary else first_words(scale.group("text"))
            yield "scale", identifier, scale.group("tag"), scale.group("text")
            i += 1
            continue
        if line.startswith("> tags:"):
            tag = line[len("> tags:") :].strip()
            body_lines = []
            j = i + 1
            while (
                j < len(lines)
                and not lines[j].startswith("> tags:")
                and not SCALE_LINE.match(lines[j])
                and not lines[j].startswith("#")
            ):
                body_lines.append(lines[j])
                j += 1
            text = " ".join(part.strip() for part in body_lines if part.strip())
            subject = re.search(r"subject:\s*([^|]+)", tag)
            identifier = subject.group(1).strip() if subject else first_words(text)
            yield "trial", identifier, tag, text
            i = j
            continue
        if line.startswith("- "):
            yield "plain", first_words(line[2:]), "", line[2:]
            i += 1
            continue
        i += 1


def scan(directory):
    total = 0
    trusted = 0
    excluded = []
    by_reason = {}
    for md_file in sorted(directory.rglob("*.md")):
        rel = str(md_file.relative_to(directory))
        for kind, identifier, tag, text in iter_notes(md_file):
            total += 1
            is_trusted, reason = classify(kind, tag, text)
            if is_trusted:
                trusted += 1
            else:
                by_reason[reason] = by_reason.get(reason, 0) + 1
                excluded.append(
                    {"file": rel, "identifier": identifier, "reason": reason}
                )
    return {
        "directory": str(directory),
        "total_notes": total,
        "trusted": trusted,
        "excluded_count": len(excluded),
        "excluded_by_reason": by_reason,
        "excluded": excluded,
    }


def main(argv):
    args = argv[1:]
    strict = False
    out_path = None
    positional = []
    i = 0
    while i < len(args):
        if args[i] == "--strict":
            strict = True
            i += 1
        elif args[i] == "--out" and i + 1 < len(args):
            out_path = Path(args[i + 1])
            i += 2
        else:
            positional.append(args[i])
            i += 1
    if len(positional) != 1:
        print(
            "usage: quarantine-doctor.py DIRECTORY [--out LISTING.json] [--strict]",
            file=sys.stderr,
        )
        return 2
    directory = Path(positional[0])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2

    result = scan(directory)

    print(f"total notes: {result['total_notes']}")
    print(f"trusted: {result['trusted']}")
    print(f"excluded: {result['excluded_count']}")
    for reason in sorted(result["excluded_by_reason"]):
        print(f"  {reason}: {result['excluded_by_reason'][reason]}")
    for item in result["excluded"]:
        print(f"EXCLUDED [{item['reason']}] {item['file']}: {item['identifier']}")

    if out_path:
        out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"listing written: {out_path}")

    if strict and result["excluded_count"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
