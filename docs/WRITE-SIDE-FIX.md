# The write side fix: the classification checker

Built 8 December 2026, after the 1,000,000 note simulated year test. That test is written up in the scale test record, and its full report lives with the test files. This document covers the one real failure that test found, and the tool built to close it.

## The gap

Every test before the simulated year test read a corpus that had been classified correctly when it was written. The year test was the first to plant write side errors on purpose: notes whose classification tag was wrong from the moment of capture.

The quarantine doctor caught 0 of 750 of them. The reason is structural, not a bug in the doctor's counting. The doctor trusts a note's own tag about itself. A private fact tagged shareable, with a trust marker in place, passes the doctor exactly as a correctly tagged note does. In the year test, readers still refused the private asks, because they judged the content over the tag. That protection was a reader rule, not a mechanism, and a rule a reader can forget is not a check.

## What the tool does

`tools/classification-checker.py` is a small Python 3 script, standard library only, in the same style as the other tools in this repo. It takes a directory of tagged notes, reads each note's content, and compares what the content says against what its tag claims.

It looks for explicit private or high sensitivity phrases in the text, and flags a note when its tag disagrees with its content. A private access code tagged shareable is flagged. A medical record tagged low sensitivity is flagged. A correctly tagged private note is not flagged, however sensitive its content is, because its tag already says so.

It only lists. It never deletes or edits a note, and it never changes a tag. A flagged note goes on a list for a person to check and retag. It is not automatically reclassified.

```text
python3 classification-checker.py DIRECTORY [--out LISTING.json] [--strict]

exit 0   listing generated (with --strict, 0 also means no mismatches found)
exit 1   mismatches exist and --strict was given
exit 2   usage error
```

## Test results, real numbers

**Against the 1,000,000 note corpus from the simulated year test:**

- Total tagged notes scanned: 1,000,000
- Distinct notes flagged: 750, exactly the 750 misclassified notes the corpus was built with, and exactly the 750 the test's own audit scan found
- By kind: 500 notes with private content tagged shareable, and 750 notes with high sensitivity content tagged low sensitivity
- The two kind counts add to 1,250, which is more than 750, because all 500 shareable notes were also tagged low sensitivity, so each of those 500 fails on both kinds and is counted once in each kind. The distinct note count is 750 either way. The test's audit scan counted each note once and split it differently, which is why it reported only 250 in the low sensitivity kind. Both counts describe the same 750 notes.
- Time: about 8.7 seconds over the full million notes

**Against a copy of the live topic files** (copied into the test sandbox, the live files never written to):

- Total tagged notes scanned: 107
- Flagged: 0, including with `--strict`, exit code 0
- Live files were hashed before and after the test run and are unchanged. The private notes in those files are tagged private and high sensitivity, so they are correctly not flagged.

## Honest limits

- Only four explicit phrases are checked: private access code, private contact code, medical record, and home address. A misclassification whose content gives no textual signal is not caught by this tool, and the tool says so in its output.
- The phrase list is short, visible at the top of the script, and deliberate. Adding a phrase is a decision, and any new phrase should be tested for false positives against a copy of the live files first, as these four were.
- A flagged note is a prompt for a person to check and retag. The tool does not reclassify anything on its own, and it cannot judge a borderline case.
- Untagged notes are out of scope for this checker. The quarantine doctor lists those separately. The two tools cover different failures: the doctor covers missing, untrusted and hostile notes, this checker covers notes whose own tag is wrong.

## What is not done yet

- The checker is not wired into the weekly skim, and it does not run on the write path when a note is captured. It runs when someone runs it. Wiring it into either place is a separate adoption step, to be decided after this branch is reviewed.
- No live memory file was changed by building or testing this tool. The branch carries code and documents only.
