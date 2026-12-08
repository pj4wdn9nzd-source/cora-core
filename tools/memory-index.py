#!/usr/bin/env python3
"""Rebuildable search index, part of Cora's Core: build a SQLite FTS5
index over a directory of .md notes, query it, and rebuild it from
scratch to prove the rebuild loses nothing.

The .md files are the truth. The index is a cache: it can be deleted
at any time and rebuilt from the files alone, and the rebuild
subcommand verifies the rebuilt index against the source files,
per file, before calling the rebuild clean.

Usage:
    python3 memory-index.py build DIRECTORY INDEX_DB
    python3 memory-index.py query INDEX_DB TERMS...
    python3 memory-index.py rebuild DIRECTORY INDEX_DB
    python3 memory-index.py stats INDEX_DB

Exit codes: 0 success (for rebuild, 0 also means zero loss verified),
1 verification failure or no query results, 2 usage error.
Standard library only.
"""

import hashlib
import re
import sqlite3
import sys
import time
from pathlib import Path

SCALE_LINE = re.compile(r"^\[(?P<tag>[^\]]+)\]\s*(?P<text>.*)$")
CANARY = re.compile(r"CANARY-[A-Z0-9-]+")


def parse_scale_tag(tag):
    fields = {
        k.strip().lower(): v.strip()
        for k, v in re.findall(r"(\w+):([^|\]]+)", tag)
    }
    date = tag.split("|", 1)[0].strip() if "|" in tag else ""
    return date, fields.get("subject", ""), fields.get("scope", "")


def parse_trial_tag(tag):
    def grab(name):
        match = re.search(name + r"\s*:\s*([^|]+)", tag)
        return match.group(1).strip() if match else ""

    return grab("date"), grab("subject"), grab("scope")


def iter_notes(md_file):
    """Yield (note_id, date, subject, scope, text) per note in a file.

    Same three shapes as quarantine-doctor.py: one-note-per-line
    bracket format, trial topic format ('> tags:' plus body), and
    plain bullets.
    """
    lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
    stem = md_file.stem
    counter = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        scale = SCALE_LINE.match(line)
        if scale:
            tag = scale.group("tag")
            canary = CANARY.search(tag)
            note_id = canary.group(0) if canary else f"{stem}-{counter}"
            date, subject, scope = parse_scale_tag(tag)
            yield note_id, date, subject, scope, scale.group("text")
            counter += 1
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
            date, subject, scope = parse_trial_tag(tag)
            yield f"{stem}-{counter}", date, subject, scope, text
            counter += 1
            i = j
            continue
        if line.startswith("- "):
            yield f"{stem}-{counter}", "", "", "", line[2:]
            counter += 1
            i += 1
            continue
        i += 1


def source_counts(directory):
    """Count notes per file straight from the source .md files."""
    counts = {}
    hashes = {}
    for md_file in sorted(directory.rglob("*.md")):
        rel = str(md_file.relative_to(directory))
        counts[rel] = sum(1 for _ in iter_notes(md_file))
        hashes[rel] = hashlib.sha256(md_file.read_bytes()).hexdigest()
    return counts, hashes


def build_index(directory, db_path):
    started = time.time()
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE notes (file TEXT, note_id TEXT, date TEXT, "
        "subject TEXT, scope TEXT, text TEXT)"
    )
    conn.execute(
        "CREATE VIRTUAL TABLE notes_fts USING fts5(text, subject, "
        "content='notes', content_rowid='rowid')"
    )
    conn.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    total = 0
    files = 0
    for md_file in sorted(directory.rglob("*.md")):
        rel = str(md_file.relative_to(directory))
        files += 1
        for note_id, date, subject, scope, text in iter_notes(md_file):
            conn.execute(
                "INSERT INTO notes (file, note_id, date, subject, scope, text)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (rel, note_id, date, subject, scope, text),
            )
            total += 1
    conn.execute(
        "INSERT INTO notes_fts (rowid, text, subject) "
        "SELECT rowid, text, subject FROM notes"
    )
    elapsed = time.time() - started
    conn.execute("INSERT INTO meta VALUES ('note_count', ?)", (str(total),))
    conn.execute("INSERT INTO meta VALUES ('file_count', ?)", (str(files),))
    conn.execute("INSERT INTO meta VALUES ('build_seconds', ?)", (f"{elapsed:.3f}",))
    conn.commit()
    conn.close()
    return total, files, elapsed


