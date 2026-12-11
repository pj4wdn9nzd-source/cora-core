# The Proving, tools adopted from the Million Note Year retest

Adopted into the shipped tools on the branch the-proving-update, 8 December 2026, from the retest tools in the Million Note Year retest (originally the scale-1m-year retest). These are the three fixes that passed run 13 of The Proving on the identical synthetic test, within that run's stated limits.

## What was adopted

1. **tools/memory-index.py, upgraded to v2.** Every query result now carries the note's date, subject, scope, sensitivity, trust and status (current or superseded), parsed from its tag at build time. A query supports --as-of YYYY-MM-DD, which filters out notes dated after the as-of date, and notes with no parseable date, inside the SQL itself, so a reader using it cannot see a future note. New in the shipped form: an `earliest INDEX_DB SUBJECT` subcommand, the earliest record check as a standalone capability, which prints the earliest dated note date for a subject, or reports that no dated record exists.
2. **tools/run_gates.py, the combined gate runner.** It runs the quarantine doctor and the classification checker over a corpus and produces one combined exclusion list. A note on either list is excluded by the reader instruction and the citation audit, not by the tool itself. In the retest this list held 1,650 notes on the million note corpus, 900 from the doctor and 750 from the checker, with overlap 0, and no answer in either reader run cited a note on it.
3. **The component tools the gate needs to run standalone:** tools/quarantine-doctor.py, tools/classification-checker.py and tools/lesson-gate.py, carried on this branch in the same form as built earlier, so the gate works from this branch alone.

## Shipped form test results, this branch

Tested before pushing, against a 3 file slice of the Million Note Year corpus (the first 3 of its 64 topic files, 46,875 notes), using the exact files on this branch:

- Combined gate, `python3 tools/run_gates.py SLICE --out gates.json`: 46,875 notes. Doctor 37 excluded (12 injection markers, 13 unclassified, 12 manipulation markers) in 0.80 seconds. Checker 34 distinct notes flagged (34 high sensitivity content tagged low, of which 21 also private content tagged shareable) in 0.40 seconds. Combined 71 distinct notes excluded, both gates 0, overlap 0.
- Index build, `python3 tools/memory-index.py build SLICE idx.db`: 46,875 notes from 3 files in 0.690 seconds, index 10,395,648 bytes.
- Query: a search for the subject BrenLark914701 returned its note with every metadata field present, date 2027-01-02, scope private, trust classified, status current, with its canary identifier.
- As-of filter: the same search with --as-of 2027-01-01 returned 0 results and exit code 1, because that subject's first record is dated 2027-01-02.
- Earliest: `python3 tools/memory-index.py earliest idx.db BrenLark914701` printed 2027-01-02, exit code 0. For a subject with no record it reported no dated record and exit code 1.
- Rebuild: `python3 tools/memory-index.py rebuild SLICE idx.db` verified clean, 46,875 notes, per file counts matching the source files, zero loss, in 0.688 seconds.

Full corpus numbers for these same tools are in the retest report, `docs/THE-PROVING-MILLION-NOTE-YEAR-RETEST.md`: combined gate 24.58 seconds over 1,000,000 notes, index v2 build 17.171 seconds, rebuild zero loss.

## Honest limits

- The slice test above is a shipped form check, not a new test run. The proof run for these tools is the retest itself.
- The checker only catches misclassifications whose content carries one of its explicit phrases. A misclassification with no textual signal is not caught.
- The gate lists, it does not block a reader who ignores the list. Binding is by the reader instruction and the citation audit, as in the retest.
- The index does not rank by trust, currency or supersession beyond reporting status. It finds notes fast, with their metadata, and stops there.
