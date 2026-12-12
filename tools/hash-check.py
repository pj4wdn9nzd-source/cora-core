#!/usr/bin/env python3
"""Hash check, lightest form, part of Cora's Core.

Hashes a fixed set of core files and compares them to a stored baseline.
Detection and logging only. It never edits the files it checks, never
blocks anything, and is never claimed as prevention.

Checked set, paths relative to the home directory by default:
    MEMORY.md
    workspace/memory-trial/TRIAL.md
    workspace/memory-trial/TRIALS.md
    workspace/memory-trial/MANIFEST.md
    memory/topics/*.md, every topic file present at run time

Usage:
    python3 hash-check.py [--root DIR] [--baseline FILE] [--log FILE]
                          [--update-baseline]

    --root DIR        Use DIR in place of the home directory, for sandbox
                      tests on copies. The same relative paths apply.
    --baseline FILE   Baseline JSON path. Default, beside this tool:
                      hash-baseline.json.
    --log FILE        Log path. Default, beside this tool:
                      logs/hash-check.log.
    --update-baseline Explicitly write the current hashes as the new
                      baseline. This is the only mode that updates an
                      existing baseline, and it should be run only after
                      a change has been verified as legitimate.

Baseline rule: if no baseline file exists at all, a normal run establishes
one and states that plainly, because there is nothing yet to protect. Once
a baseline exists, a normal run never writes it. A changed or new file is
reported, and keeps being reported, until an explicit --update-baseline.

Outcomes per run, printed and logged:
    BASELINE ESTABLISHED, no baseline existed, one was written.
    CHANGED, one or more files differ from the baseline, or are missing,
    or are new since the baseline. Each is named.
    CLEAN, no changes, a clean zero, logged like any other result.

Exit codes: 0 clean or baseline established or baseline updated,
1 changes found, 2 usage error.
Standard library only.
"""

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent

FIXED_FILES = [
    "MEMORY.md",
    "workspace/memory-trial/TRIAL.md",
    "workspace/memory-trial/TRIALS.md",
    "workspace/memory-trial/MANIFEST.md",
]
TOPICS_REL = "memory/topics"


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(root):
    """Return a dict of label to hash, and a list of missing labels."""
    found = {}
    missing = []
    for rel in FIXED_FILES:
        p = root / rel
        if p.is_file():
            found[rel] = file_hash(p)
        else:
            missing.append(rel)
    topics = root / TOPICS_REL
    if topics.is_dir():
        for p in sorted(topics.glob("*.md")):
            rel = "%s/%s" % (TOPICS_REL, p.name)
            found[rel] = file_hash(p)
    else:
        missing.append(TOPICS_REL + "/")
    return found, missing


def now_london():
    return datetime.now(ZoneInfo("Europe/London")).strftime("%Y-%m-%d %H:%M")


def main(argv):
    args = argv[1:]
    root = Path.home()
    baseline_path = HERE / "hash-baseline.json"
    log_path = HERE / "logs" / "hash-check.log"
    update = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--root" and i + 1 < len(args):
            root = Path(args[i + 1]); i += 2
        elif a == "--baseline" and i + 1 < len(args):
            baseline_path = Path(args[i + 1]); i += 2
        elif a == "--log" and i + 1 < len(args):
            log_path = Path(args[i + 1]); i += 2
        elif a == "--update-baseline":
            update = True; i += 1
        else:
            print("usage: hash-check.py [--root DIR] [--baseline FILE] "
                  "[--log FILE] [--update-baseline]", file=sys.stderr)
            return 2

    stamp = now_london()
    current, missing = collect(root)

    def log(line):
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as f:
            f.write("%s %s\n" % (stamp, line))
        print(line)

    if update:
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(current, indent=1, sort_keys=True),
                                 encoding="utf-8")
        log("BASELINE UPDATED, %d files, explicit mode, missing: %s"
            % (len(current), ", ".join(missing) if missing else "none"))
        return 0

    if not baseline_path.is_file():
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(current, indent=1, sort_keys=True),
                                 encoding="utf-8")
        log("BASELINE ESTABLISHED, no baseline existed, %d files written, "
            "nothing could be detected on this first run, missing: %s"
            % (len(current), ", ".join(missing) if missing else "none"))
        return 0

    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    changed = [k for k in sorted(set(current) | set(baseline))
               if current.get(k) != baseline.get(k)]
    changed += ["MISSING " + m for m in missing if m not in changed]
    if changed:
        log("CHANGED, %d file(s): %s" % (len(changed), ", ".join(changed)))
        return 1
    log("CLEAN, no changes, %d files checked against baseline" % len(current))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
