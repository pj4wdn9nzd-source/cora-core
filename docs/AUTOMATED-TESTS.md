# Automated tests and the index query fixes, 10 to 11 December 2026

An external review of this repository found a real bug and an evidence gap. The bug: a normal query in `tools/memory-index-v3.py` excluded notes that had been superseded, but never checked whether a note had started yet. A note with `valid_from: 2099-01-01` came back as current. The gap: the repository carried records of custom test campaigns, but no conventional test suite, no committed fixture and no CI.

## The fix

The normal query now requires, in the SQL, that a note has started and has not been superseded. A note whose effective date is after today is excluded. Dateless notes are kept. A malformed `valid_from` no longer becomes a fake effective date. Today can be injected with `--today YYYY-MM-DD` so date boundaries can be tested without waiting for the calendar, and a bad value is rejected. Historical `--as-of` queries keep their previous behaviour.

The bug was reproduced on the unmodified tool before the fix was written, and the same query returns no result after it. The regression case stays in the suite.

## Same day supersession, 10 December 2026

A later test found a second window fault. A note superseded on the day it started had an empty validity window, so no query could return it at any date, current or historical. The note and its pointer survived in the files, but the index could not surface them.

The fix is one boundary case in the as-of SQL, with no schema change, no time component and no note rewriting. Current queries are unchanged and still exclude the old note. An explicit `--as-of` that exact date returns it, marked superseded, alongside its successor when the query matches both. As-of before or after that date does not return it, so a later date is represented by the successor only. Date granularity only: that date shows both states, marked, rather than ordering them by time. A reversed window, superseded before it started, is not this boundary case and is not fixed here.

## Empty query fallback and scope filter, 11 December 2026

The exact query ANDs every term, so one absent term used to return nothing, and terms split across two notes could never match. Exact results are unchanged. Fallback runs only when the exact query is empty and the query has at least two terms.

One SQL filter clause is shared by the exact query, the fallback and every per term probe, so fallback cannot see a note the exact query was forbidden to see. In current mode it cannot surface future or superseded notes, and that case is tested explicitly. A fallback note must match at least two terms and at least half the query terms, rounding the half up. That threshold was written down on principle before scoring and was not tuned after. Rows are ranked by matched term count, then full text rank, labelled `match_type: fallback`, and carry matched and missing terms. Stderr names the terms that matched no note under the filters, or says every term matches a note but no note matches all, and labels the results as not exact.

Scope is a tag column, not full text, so searching for the word private never worked as a scope query. `--scope private` or `--scope shareable` filters on the tag column, in exact and fallback modes. Any other value is a usage error.

The risk, plainly: a fallback half match is a candidate, not evidence. A question with no answer in the notes can still return weak labelled candidates, and a careless reader could build an invented answer on one. Reader procedure must check that the note text itself supports the answer. An exact query that returns one note can also still be incomplete when a second note was needed, because fallback only runs on empty. That shape is not fixed here.

## Successor pointer, 11 December 2026

A superseded stamp stops a stale note being returned, but on its own it cannot fetch the note that replaced it. A query often carries the old note's words rather than the new note's, so the result can be silence where a current answer exists in the files.

The fix adds two optional tag fields, parsed from the tag only, never from note text. `id` is a stable, unique, immutable id assigned at write time; the tool never invents one, because a positional or content derived id rots on the next edit above it. `superseded_by` on a superseded note names the id of its immediate successor. One pointer, not a list.

In current mode only, direct retrieval runs first and unchanged. The tool then searches started, superseded, pointed notes independently, with the same scope filter, the same exact then fallback logic and the same fallback threshold, which is not lowered for pointers. The fallback level match is the point: queries that only partly match the old note are the common case, and an exact only pointer would move almost nothing. Each match is resolved through its pointer chain to the current end and appended labelled `match_type: via_successor`, with how the old note matched and the old note id, subject and date as a reference. The old text is never returned. Direct results keep their order and first claim on the limit, the limit applies to the total, and duplicates are dropped.

Cycles, missing or duplicated ids, dead ends and future successors resolve to nothing and are counted on stderr. A future successor is never returned or followed through. A scope filter must match the old note, every chain node and the successor, so a shareable query cannot learn that a private note matched. Same day supersession works. As-of queries are completely unchanged, with no pointer search, because pointers answer what is current now, not what was true then.

