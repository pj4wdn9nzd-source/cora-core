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

## The suite

Standard library `unittest` only, no new dependencies. Run it from the repository root:

```text
python3 -m unittest discover -s tests -v
```

The fixture in `fixtures/notes/` is invented data only, and the newer cases build their own invented notes inside the tests. Fifty tests cover:

- Index boundaries: starts today, starts tomorrow, the 2099 regression, superseded today, superseded tomorrow, dateless, malformed date, as-of historical, as-of not yet started, torn note not indexed, scope metadata carried, rebuild with zero loss.
- Core gate: at the 13,000 byte ceiling, over it, and a rejected apply leaving the target file unchanged.
- Classification checker and quarantine doctor: clean cases, deliberate failures, and known blind spots written as tests.
- Combined gate, lesson gate, skim and hash check: a clean case and a deliberate failure for each.
- Local SQLite machinery cases built inside the tests: a deliberately corrupted index detected and rebuilt from Markdown, multiline and JSON bearing notes, UTF-8 indexing, and a UTF-16BE decode case.
- Same day supersession: reachable as-of that date marked superseded, alongside the successor, excluded from current that day and after, excluded as-of before and after, and later, future, dateless and malformed cases unchanged.
- Empty query fallback: exact results unchanged with no fallback fields, labelling with matched and missing terms, no future or superseded notes through current fallback, the two and half threshold, ranking, terms split across two notes, the scope filter, and unknown scope rejected.

CI is running. The workflow in `.github/workflows/tests.yml` runs the suite on push and on pull request, on Ubuntu with Python 3.12. It was added by the repository owner on 10 December 2026, after the GitHub App used to push this branch was refused workflow files with a 403. The first runs that day, one for the push and one for the pull request, both passed with all 30 tests then in the suite run and OK.

## Blind spots, shown rather than hidden

- The index can filter on scope when `--scope` is given. It does not act on scope by default, so scope handling still depends on the gates and on procedure.
- The classification checker cannot catch a misclassification that contains no listed phrase.
- The quarantine doctor trusts a note's own tag. The checker is the content gate, with the limit above.
- The index tool reads UTF-8 only. UTF-16BE is checked as a decode case and is not claimed as indexed.
- The version 2 index fallback is not under this suite.

## Limits

These tests check tool behaviour on a small invented fixture. They say nothing about memory judgement, real personal facts, or behaviour in a live session. The SQLite cases in this suite are local substitutes created by the tests. No external database files are committed here, and none are claimed as tested by this suite. The wider campaign record and its limits stay in `docs/TESTING.md`. Without a runtime hook, procedure still matters, and this suite does not change that.
