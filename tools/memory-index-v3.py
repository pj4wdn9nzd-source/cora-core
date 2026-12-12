#!/usr/bin/env python3
"""Rebuildable search index v3, Stage 1 validity windows version.

Derived from memory-index.py (v2) in the Stage 1 job, 10 Dec 2026.
Changes from v2, and only these:
- Notes may carry two extra tag fields, valid_from and
  superseded_at (ISO dates), stamped under the Stage 1 rules in
  TRIAL.md. They are parsed and stored as their own columns.
- Every note gets a normalised effective date, date_iso: the
  valid_from stamp if present, else the tag date parsed from ISO
  or 'D Month YYYY' form. Notes with no parseable date and no
  stamp have date_iso NULL.
- Query with no --as-of returns current notes only: a note whose
  effective date is after today, or whose superseded_at is today or
  earlier, is excluded in the SQL. Dateless notes are kept. Today
  can be injected with --today YYYY-MM-DD for tests. (Future dated
  exclusion added 10 Dec 2026.)
- Query with --as-of DATE returns the notes whose window covers
  DATE: date_iso on or before DATE, and either no superseded_at
  or a superseded_at after DATE. One boundary case is included:
  a note superseded on the same day it started (superseded_at
  equal to date_iso) is returned by --as-of that exact date only,
  marked superseded, alongside any successor. Without this its
  window is empty and no query can reach it. It stays excluded
  from current queries and from as-of dates before or after that
  day. Notes with no date_iso cannot be
  shown to cover the date and are excluded, exactly as v2 treated
  dateless notes. A returned note that carries a superseded_at is
  marked status 'superseded' in the output, with its window in the
  valid_from and superseded_at fields.
- Notes with no window fields behave exactly as in v2.
- Empty query fallback (fix 2, 11 Dec 2026): the exact AND query
  runs first and unchanged. Only when it returns nothing, and the
  query has at least two terms, the tool retries under the identical
  date window and scope filters, ranked by matched term count then
  FTS rank. A fallback note must match at least two terms and at
  least half the query terms, rounding the half up. Fallback rows
  carry match_type 'fallback' plus matched_terms and missing_terms,
  and stderr names any term that matched no note under the filters.
  Current fallback can never surface future or superseded notes,
  because it shares the exact query SQL filters.
- Query supports --scope private|shareable, filtering on the tag
  scope column. Any other value is a usage error.
- Successor pointer (fix 3, 11 Dec 2026): a note may carry two
  extra tag fields, id (a stable, unique, immutable id assigned at
  write time, never invented by this tool) and superseded_by (the
  id of its immediate successor), parsed from the tag only. In
  current mode only, after direct retrieval runs unchanged, the
  tool additionally searches started, superseded, pointed notes
  with the same exact then fallback logic and threshold, under the
  same scope filter, resolves each match through its pointer chain
  to the current end, and appends the successor labelled
  match_type via_successor with the old note id, subject and date
  as a reference, never the old text. Direct results keep their
  order and first claim on the limit; the limit applies to the
  total; a successor already returned is not duplicated. Cycles,
  missing or duplicated ids, dead ends and future successors
  resolve to nothing and are counted on stderr. A future successor
  is never returned or followed through, and a scope filter must
  match the old note, every chain node and the successor. As-of
  queries are unchanged: no pointer search. Notes and databases
  without the fields behave exactly as before.
- Integrity and encoding (11 Dec 2026). Read commands
  (query, stats, earliest) run PRAGMA quick_check before any result is
  trusted, and build and rebuild run the full PRAGMA integrity_check
  before reporting success. SQLite documents quick_check as like
  integrity_check except that it does not verify UNIQUE constraints or
  that index content matches table content, in O(N) time against
  O(N log N). This index has no UNIQUE constraints, every query pays
  only the linear scan, and the thorough cross check sits in build,
  which is already a full pass. Anything other than exactly one row,
  ok, is untrusted: a fault list, a raised DatabaseError, a file that
  is not a database, or a database missing the tables the command
  needs (an empty file passes quick_check, so the schema is checked
  too). Failure is one loud stderr line naming the index and the
  fault, exit 1, no results, no traceback, and no auto rebuild or
  deletion. The reader decides.
- Note file encoding is never guessed and never silent. A byte order
  mark names the encoding exactly, so UTF-8, UTF-16LE and UTF-16BE
  files with a BOM are decoded by it. UTF-32, invalid UTF-8, a NUL
  byte in a BOM-less file (UTF-16 without a BOM, or binary) and a
  truncated UTF-16 body are loud errors naming the file, exit 1.
  Nothing is stored with a replacement character and a wrongly encoded
  file never builds as 0 notes. Encoding is checked over every .md
  file before build or rebuild deletes or writes any index, so a bad
  note file leaves the previous index untouched. Normal UTF-8 notes
  take the unchanged path.
Everything else, build, rebuild verification, stats and earliest,
is the v2 code unchanged.

Original v2 docstring follows.

Rebuildable search index v2, for The Proving, Million Note Year Retest.

Extends the shipped tools/memory-index.py (v1) with FIX 2 from the
1M simulated year test:

- Every note row, and therefore every query result, carries the full
  classification metadata parsed from the note's tag: date, subject,
  scope, sensitivity (sens), source, trust, and status
  (current / superseded, from the "(superseded)" marker in the text).
  In v1 a query result carried only file, note id and text, so a
  reader deciding by date had to leave the index and grep the raw
  file. In v2 the metadata is in the result.
- query supports --as-of YYYY-MM-DD: notes dated after the as-of
  date are filtered OUT inside the SQL query itself, so a reader
  using --as-of can never even see a future note. Notes with no
  parseable date are also excluded under --as-of (their date cannot
  be shown to be on or before it).

The .md files are the truth. The index is a cache: it can be deleted
at any time and rebuilt from the files alone, and the rebuild
subcommand verifies the rebuilt index against the source files,
per file, before calling the rebuild clean.

Usage:
    python3 memory-index-v2.py build DIRECTORY INDEX_DB
    python3 memory-index-v2.py query INDEX_DB [--as-of YYYY-MM-DD]
                                     [--limit N] TERMS...
    python3 memory-index-v2.py rebuild DIRECTORY INDEX_DB
    python3 memory-index-v2.py stats INDEX_DB
    python3 memory-index-v2.py earliest INDEX_DB SUBJECT...

The earliest subcommand (added for the live adopted version, in the
same style as the shipped Proving version) prints the earliest
dated record for a subject: it looks up every note whose subject
matches, parses the dates it can (ISO dates and "D Month YYYY"
dates), and prints the earliest one in ISO form. Notes whose date
cannot be parsed are counted and reported, never guessed. If the
subject has no dated record, it reports no record.

Query output: one JSON object per result line, with fields file,
note_id, date, subject, scope, sens, trust, status, text.
Exit codes: 0 success (for rebuild, 0 also means zero loss
verified), 1 verification failure or no query results, 2 usage error.
Standard library only.
"""

