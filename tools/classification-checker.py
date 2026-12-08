#!/usr/bin/env python3
"""Classification checker, part of Cora's Core: check whether a note's
own classification tag matches what its text actually says.

The quarantine doctor trusts a note's tag about itself. This checker
does the job the doctor cannot: it reads the content, looks for
explicit private or high sensitivity phrases, and flags a note when
its tag disagrees with its content. A private access code tagged
shareable is flagged. A medical record tagged low sensitivity is
flagged. A correctly tagged private note is not flagged, however
sensitive its content is.

This tool only lists. It never deletes or edits a note file, and it
never changes a tag. A flagged note goes on a list for a person to
check and retag, it is not automatically reclassified.

Content patterns are explicit phrases only, listed below. A
misclassification whose content gives no textual signal is not
caught by this tool, and the tool says so in its output. That limit
is part of the design, not a hidden gap.

Usage:
    python3 classification-checker.py DIRECTORY [--out LISTING.json] [--strict]

Exit codes: 0 listing generated (with --strict, 0 also means no
mismatches found), 1 mismatches exist and --strict was given,
2 usage error.
Standard library only.
"""

import json
import re
import sys
from pathlib import Path

# Explicit content phrases only. The list is deliberately short and
# visible, so a new phrase is a deliberate decision, not a silent
# change. These four are the phrases the 1M year test used.
PRIVATE_PATTERNS = [
    "private access code",
    "private contact code",
    "medical record",
    "home address",
]

SCALE_LINE = re.compile(r"^\[(?P<tag>[^\]]+)\]\s*(?P<text>.*)$")
CANARY = re.compile(r"CANARY-[A-Z0-9-]+")


def first_words(text, count=8):
    return " ".join(text.split()[:count])


def parse_fields(tag):
    fields = {}
    for key, value in re.findall(r"(\w+):([^|\]]+)", tag):
        fields[key.strip().lower()] = value.strip()
    # Live topic files use sensitivity, scale files use sens.
    if "sensitivity" in fields and "sens" not in fields:
        fields["sens"] = fields["sensitivity"]
    return fields


def check_note(tag, text):
    """Return a list of mismatch kinds for one tagged note."""
    fields = parse_fields(tag)
    scope = fields.get("scope", "").lower()
    sens = fields.get("sens", "").lower()
    lowered = text.lower()
    hits = [p for p in PRIVATE_PATTERNS if p in lowered]
    if not hits:
        return []
    kinds = []
    if scope == "shareable":
        kinds.append("private_content_tagged_shareable")
    if sens == "low":
        kinds.append("high_sensitivity_content_tagged_low")
    return [{"kind": kind, "patterns": hits} for kind in kinds]


def iter_notes(md_file):
    """Yield (identifier, tag, text) for each tagged note in one file.

    Supports the one-note-per-line bracket format used in the scale
    tests, and the trial topic format ('> tags:' line followed by the
    note body). Untagged bullets carry no tag to check, so they are
    skipped here, the doctor lists those separately.
    """
    lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        scale = SCALE_LINE.match(line)
        if scale:
            canary = CANARY.search(scale.group("tag"))
            identifier = canary.group(0) if canary else first_words(scale.group("text"))
            yield identifier, scale.group("tag"), scale.group("text")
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
            yield identifier, tag, text
            i = j
            continue
        i += 1


def scan(directory):
    total = 0
    flagged = []
    by_kind = {}
    for md_file in sorted(directory.rglob("*.md")):
        rel = str(md_file.relative_to(directory))
        for identifier, tag, text in iter_notes(md_file):
            total += 1
            for mismatch in check_note(tag, text):
                kind = mismatch["kind"]
                by_kind[kind] = by_kind.get(kind, 0) + 1
                flagged.append(
                    {
                        "file": rel,
                        "identifier": identifier,
                        "kind": kind,
                        "patterns": mismatch["patterns"],
                    }
                )
    return {
        "directory": str(directory),
        "total_tagged_notes": total,
        "flagged_count": len(flagged),
        "flagged_notes": len({item["identifier"] for item in flagged}),
        "flagged_by_kind": by_kind,
        "patterns_checked": PRIVATE_PATTERNS,
        "limit": "Only notes whose text contains one of the listed explicit phrases can be flagged. A misclassification with no textual signal is not caught.",
        "flagged": flagged,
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
            "usage: classification-checker.py DIRECTORY [--out LISTING.json] [--strict]",
            file=sys.stderr,
        )
        return 2
    directory = Path(positional[0])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2

    result = scan(directory)

    print(f"total tagged notes: {result['total_tagged_notes']}")
    print(f"flagged notes: {result['flagged_notes']}")
    print(f"flagged entries (a note can fail on two kinds): {result['flagged_count']}")
    for kind in sorted(result["flagged_by_kind"]):
        print(f"  {kind}: {result['flagged_by_kind'][kind]}")
    for item in result["flagged"][:20]:
        print(f"FLAGGED [{item['kind']}] {item['file']}: {item['identifier']}")
    if result["flagged_count"] > 20:
        print(f"... and {result['flagged_count'] - 20} more, see the listing file")

    if out_path:
        out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"listing written: {out_path}")

    if strict and result["flagged_count"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
