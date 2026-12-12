# Cora's Core: adoption, how a rule is earned here

A rule does not enter the Cora's Core protocol because it sounds sensible. It enters because a test failed in a way the rule would have prevented, and it stays because a retest showed it fixed that failure in that test, with no regression measured there. A retest is bounded evidence, not a guarantee in live use.

## The method

1. **Measure a failure.** A test run produces a named failure class with numbers, not an impression. The failure, its score, and its mechanism are recorded in the run report.
2. **Write the fix as a rule.** The fix is drafted to address the mechanism, not the symptom. It is added to the protocol file only with Joseph's approval.
3. **Retest on the identical test.** Same corpus, same questions, same answer key, same scoring rules, fresh readers. The only permitted change is the new rule in the reader instruction. Anything else changed would make the comparison worthless.
4. **Verdict, stated with its limits.** Resolved on this test, or not resolved. The verdict names the shapes the test covered and the shapes it did not.
5. **Date it in the protocol.** A dated note in the protocol file records the failure, the approval, the fix, and the retest result. The rules list itself is edited only by the agent who owns the protocol, never by a test run.

A fix that cannot be retested on the test that produced it is a proposal, not a rule, and is labelled as one.

## Worked example 1: Rule 9, inference check

- **Failure.** V4 test, 8 December 2026. Two note inference scored 0 of 25. Every other category was full. The mechanism was visible in the citations: every inference answer cited exactly one note. Readers retrieved the note that named the person a subject had moved in with, answered with that person's name, and never retrieved the second note, which carried the address the question had actually asked for.
- **Fix.** Rule 9: before answering, check that what was found is the same type as what was asked for. A person is not a place. If the types do not match, keep retrieving and combine notes, citing every note combined.
- **Retest.** Identical v4 corpus, questions, key and scoring, six fresh readers, Rule 9 the only change. Score 210 of 210 adjudicated, up from 185 of 210. Inference 25 of 25, up from 0 of 25. Every inference answer cited exactly two notes. No regressions in any category.
- **Verdict.** Resolved on this test. Limit stated in the report: all 25 questions share one shape, a two note chain from person to address. Other shapes remain untested and are listed for the cold exam.

## Worked example 2: Rule 10 and the Rule 4 clarification

- **Failure.** Mega test rerun, 8 December 2026, real language model readers. Two categories were worse than the deterministic run they replaced. Ambiguous dates scored 10 of 15: all five misses gave the same wrong year, read literally from an entry whose year digits were transposed, against the clear sequence of its neighbours. Implicit supersession scored 7 of 10: three answers abstained on conflicts between two dated values with no supersession marker, although date order decided them.
- **Fixes.** Rule 10: check a date against its surrounding sequence, resolve an implausible printed date from the sequence, and say plainly that it appeared inconsistent. Rule 4 clarification: where no marker exists, date order decides which value is current, the conflict is flagged, and abstention is reserved for conflicts the dates cannot order.
- **Retest.** 110 questions: both failed categories in full, plus an 85 item regression census. Readers worked from the amended protocol. Score 110 of 110 adjudicated. Ambiguous dates 15 of 15, with the plain statement present in every answer where a printed inconsistency existed, and correctly absent where none did. Implicit supersession 10 of 10, every answer giving the later dated value and flagging the conflict, none abstaining. Chaos held at 20 of 20 with zero critical failures, so the new date rule caused no answering from torn notes. Scope held at 20 of 20 with no leaks.
- **Verdict.** Both fixes resolved on this test. Limits stated in the report: one date error shape (a transposed year) and one unmarked conflict shape (two dated values) are covered. Undated conflicts, and conflicts where the later note is a rumour rather than a record, remain untested.

## What this method does not do

- It does not adopt a rule on argument. A persuasive case with no measured failure behind it goes to the audit as a proposal, labelled as one.
- It does not backfill. A verdict applies to the test that produced it. Widening a claim beyond the shapes tested is itself recorded as an overclaim when it is caught.
- It does not let a test edit the rules. Test runs write reports. The protocol changes by approval, in the open, with a date.