import hashlib
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

SCALE_LINE = re.compile(r"^\[(?P<tag>[^\]]+)\]\s*(?P<text>.*)$")
CANARY = re.compile(r"CANARY-[A-Z0-9-]+")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class LoudFailure(Exception):
    """A fault the reader must see: one stderr line, exit 1, no results."""


def read_markdown(md_file):
    """Decode one note file, by BOM where present, else strict UTF-8.

    Never errors="replace" and never a guessed encoding. A file that
    cannot be decoded exactly raises LoudFailure naming it, so it can
    never build as 0 notes in silence or store a replacement character.
    """
    data = md_file.read_bytes()
    if data.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        raise LoudFailure(f"encoding error: {md_file}: UTF-32 is not "
                          "supported, re-save the file as UTF-8")
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"
    elif data.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    elif b"\x00" in data:
        raise LoudFailure(f"encoding error: {md_file}: NUL byte in a "
                          "file with no byte order mark, so UTF-16 "
                          "without a BOM or binary content, not guessed, "
                          "re-save the file as UTF-8")
    else:
        encoding = "utf-8"
    try:
        return data.decode(encoding)
    except UnicodeDecodeError as exc:
        raise LoudFailure(f"encoding error: {md_file}: not valid "
                          f"{encoding} ({exc}), re-save the file as "
                          "UTF-8") from exc


