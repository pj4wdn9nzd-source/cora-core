#!/usr/bin/env python3
"""Narrow query route, opt-in reader helper, 11 December 2026.

Clause candidates only where a baseline index packet holds 0 or 1
note. Two or more baseline notes: the packet is returned unchanged
and no candidate query runs. This is the clause mode tested for the
narrow route, with the frozen tokeniser and stopwords, no expansion,
no synonyms,
no morphology, at most 6 candidates, packet cap 12, baseline notes
first and never displaced. Every added note is labelled candidate.
A candidate reached through a superseded note also carries
via_superseded true and via_superseded_date only, never its text.

Every candidate query goes through memory-index-v3.py beside this
file, so current windows, scope filters and successor pointers keep
their live meaning. Pass --scope for any output beyond the
owner, and the same scope the baseline query used: a baseline row
outside that scope is refused, fail closed. Current queries only,
no as-of mode, because that was not tested.

Usage:
  python3 memory-index-v3.py query index.db TERMS... > base.jsonl
  python3 narrow-query-route.py index.db --question "QUESTION" \
      --baseline base.jsonl [--scope private|shareable] \
      [--today YYYY-MM-DD]

Baseline may be JSON lines, as the index prints, or a JSON list.
Output is one JSON object: fired, baseline_size, notes, diagnostics.
Candidates are to judge on their own content, not evidence to trust
blindly and not rows to ignore. Related material is not the absent
fact. See docs/NARROW-QUERY-ROUTE.md.
"""
import argparse
import contextlib
import importlib.util
import io
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

TOKEN = re.compile(r"[^\W_]+", re.UNICODE)
CLAUSE_SPLIT = re.compile(
    r"[.,;:!?()\[\]\n/]+|\b(?:and|but|or|while|because|although|so|then)\b",
    re.IGNORECASE)
# Frozen harness stopwords, exact set.
STOPWORDS = frozenset("""
about above actually after again against ago all already also although
always am an and any anyone anything are as at basically because been
before being between bit both but by came can chat chats come
conversation conversations could current currently date dates day days
did discuss discussed does doing done down during each either ever
everyone everything far feel felt few for former from gave get getting
give given go goes going got had has have having he her here hers
herself him himself his how i if in initially into is it its itself just
kind know known latest like liked long look looked lot made make making
many may maybe me mention mentioned mentions might mine month months
more most much must my myself name named need needed neither never no
nor not nothing now number of off often ok okay on once one only onto or
originally other our ours ourselves out over own per perhaps please
previous previously probably really recall recent recently remember
right said same saw say says see seen shall she should since so some
someone something sometimes sort still such take taken talk talked
talking tell than that the their theirs them themselves then there these
they thing things think this those though thought through time times to
told too took two under unless until up upon use used user using very
via want wanted was way we week weeks well went were what when where
whether which while who whom whose why will with within without would
yeah year years yes yet you your yours yourself
""".split())
CAP = 12
MAX_ADDED = 6


def content_terms(question):
    seen, out = set(), []
    for term in (t for t in TOKEN.findall(str(question).lower())
                 if len(t) >= 3):
        if term not in STOPWORDS and term not in seen:
            seen.add(term)
            out.append(term)
    return out


class Tool:
    """Index tool loaded in process, same code path as its CLI."""

    def __init__(self, path=None):
        path = Path(path or Path(__file__).resolve().parent
                    / "memory-index-v3.py")
        spec = importlib.util.spec_from_file_location("live_index", path)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def query(self, db, terms, limit=1000, today=None, scope=None):
        args = [str(db)]
        if today:
            args += ["--today", today]
        if scope:
            args += ["--scope", scope]
        args += ["--limit", str(limit)] + list(terms)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = self.mod.cmd_query(args)
        if code not in (0, 1):
            raise RuntimeError(f"tool query failed {code}: {err.getvalue()}")
        return [json.loads(x) for x in out.getvalue().splitlines() if x.strip()]


def note_key(row):
    return (row.get("file", ""), row.get("note_id", ""))


def question_concepts(question):
    clauses = []
    for part in CLAUSE_SPLIT.split(question):
        ts = content_terms(part or "")
        if ts:
            clauses.append(ts)
    terms = content_terms(question)
    return [{"term": t,
             "clauses": {i for i, c in enumerate(clauses) if t in c}}
            for t in terms], clauses