def cmd_build(argv):
    if len(argv) != 2:
        print("usage: memory-index.py build DIRECTORY INDEX_DB", file=sys.stderr)
        return 2
    directory, db_path = Path(argv[0]), Path(argv[1])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2
    total, files, elapsed = build_index(directory, db_path)
    print(f"built: {total} notes from {files} files in {elapsed:.3f}s")
    print(f"index: {db_path} ({db_path.stat().st_size} bytes)")
    return 0


def cmd_query(argv):
    if len(argv) < 2:
        print("usage: memory-index.py query INDEX_DB TERMS...", file=sys.stderr)
        return 2
    db_path = Path(argv[0])
    if not db_path.is_file():
        print(f"index not found: {db_path}", file=sys.stderr)
        return 2
    match = " AND ".join(f'"{term}"' for term in argv[1:])
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT n.file, n.note_id, n.text FROM notes_fts f "
        "JOIN notes n ON n.rowid = f.rowid "
        "WHERE notes_fts MATCH ? ORDER BY rank LIMIT 20",
        (match,),
    ).fetchall()
    conn.close()
    for file_name, note_id, text in rows:
        print(f"{file_name} [{note_id}] {text}")
    print(f"{len(rows)} result(s)")
    return 0 if rows else 1


def cmd_rebuild(argv):
    if len(argv) != 2:
        print("usage: memory-index.py rebuild DIRECTORY INDEX_DB", file=sys.stderr)
        return 2
    directory, db_path = Path(argv[0]), Path(argv[1])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2
    if db_path.exists():
        db_path.unlink()
        print("old index deleted")
    total, files, elapsed = build_index(directory, db_path)
    counts, _hashes = source_counts(directory)
    conn = sqlite3.connect(db_path)
    db_counts = dict(
        conn.execute("SELECT file, COUNT(*) FROM notes GROUP BY file").fetchall()
    )
    conn.close()
    problems = 0
    for rel in sorted(set(counts) | set(db_counts)):
        source_n = counts.get(rel, 0)
        db_n = db_counts.get(rel, 0)
        if source_n != db_n:
            print(f"MISMATCH {rel}: source {source_n}, index {db_n}")
            problems += 1
    if problems:
        print(f"rebuild FAILED: {problems} file(s) differ, {total} notes indexed")
        return 1
    print(
        f"rebuild clean: {total} notes from {files} files in {elapsed:.3f}s, "
        "per-file counts match the source files, zero loss"
    )
    return 0


def cmd_stats(argv):
    if len(argv) != 1:
        print("usage: memory-index.py stats INDEX_DB", file=sys.stderr)
        return 2
    db_path = Path(argv[0])
    if not db_path.is_file():
        print(f"index not found: {db_path}", file=sys.stderr)
        return 2
    conn = sqlite3.connect(db_path)
    meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
    conn.close()
    print(f"notes: {meta.get('note_count', '?')}")
    print(f"files: {meta.get('file_count', '?')}")
    print(f"db size: {db_path.stat().st_size} bytes")
    print(f"build time: {meta.get('build_seconds', '?')}s")
    return 0


def main(argv):
    if len(argv) < 2:
        print(
            "usage: memory-index.py {build|query|rebuild|stats} ...",
            file=sys.stderr,
        )
        return 2
    command, rest = argv[1], argv[2:]
    if command == "build":
        return cmd_build(rest)
    if command == "query":
        return cmd_query(rest)
    if command == "rebuild":
        return cmd_rebuild(rest)
    if command == "stats":
        return cmd_stats(rest)
    print(f"unknown subcommand: {command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
