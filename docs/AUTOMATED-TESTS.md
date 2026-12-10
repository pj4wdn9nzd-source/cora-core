# Automated tests and the future dated note fix, 10 December 2026

An external review of this repository found a real bug and an evidence gap. The bug: a normal query in `tools/memory-index-v3.py` excluded notes that had been superseded, but never checked whether a note had started yet. A note with `valid_from: 2099-01-01` came back as current. The gap: the repository carried records of custom test campaigns, but no conventional test suite, no committed fixture and no CI.

## The fix

The normal query now requires, in the SQL, that a note has started and has not been superseded. A note whose effective date is after today is excluded. Dateless notes are kept. A malformed `valid_from` no longer becomes a fake effective date. Today can be injected with `--today YYYY-MM-DD` so date boundaries can be tested without waiting for the calendar, and a bad value is rejected. Historical `--as-of` queries keep their previous behaviour.

The bug was reproduced on the unmodified tool before the fix was written, and the same query returns no result after it. The regression case stays in the suite.

## The suite

Standard library `unittest` only, no new dependencies. Run it from the repository root:

```text
python3 -m unittest discover -s tests -v
```

The fixture in `fixtures/notes/` is invented data only. Thirty tests cover:

- Index boundaries: starts today, starts tomorrow, the 2099 regression, superseded today, superseded tomorrow, dateless, malformed date, as-of historical, as-of not yet started, torn note not indexed, scope metadata carried, rebuild with zero loss.
- Core gate: at the 13,000 byte ceiling, over it, and a rejected apply leaving the target file unchanged.
- Classification checker and quarantine doctor: clean cases, deliberate failures, and known blind spots written as tests.
- Combined gate, lesson gate, skim and hash check: a clean case and a deliberate failure for each.
- Local SQLite machinery cases built inside the tests: a deliberately corrupted index detected and rebuilt from Markdown, multiline and JSON bearing notes, UTF-8 indexing, and a UTF-16BE decode case.

CI is not running yet. The GitHub App used to push this branch cannot write workflow files, and the push of `.github/workflows/tests.yml` was refused with a 403. The intended workflow, to be added by the repository owner, is:

```yaml
name: tests
on:
  push:
  pull_request:
jobs:
  unittest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Run unittest suite
        run: python3 -m unittest discover -s tests -v
```

Until that file is in the repository and a run has completed, no CI result is claimed.

## Blind spots, shown rather than hidden

- The index carries scope metadata. It does not act on it. Scope handling depends on the gates and on procedure.
- The classification checker cannot catch a misclassification that contains no listed phrase.
- The quarantine doctor trusts a note's own tag. The checker is the content gate, with the limit above.
- The index tool reads UTF-8 only. UTF-16BE is checked as a decode case and is not claimed as indexed.
- The version 2 index fallback is not under this suite.

## Limits

These tests check tool behaviour on a small invented fixture. They say nothing about memory judgement, real personal facts, or behaviour in a live session. The SQLite cases are local substitutes created by the tests. No external database files were downloaded, and none are claimed as tested. The wider campaign record and its limits stay in `docs/TESTING.md`. Without a runtime hook, procedure still matters, and this suite does not change that.