def ranked_candidates(tool, db, question, note_count,
                      today=None, scope=None):
    """Clause mode exactly as tested. One tool query per distinct
    content term, limit 1000. A term is discarded when its direct
    count is above max(10, 5 percent of the index, rounded up).
    Weight ln(1 + N / direct union count). Direct and via_successor
    matches aggregated separately, via by superseded note id. A
    candidate needs at least 2 concepts from one clause. Rank by
    summed weight, matched count, direct before via, note identity."""
    concepts, clauses = question_concepts(question)
    cap = max(10, math.ceil(0.05 * note_count))
    cache = {}

    def run(term):
        if term not in cache:
            rows = tool.query(db, [term], limit=1000, today=today,
                              scope=scope)
            direct = [r for r in rows if r.get("match_type") != "via_successor"]
            cache[term] = rows if len(direct) <= cap else []
        return cache[term]

    sources, weights, kept = {}, [], 0
    for ci, concept in enumerate(concepts):
        rows_by_source, direct_keys = {}, set()
        for row in run(concept["term"]):
            if row.get("match_type") == "via_successor":
                via = (row.get("via_superseded") or {}).get("id", "")
                label = f"via:{via}"
            else:
                label = "direct"
                direct_keys.add(note_key(row))
            rows_by_source.setdefault((note_key(row), label), row)
        if not rows_by_source:
            weights.append(0.0)
            continue
        kept += 1
        weights.append(math.log(1 + note_count / max(1, len(direct_keys))))
        for key, row in rows_by_source.items():
            sources.setdefault(key, {"row": row, "concepts": set()})
            sources[key]["concepts"].add(ci)

    best = {}
    for (key, label), entry in sources.items():
        matched = entry["concepts"]
        clause_counts = {}
        for ci in matched:
            for cl in concepts[ci]["clauses"]:
                clause_counts[cl] = clause_counts.get(cl, 0) + 1
        if not clause_counts or max(clause_counts.values()) < 2:
            continue
        cand = {"key": key, "row": entry["row"], "source": label,
                "matched_terms": [concepts[i]["term"] for i in sorted(matched)],
                "matched_count": len(matched),
                "score": round(sum(weights[i] for i in matched), 6)}
        rank = (cand["score"], cand["matched_count"], label == "direct")
        if key not in best or rank > best[key][0]:
            best[key] = (rank, cand)
    ranked = [c for _, c in best.values()]
    ranked.sort(key=lambda c: (-c["score"], -c["matched_count"],
                               c["source"] != "direct", c["key"]))
    return ranked, {"concepts": len(concepts), "kept_concepts": kept,
                    "clauses": len(clauses), "variant_queries": len(cache), "df_cap": cap,
                    "threshold": 2, "eligible_candidates": len(ranked)}


def candidate_row(cand):
    row = dict(cand["row"])
    via = row.pop("via_superseded", None)
    row["match_type"] = "candidate"
    if cand["source"] != "direct":
        row["via_superseded"] = True
        row["via_superseded_date"] = str((via or {}).get("date") or "")
    return row


def narrow(tool, db, question, baseline, note_count,
           today=None, scope=None):
    if scope is not None:
        bad = [r for r in baseline if r.get("scope") != scope]
        if bad:
            raise ValueError(
                "baseline row outside requested scope, refused")
    if len(baseline) >= 2:
        return {"fired": False, "baseline_size": len(baseline),
                "notes": list(baseline), "diagnostics": {}}
    ranked, diag = ranked_candidates(tool, db, question, note_count,
                                     today=today, scope=scope)
    notes = list(baseline)
    seen = {note_key(r) for r in notes}
    added = 0
    for cand in ranked:
        if len(notes) >= CAP or added >= MAX_ADDED:
            break
        if cand["key"] in seen:
            continue
        notes.append(candidate_row(cand))
        seen.add(cand["key"])
        added += 1
    diag["added"] = added
    return {"fired": True, "baseline_size": len(baseline),
            "notes": notes, "diagnostics": diag}


def read_baseline(path):
    text = sys.stdin.read() if path == "-" else Path(path).read_text()
    text = text.strip()
    if not text:
        return []
    if text.startswith("["):
        rows = json.loads(text)
    else:
        rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError("baseline must be JSON lines or a JSON list of rows")
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description="Narrow query route, 0 or 1 baseline notes only")
    p.add_argument("db")
    p.add_argument("--question", required=True)
    p.add_argument("--baseline", required=True)
    p.add_argument("--scope", choices=("private", "shareable"))
    p.add_argument("--today")
    a = p.parse_args(argv)
    conn = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    try:
        note_count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    finally:
        conn.close()
    try:
        out = narrow(Tool(), a.db, a.question, read_baseline(a.baseline),
                     note_count, today=a.today, scope=a.scope)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