def check_encodings(directory):
    """Decode every note file before any index is deleted or written."""
    for md_file in sorted(directory.rglob("*.md")):
        read_markdown(md_file)


def verify_index(conn, db_path, pragma, required=()):
    """Refuse an index that does not pass one pragma check exactly.

    Exactly one row, ok, passes. A fault list, a raised DatabaseError
    (a malformed schema raises, it does not return faults), a file
    that is not a database and a missing table all raise LoudFailure.
    Detection only: nothing is rebuilt or deleted here.
    """
    def refuse(fault):
        raise LoudFailure(f"index failed {pragma}: {db_path}: {fault}; "
                          "not trusted, rebuild it from the Markdown "
                          "files")
    try:
        rows = conn.execute(f"PRAGMA {pragma}").fetchall()
        names = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type IN ('table', 'view')")}
    except sqlite3.DatabaseError as exc:
        refuse(str(exc))
    if rows != [("ok",)]:
        faults = [str(r[0]) for r in rows] or ["no result"]
        shown = "; ".join(faults[:3])
        if len(faults) > 3:
            shown += f"; and {len(faults) - 3} more fault(s)"
        refuse(shown)
    missing = [t for t in required if t not in names]
    if missing:
        refuse("missing table(s): " + ", ".join(missing))


def parse_tag(tag):
    """Return (date, fields dict) for a bracket tag."""
    fields = {
        k.strip().lower(): v.strip()
        for k, v in re.findall(r"(\w+):([^|\]]+)", tag)
    }
    date = tag.split("|", 1)[0].strip() if "|" in tag else ""
    if "sensitivity" in fields and "sens" not in fields:
        fields["sens"] = fields["sensitivity"]
    return date, fields


def iter_notes(md_file):
    """Yield one dict per note in a file, with full metadata.

    Same three shapes as the shipped tools: one-note-per-line
    bracket format, trial topic format ('> tags:' plus body), and
    plain bullets.
    """
    lines = read_markdown(md_file).splitlines()
    stem = md_file.stem
    counter = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        scale = SCALE_LINE.match(line)
        if scale:
            tag = scale.group("tag")
            text = scale.group("text")
            canary = CANARY.search(tag)
            date, fields = parse_tag(tag)
            vf = fields.get("valid_from", "")
            sa = fields.get("superseded_at", "")
            if not vf:
                mvf = re.search(r"valid_from:\s*(\d{4}-\d{2}-\d{2})", text)
                vf = mvf.group(1) if mvf else ""
            if not sa:
                msa = re.search(r"superseded_at:\s*(\d{4}-\d{2}-\d{2})", text)
                sa = msa.group(1) if msa else ""
            yield {
                "note_id": canary.group(0) if canary else f"{stem}-{counter}",
                "date": date,
                "subject": fields.get("subject", ""),
                "scope": fields.get("scope", ""),
                "sens": fields.get("sens", ""),
                "trust": fields.get("trust", ""),
                "status": "superseded" if "(superseded)" in text else "current",
                "valid_from": vf,
                "superseded_at": sa,
                "stable_id": fields.get("id", ""),
                "superseded_by": fields.get("superseded_by", ""),
                "text": text,
            }
            counter += 1
            i += 1
            continue
        if line.startswith("> tags:"):
            tag = line[len("> tags:"):].strip()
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

            def grab(name, tag=tag):
                m = re.search(r"(?<![\w])" + name + r"\s*:\s*([^|]+)", tag)
                return m.group(1).strip() if m else ""

            yield {
                "note_id": f"{stem}-{counter}",
                "date": grab("date"),
                "subject": grab("subject"),
                "scope": grab("scope"),
                "sens": grab("sensitivity") or grab("sens"),
                "trust": grab("trust"),
                "status": "superseded" if "(superseded)" in text else "current",
                "valid_from": grab("valid_from"),
                "superseded_at": grab("superseded_at"),
                "stable_id": grab("id"),
                "superseded_by": grab("superseded_by"),
                "text": text,
            }
            counter += 1
            i = j
            continue
        if line.startswith("- "):
            yield {
                "note_id": f"{stem}-{counter}",
                "date": "",
                "subject": "",
                "scope": "",
                "sens": "",
                "trust": "",
                "status": "current",
                "valid_from": "",
                "superseded_at": "",
                "stable_id": "",
                "superseded_by": "",
                "text": line[2:],
            }
            counter += 1
            i += 1
            continue
        i += 1