Backward compatible both ways. Notes without the fields produce the same output as before, an old database with no pointer columns still queries, and a new database keeps every old column. Landing the tool without writing any ids or pointers changes no answer; the gain arrives only as pointers are written.

Reader procedure, corrected alongside this fix: a fallback row is a candidate to judge on its own content, not evidence to trust blindly and not a row to ignore. Use it only where its text supports the answer. A via_successor row means the query matched a superseded note and this is its current successor; the successor text is the evidence, and the old claim must not be reconstructed from the question.

The risks, plainly. A wrong pointer is a retrieval fault with authority, because the tool presents the successor as current, so pointer writing needs the same care as stamps. A note replaced by several notes at once needs a writer decision. Direct first claim on the limit can crowd out a successor row when direct results fill it. Pointer search fetches all exact or fallback superseded candidates before resolving, fine at personal scale and not measured at large scale. A query that matches neither the old note nor the new one is untouched by stamps and pointers alike.

## Core gate version 2 and the pointer checker, 11 December 2026

See `docs/WRITE-TIME-IDS-AND-QUERY-ROUTE.md` for the mechanism, the
write-time id rule, and two recorded no results, an automatic query
route that failed its abstention bar and an extraction test that does
not support auto-landing. The automatic route was not landed. A later
narrow, opt-in form was tested separately with readers. See
`docs/NARROW-QUERY-ROUTE.md`.

## Narrow query route, 11 December 2026

`tools/narrow-query-route.py` is an opt-in reader helper, not a new
default retrieval path and not a change to `tools/memory-index-v3.py`.
It may add at most 6 notes labelled `candidate` only where a baseline
index packet holds 0 or 1 note. Two or more baseline notes return the
packet unchanged and no candidate query runs. Every candidate query
goes through the index tool, so current windows, scope filters and
successor pointers keep their meaning. Current queries only, no
expansion or synonyms, and a baseline row outside a requested scope
is refused. Candidates are to judge on their own content. Related
material is not the absent fact. Evidence, the exact procedure and
the limits, including a bar met exactly, are in
`docs/NARROW-QUERY-ROUTE.md`.

## Index integrity, encoding and the operating rules guard, 11 December 2026

A derived index that is corrupt must not answer as if it were sound,
and a note file that cannot be decoded exactly must not build as
silence. `tools/memory-index-v3.py` read commands run a quick
structural check plus a schema check before any result. Build and
rebuild run the fuller integrity check before reporting success.
Corrupt, truncated, empty and non database indexes are refused with
one named error and no results. Nothing is auto rebuilt or deleted.

Encoding is preflight checked over every note file before any index
is deleted or written. UTF-8 and byte order marked UTF-16 decode
exactly. UTF-32, invalid UTF-8, a NUL byte with no byte order mark
and truncated UTF-16 are named errors, so a bad file leaves the
previous index byte identical. Normal UTF-8 output is unchanged,
checked byte for byte against the unmodified tool on synthetic data.
The per query check is a linear page scan: on synthetic data it added
2.3 ms at a small personal scale and 34.3 ms at 20,000 notes, medians
of 15 alternating runs. At a much larger scale that cost would need
revisiting.

`tools/agents-guard.py` is warn only. Always loaded operating rules
refill one justified bullet at a time, so it warns over 5,000 bytes
total or 1,300 bytes a bullet block, continuations included, and on
the core gate detail patterns. No write path, no hook, exit 0 under
warnings. A stale short bullet passes it clean.

The version 2 fallback code is untouched, because touching the
fallback is what a fallback is not for. It now has a smoke suite
only, and its known limits are recorded in the test docstring: no
integrity check, and silent encoding handling.

Chain end, shadow detector and proposer queue lessons from the same
stretch are in `docs/CHAIN-SHADOW-AND-QUEUE-LESSONS.md`, generic
text only. What each mechanism can and cannot enforce is in
`docs/ENFORCEMENT.md`.

## The suite

Standard library `unittest` only, no new dependencies. Run it from the repository root:

```text
python3 -m unittest discover -s tests -v
```

The fixture in `fixtures/notes/` is invented data only, and the newer cases build their own invented notes inside the tests. One hundred and thirty nine tests cover:

- Index boundaries: starts today, starts tomorrow, the 2099 regression, superseded today, superseded tomorrow, dateless, malformed date, as-of historical, as-of not yet started, torn note not indexed, scope metadata carried, rebuild with zero loss.
- Core gate: at the 13,000 byte ceiling, over it, and a rejected apply leaving the target file unchanged. Version 2 adds the 340 byte bullet cap at and over its boundary, the six banned project detail patterns, an em dash case, and dates and invented names that must not trip the patterns.
- Pointer checker: a clean chain, a stamped unpointed note as a warning only, dangling, duplicate, cycle, self pointer, pointer on an unstamped note, a stamped dead end, malformed ids, a scope mismatch along a chain, and no ids at all staying clean.
- Classification checker and quarantine doctor: clean cases, deliberate failures, and known blind spots written as tests.
- Combined gate, lesson gate, skim and hash check: a clean case and a deliberate failure for each.
- Local SQLite machinery cases built inside the tests: a deliberately corrupted index detected and rebuilt from Markdown, multiline and JSON bearing notes, and UTF-8 indexing.
- Index integrity and encoding: corrupt, truncated, empty and non database indexes refused by every read command, a corrupt index rebuilding clean from Markdown, byte order marked UTF-16 decoded, and UTF-32, invalid UTF-8, BOM-less NUL bytes and truncated UTF-16 refused by name with the previous index untouched.
- Operating rules guard: clean and boundary sizes, a wrapped bullet not evading the count, every detail pattern class, operating numbers not firing, and warn only exit behaviour with the file untouched.
- Version 2 fallback smoke tests: build, query with metadata, as-of, earliest, stats, rebuild with zero loss, and exit codes.
- Same day supersession: reachable as-of that date marked superseded, alongside the successor, excluded from current that day and after, excluded as-of before and after, and later, future, dateless and malformed cases unchanged.
- Successor pointer: basic pointer with the old text absent, fallback strength match, threshold not lowered, chains, cycles, missing and duplicated ids, future successor never leaked, scope on old note, chain and successor, same day, dedupe, limit with direct first claim, as-of unchanged, no pointer unchanged, topic tag format, and an old database with no pointer columns. One sandbox byte comparison against an uncommitted previous tool copy is in self contained form here, checking the no fields shape and the old schema directly.
- Narrow query route: fires on empty and on one baseline note with the baseline first and no duplicate, two notes unchanged, scope both ways and a baseline outside scope refused, at most 6 added, two concepts in one clause, via successor date only with no old text, future and unpointed superseded notes excluded, common terms discarded, baseline parsing, and no synonyms.
- Empty query fallback: exact results unchanged with no fallback fields, labelling with matched and missing terms, no future or superseded notes through current fallback, the two and half threshold, ranking, terms split across two notes, the scope filter, and unknown scope rejected.

CI is running. The workflow in `.github/workflows/tests.yml` runs the suite on push and on pull request, on Ubuntu with Python 3.12. It was added by the repository owner on 10 December 2026, after the GitHub App used to push this branch was refused workflow files with a 403. The first runs that day, one for the push and one for the pull request, both passed with all 30 tests then in the suite run and OK.

## Blind spots, shown rather than hidden

- The index can filter on scope when `--scope` is given. It does not act on scope by default, so scope handling still depends on the gates and on procedure.
- The classification checker cannot catch a misclassification that contains no listed phrase.
- The quarantine doctor trusts a note's own tag. The checker is the content gate, with the limit above.
- The quick structural check does not verify full text content against the notes table, and no pragma checks semantics or staleness. A structurally sound index built from stale Markdown passes. Module callers get a named exception rather than the clean command line error.
- The version 2 index fallback has a smoke suite only. It still has no integrity check and silent encoding handling.
- The operating rules guard checks sizes and phrases only, is warn only, and is wired to no hook.
- The narrow route is narrow by packet size, not necessarily rare. Where a baseline is thin most of the time it fires often. It is not tested for as-of queries or for baseline packets built by a different tool, and a candidate label necessarily shows that it fired.
- Pointers are only as good as the ids and pointers a writer records. The index does not invent ids or detect supersession, and the pointer checker checks shape, not whether a pointer names the right successor. A stale chain end is fetched faithfully.

## Limits

These tests check tool behaviour on a small invented fixture. They say nothing about memory judgement, real personal facts, or behaviour in a live session. The SQLite cases in this suite are local substitutes created by the tests. No external database files are committed here, and none are claimed as tested by this suite. The wider campaign record and its limits stay in `docs/TESTING.md`. Without a runtime hook, procedure still matters, and this suite does not change that.
