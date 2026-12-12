# The failure log, trial branch

Status: in main. Adopted as a standing operating procedure on 9 December 2026, after its first adoption run returned a partial result and the re-run adopted it on the fuller evidence, and confirmed at the audit of 10 December 2026. It was brought into main at the alignment sync of 10 December 2026, in this final audited form. The trial branch that carried it is closed; its record is in `docs/CLOSED-TRIALS.md`. No set date gates this procedure: the original trial window and review date were removed at adoption, at the owner's instruction that decisions happen in sequence, not on dates.

## What it is

An append only log of real failures in live work, kept in one small file, separate from the recall probe miss log. Reflections only exist if failures are captured at the moment they happen, and read back before the next similar task. That is the Reflexion idea, translated from retrying one task inside a session to carrying a lesson across sessions in a file.

## Entry format

One entry per failure, written in the same turn the failure or the correction happens:

Date. Task type. What was tried. What was expected. What actually happened. What would fix it. A link back to the first occurrence if it is a repeat.

Nothing is deleted. A fix that works is added as a dated follow up on the same entry, never by rewriting the entry.

## Timestamp rule

Live entries carry a date and a time: the logged time, and the slip time where the two differ. Retrospective entries are marked time not recorded, and no time is ever reconstructed after the fact. A missing time is a formatting note, not a failure of the log itself. The rule exists because an adoption decision once turned on the order of two events on the same day, and dates alone could not settle it.

## How it is used

1. When the owner corrects the agent, the correction is appended to the log in the same turn.
2. Before memory dependent work, and before any task type with a logged failure, the agent reads the entries for that type first.
3. A repeat of a logged failure links back to the first entry and is counted. A failure that repeats after being logged is a system miss, not a one off slip.
4. At the review, the count is: entries logged, repeats, and repeats after the fix was recorded.

## Synthetic example

The live log holds real entries and stays private. This example is invented to show the shape only:

2000-01-01, example task. Tried a pre planned batch of steps. Expected the batch to stop when its target was found. It kept going and wasted steps. Fix to test: check the state between steps, not just at the end.

## Risks recorded at adoption

The log going noisy if trivia is logged. A small delay while an entry is written. The risk of reading an old entry that should be treated as superseded. Mitigations: one line per slip, append only, read by task type only, and follow ups dated on the entry itself.

## Source

Adapted from a public discussion of learning from mistakes in agent memory, r/LLMDevs, December 2026, and from the Reflexion paper (arXiv:2303.11366), whose reflections live inside one task. Whether written lessons survive across sessions is what this trial tests.