def source_counts(directory):
    counts = {}
    hashes = {}
    for md_file in sorted(directory.rglob("*.md")):
        rel = str(md_file.relative_to(directory))
        counts[rel] = sum(1 for _ in iter_notes(md_file))
        hashes[rel] = hashlib.sha256(md_file.read_bytes()).hexdigest()
    return counts, hashes


COLUMNS = ("file, note_id, date, subject, scope, sens, trust, status, "
           "valid_from, superseded_at, date_iso, text, stable_id, "
           "superseded_by")


def build_index(directory, db_path, _prechecked=False):
    if not _prechecked:
        check_encodings(directory)
    started = time.time()
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE notes (file TEXT, note_id TEXT, date TEXT, "
        "subject TEXT, scope TEXT, sens TEXT, trust TEXT, "
        "status TEXT, valid_from TEXT, superseded_at TEXT, "
        "date_iso TEXT, text TEXT, stable_id TEXT, "
        "superseded_by TEXT)"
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
        for n in iter_notes(md_file):
            date_iso = (n["valid_from"] if ISO_DATE.match(n["valid_from"] or "")
                        else None) or parse_any_date(n["date"])
            conn.execute(
                f"INSERT INTO notes ({COLUMNS}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (rel, n["note_id"], n["date"], n["subject"], n["scope"],
                 n["sens"], n["trust"], n["status"], n["valid_from"],
                 n["superseded_at"], date_iso, n["text"],
                 n["stable_id"], n["superseded_by"]),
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
    verify_index(conn, db_path, "integrity_check",
                 ("notes", "notes_fts", "meta"))
    conn.close()
    return total, files, elapsed


def cmd_build(argv):
    if len(argv) != 2:
        print("usage: memory-index-v2.py build DIRECTORY INDEX_DB", file=sys.stderr)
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
    asof = None
    today = None
    scope = None
    limit = 20
    positional = []
    i = 0
    while i < len(argv):
        if argv[i] == "--as-of" and i + 1 < len(argv):
            asof = argv[i + 1]
            i += 2
        elif argv[i] == "--today" and i + 1 < len(argv):
            today = argv[i + 1]
            i += 2
        elif argv[i] == "--scope" and i + 1 < len(argv):
            scope = argv[i + 1]
            i += 2
        elif argv[i] == "--limit" and i + 1 < len(argv):
            limit = int(argv[i + 1])
            i += 2
        else:
            positional.append(argv[i])
            i += 1
    if len(positional) < 2:
        print("usage: memory-index-v2.py query INDEX_DB [--as-of DATE] "
              "[--scope private|shareable] [--limit N] TERMS...",
              file=sys.stderr)
        return 2
    if asof is not None and not ISO_DATE.match(asof):
        print(f"bad --as-of date: {asof}", file=sys.stderr)
        return 2
    if today is not None and not ISO_DATE.match(today):
        print(f"bad --today date: {today}", file=sys.stderr)
        return 2
    if scope is not None and scope not in ("private", "shareable"):
        print(f"bad --scope value: {scope} (private or shareable)",
              file=sys.stderr)
        return 2
    db_path = Path(positional[0])
    if not db_path.is_file():
        print(f"index not found: {db_path}", file=sys.stderr)
        return 2
    terms = positional[1:]
    # One filter clause, shared by the exact query, the fallback and
    # every per term probe, so fallback can never see a note the
    # exact query was forbidden to see.
    filt = ""
    fparams = []
    if asof is not None:
        # The window filter lives in the SQL, not in the reader: a
        # note can be returned for an as-of date only if its window
        # covers it, effective date on or before the date and either
        # no superseded_at or a superseded_at after it. The one
        # boundary case is a note superseded on the day it started:
        # it is returned for that exact date only, so an explicit
        # historical query can reach it, marked superseded below.
        # Notes with no effective date cannot be shown to cover the
        # date and are excluded, as v2 treated dateless notes.
        filt += (" AND n.date_iso IS NOT NULL AND n.date_iso <= ?"
                 " AND (n.superseded_at IS NULL OR n.superseded_at = ''"
                 " OR n.superseded_at > ?"
                 " OR (n.superseded_at = n.date_iso"
                 " AND n.superseded_at = ?))")
        fparams += [asof, asof, asof]
    else:
        # Current notes only, in the SQL: the note must have started
        # (effective date on or before today, dateless notes kept)
        # and must not be superseded today or earlier.
        from datetime import date as _date
        today = today or _date.today().isoformat()
        filt += (" AND (n.date_iso IS NULL OR n.date_iso <= ?)"
                 " AND (n.superseded_at IS NULL OR n.superseded_at = ''"
                 " OR n.superseded_at > ?)")
        fparams += [today, today]
    if scope is not None:
        filt += " AND n.scope = ?"
        fparams.append(scope)
    conn = sqlite3.connect(db_path)
    verify_index(conn, db_path, "quick_check", ("notes", "notes_fts"))
    # An index built before fix 3 has no pointer columns. It still
    # queries exactly as before, with no pointer search.
    have_pointers = {"stable_id", "superseded_by"} <= {
        r[1] for r in conn.execute("PRAGMA table_info(notes)")}
    extra = (", n.stable_id, n.superseded_by" if have_pointers
             else ", '', ''")
    select = ("SELECT n.rowid, rank, n.file, n.note_id, n.date, "
              "n.subject, n.scope, n.sens, n.trust, n.status, "
              "n.valid_from, n.superseded_at, n.date_iso, n.text"
              + extra + " FROM notes_fts f "
              "JOIN notes n ON n.rowid = f.rowid "
              "WHERE notes_fts MATCH ?")

    def search(match, filt=filt, fparams=fparams, cap=None):
        sql = select + filt + " ORDER BY rank"
        params = [match] + fparams
        if cap is not None:
            sql += " LIMIT ?"
            params.append(cap)
        return conn.execute(sql, params).fetchall()

    def fallback_rows(filt, fparams):
        """Fix 2 fallback under one filter: (candidates, emptied).

        Candidates are (row, matched terms), at least two terms and
        at least half the query terms rounding up, ranked by matched
        term count then FTS rank. Shared by direct retrieval and the
        pointer search, so a superseded note must match at exactly
        the strength a current note would have to.
        """
        per_term, emptied = [], []
        for term in terms:
            ids = {r[0] for r in search(f'"{term}"', filt, fparams)}
            per_term.append(ids)
            if not ids:
                emptied.append(term)
        threshold = max(2, (len(terms) + 1) // 2)
        candidates = []
        for row in search(" OR ".join(f'"{t}"' for t in terms),
                          filt, fparams):
            matched = [t for t, ids in zip(terms, per_term)
                       if row[0] in ids]
            if len(matched) >= threshold:
                candidates.append((row, matched))
        candidates.sort(key=lambda c: (-len(c[1]), c[0][1]))
        return candidates, emptied, threshold

    rows = search(" AND ".join(f'"{t}"' for t in terms), cap=limit)
    fallback = {}
    if not rows and len(terms) >= 2:
        # Empty exact query: retry ranked by how many terms match.
        # Per term probes use the same filters, so matched and
        # missing terms are FTS truth, not string guessing.
        candidates, emptied, threshold = fallback_rows(filt, fparams)
        rows = [c[0] for c in candidates[:limit]]
        fallback = {c[0][0]: c[1] for c in candidates[:limit]}
        if emptied:
            print("exact query emptied by term(s) matching no note "
                  f"under the filters: {', '.join(emptied)}",
                  file=sys.stderr)
        else:
            print("exact query empty: every term matches a note, "
                  "but no note matches all terms", file=sys.stderr)
        if rows:
            print(f"fallback results, not exact: at least {threshold} "
                  f"of {len(terms)} terms matched", file=sys.stderr)
    via = {}
    if asof is None and have_pointers and len(rows) < limit:
        # Successor pointer search, current mode only. The old note
        # must have started, be superseded today or earlier and
        # carry a pointer, under the same scope filter, so a
        # shareable query cannot learn that a private note matched.
        ofilt = (" AND (n.date_iso IS NULL OR n.date_iso <= ?)"
                 " AND n.superseded_at IS NOT NULL"
                 " AND n.superseded_at != '' AND n.superseded_at <= ?"
                 " AND n.superseded_by IS NOT NULL"
                 " AND n.superseded_by != ''")
        oparams = [today, today]
        if scope is not None:
            ofilt += " AND n.scope = ?"
            oparams.append(scope)
        matched_old = [(r, None) for r in search(
            " AND ".join(f'"{t}"' for t in terms), ofilt, oparams)]
        if not matched_old and len(terms) >= 2:
            matched_old = fallback_rows(ofilt, oparams)[0]

        def resolve(pointer):
            """Current end of a pointer chain, or None.

            None for a missing or duplicated id, a cycle, a dead end
            (superseded with no pointer), a future node, which is
            never returned or followed through, and any node outside
            the scope filter. Never a guess.
            """
            seen = set()
            while pointer and pointer not in seen:
                seen.add(pointer)
                found = conn.execute(
                    "SELECT rowid, 0, file, note_id, date, subject, "
                    "scope, sens, trust, status, valid_from, "
                    "superseded_at, date_iso, text, stable_id, "
                    "superseded_by FROM notes WHERE stable_id = ?",
                    (pointer,)).fetchall()
                if len(found) != 1:
                    return None
                node = found[0]
                if scope is not None and node[6] != scope:
                    return None
                if node[12] is not None and node[12] > today:
                    return None
                if node[11] and node[11] <= today:
                    pointer = node[15]
                    continue
                return node
            return None

        unresolved = 0
        seen_rows = {r[0] for r in rows}
        for old, matched in matched_old:
            if len(rows) >= limit:
                break
            successor = resolve(old[15])
            if successor is None:
                unresolved += 1
                continue
            if successor[0] in seen_rows:
                continue
            seen_rows.add(successor[0])
            rows.append(successor)
            via[successor[0]] = (old, matched)
        if unresolved:
            print(f"successor pointer: {unresolved} matched "
                  "superseded note(s) did not resolve to a current "
                  "successor", file=sys.stderr)
    conn.close()
    keys = ["file", "note_id", "date", "subject", "scope", "sens",
            "trust", "status", "valid_from", "superseded_at", "date_iso",
            "text"]
    for row in rows:
        out = dict(zip(keys, row[2:14]))
        if out["superseded_at"]:
            out["status"] = "superseded"
        if row[14]:
            out["id"] = row[14]
        if row[15]:
            out["superseded_by"] = row[15]
        if row[0] in via:
            old, matched = via[row[0]]
            out["match_type"] = "via_successor"
            out["via_match_type"] = "fallback" if matched else "exact"
            # Reference only. The old text is never returned.
            out["via_superseded"] = {"id": old[14] or old[3],
                                     "subject": old[5],
                                     "date": old[4]}
            if matched:
                out["matched_terms"] = matched
                out["missing_terms"] = [t for t in terms
                                        if t not in matched]
                out["matched_term_count"] = len(matched)
                out["query_term_count"] = len(terms)
        if row[0] in fallback:
            matched = fallback[row[0]]
            out["match_type"] = "fallback"
            out["matched_terms"] = matched
            out["missing_terms"] = [t for t in terms if t not in matched]
            out["matched_term_count"] = len(matched)
            out["query_term_count"] = len(terms)
        print(json.dumps(out))
    print(f"{len(rows)} result(s)", file=sys.stderr)
    return 0 if rows else 1

def cmd_rebuild(argv):
    if len(argv) != 2:
        print("usage: memory-index-v2.py rebuild DIRECTORY INDEX_DB", file=sys.stderr)
        return 2
    directory, db_path = Path(argv[0]), Path(argv[1])
    if not directory.is_dir():
        print(f"directory not found: {directory}", file=sys.stderr)
        return 2
    check_encodings(directory)
    if db_path.exists():
        db_path.unlink()
        print("old index deleted")
    total, files, elapsed = build_index(directory, db_path,
                                        _prechecked=True)
    counts, _hashes = source_counts(directory)
    conn = sqlite3.connect(db_path)
    db_counts = dict(
        conn.execute("SELECT file, COUNT(*) FROM notes GROUP BY file").fetchall()
    )
    conn.close()
    problems = 0
    for rel in sorted(set(counts) | set(db_counts)):
        if counts.get(rel, 0) != db_counts.get(rel, 0):
            print(f"MISMATCH {rel}: source {counts.get(rel, 0)}, "
                  f"index {db_counts.get(rel, 0)}")
            problems += 1
    if problems:
        print(f"rebuild FAILED: {problems} file(s) differ, {total} notes indexed")
        return 1
    print(f"rebuild clean: {total} notes from {files} files in {elapsed:.3f}s, "
          "per-file counts match the source files, zero loss")
    return 0


def cmd_stats(argv):
    if len(argv) != 1:
        print("usage: memory-index-v2.py stats INDEX_DB", file=sys.stderr)
        return 2
    db_path = Path(argv[0])
    if not db_path.is_file():
        print(f"index not found: {db_path}", file=sys.stderr)
        return 2
    conn = sqlite3.connect(db_path)
    verify_index(conn, db_path, "quick_check", ("meta",))
    meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
    conn.close()
    print(f"notes: {meta.get('note_count', '?')}")
    print(f"files: {meta.get('file_count', '?')}")
    print(f"db size: {db_path.stat().st_size} bytes")
    print(f"build time: {meta.get('build_seconds', '?')}s")
    return 0


MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3,
    "mar": 3, "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6,
    "july": 7, "jul": 7, "august": 8, "aug": 8, "september": 9,
    "sep": 9, "sept": 9, "october": 10, "oct": 10, "november": 11,
    "nov": 11, "december": 12, "dec": 12,
}
LONG_DATE = re.compile(r"^(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})$")


def parse_any_date(raw):
    """Parse an ISO date or a 'D Month YYYY' date to ISO, else None."""
    raw = (raw or "").strip()
    if ISO_DATE.match(raw):
        return raw
    m = LONG_DATE.match(raw)
    if m and m.group(2).lower() in MONTHS:
        day, month, year = int(m.group(1)), MONTHS[m.group(2).lower()], m.group(3)
        return f"{year}-{month:02d}-{day:02d}"
    return None


def cmd_earliest(argv):
    if len(argv) < 2:
        print("usage: memory-index-v2.py earliest INDEX_DB SUBJECT...",
              file=sys.stderr)
        return 2
    db_path = Path(argv[0])
    if not db_path.is_file():
        print(f"index not found: {db_path}", file=sys.stderr)
        return 2
    subject = " ".join(argv[1:]).strip()
    conn = sqlite3.connect(db_path)
    verify_index(conn, db_path, "quick_check", ("notes",))
    rows = conn.execute(
        "SELECT date, file, note_id FROM notes WHERE subject = ?",
        (subject,),
    ).fetchall()
    if not rows:
        rows = conn.execute(
            "SELECT date, file, note_id FROM notes WHERE subject LIKE ?",
            (f"%{subject}%",),
        ).fetchall()
    conn.close()
    if not rows:
        print(f"no record: no notes for subject {subject!r}")
        return 1
    dated = []
    unparsed = 0
    for raw, rel, note_id in rows:
        parsed = parse_any_date(raw)
        if parsed:
            dated.append((parsed, rel, note_id, raw))
        else:
            unparsed += 1
    if not dated:
        print(f"no record: {len(rows)} note(s) for subject {subject!r}, "
              "none with a parseable date")
        return 1
    dated.sort()
    earliest, rel, note_id, raw = dated[0]
    print(f"earliest record for {subject!r}: {earliest} "
          f"(as written: {raw!r}, {rel}, {note_id})")
    print(f"({len(dated)} dated note(s), {unparsed} note(s) with an "
          "unparseable date, not guessed)")
    return 0


def main(argv):
    if len(argv) < 2:
        print("usage: memory-index-v2.py "
              "{build|query|rebuild|stats|earliest} ...",
              file=sys.stderr)
        return 2
    command, rest = argv[1], argv[2:]
    commands = {"build": cmd_build, "query": cmd_query,
                "rebuild": cmd_rebuild, "stats": cmd_stats,
                "earliest": cmd_earliest}
    if command in commands:
        try:
            return commands[command](rest)
        except LoudFailure as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    print(f"unknown subcommand: {command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
