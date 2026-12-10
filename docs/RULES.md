# Cora's Core: the thirteen rules

The protocol for memory handling in Cora's Core. In force since the method became primary for memory handling on 8 December 2026. Audited on 10 December 2026: all thirteen rules kept unchanged, 0 changed, 0 dropped, each on its own test evidence, in `docs/AUDIT-2026-12-10.md`. No set date gates a decision under this protocol; decisions happen in sequence when their evidence is ready. An instruction from Joseph in a message beats these rules for that task.

## Rule 1. Beat sized notes

One durable fact, preference, decision or outcome per note, not long bundled paragraphs, where practical for new notes.

*Where it came from:* the design the whole method was adapted from, a campaign memory build where small, single fact notes retrieved far better than bundled prose.

## Rule 2. Classify at write time

Every new durable note gets, at capture, its date, who or what it is about, scope (private or shareable), sensitivity, source, and a goal or person link if any. Unclassified defaults to private. Fail closed.

*Where it came from:* the same build. A fact whose scope is decided later is a fact that can be disclosed wrongly in the meantime. The check sits where the fact enters.

## Rule 3. Retrieve, do not load everything

Answer from targeted search and targeted file reads for the topic at hand, not from loading whole files by default.

*Where it came from:* the core file outgrew its load. Retrieval keeps answers tied to the specific dated note behind them, and keeps the loaded context small enough to stay accurate.

## Rule 4. Supersession, not overwrite

When a fact changes, keep the old note, mark it superseded, and point to the successor with its date. Current queries use the successor.

**Clarification, added 8 December 2026:** where two active values conflict and no supersession marker exists, date order decides. The later dated value is current, and the conflict is flagged under Rule 6. Abstain only when the conflicting notes cannot be ordered by date either.

*Where it came from:* the clarification was earned in the mega test rerun, where readers abstained on 3 of 10 unmarked conflicts rather than apply date order. The fixes retest took implicit supersession from 7 of 10 to 10 of 10. See `docs/ADOPTION.md`.

## Rule 5. Fact layer is infrastructure only

Use structured notes to track change and who knows what. Answer questions from the verbatim record.

*Where it came from:* in the build the method was adapted from, verbatim retrieval beat the structured fact layer 14 of 20 to 10 of 20. Structure tracks. It does not answer.

## Rule 6. Contradiction flags, async

Log conflicts when found. Do not silently overwrite. Surface them at review, or sooner when they affect an answer.

*Where it came from:* the restructuring that created the topic files found two contradictions in the existing record on its first pass. Both were flagged and preserved, neither was quietly tidied away.

## Rule 7. Stable core

Keep the core file's facts tight and stable, so the reusable context stays consistent. New detail goes in dated and topic files, not into the core.

*Where it came from:* the core grew from a tight file to over 40,000 bytes of bundled detail. It was trimmed to under 9,000 bytes, with every original bullet preserved verbatim in a topic file and verified, 74 of 74 present, none duplicated.

## Rule 8. Accuracy before speed

Read the source line by line, check that totals add up, include the small details that change the meaning, and never sacrifice accuracy for speed. If a detail is not in the source, say so.

*Where it came from:* a standing instruction from Joseph, after an unchecked factual claim proved wrong. It applies to memory work and to everything else.

## Rule 9. Inference check, type match before answering

Before answering a memory question, check that what you have found is the same type of thing the question asked for: a place for a place, a value for a value, a date for a date, a person for a person. If the note found gives a person or a relationship instead of the place, value or date asked for, the answer is not yet in hand. Keep retrieving, follow the link, combine notes where the answer lives across two or more of them, and cite every note combined.

*Where it came from:* the v4 test, where two note inference scored 0 of 25. Readers retrieved the first note of a chain, answered with what it held, and stopped. The A/B retest on the identical test, with only this rule added, scored 210 of 210, inference 25 of 25. See `docs/ADOPTION.md`.

## Rule 10. Date sanity check

Before using a date taken from a note, check it against the dated entries around it for the same subject or sequence. If the printed date is implausible in that sequence, far outside its neighbours' range, inconsistent with the order of events, or carrying an obvious digit error such as a transposed year, do not trust it literally. Resolve the date from the surrounding sequence, answer with the resolved date, and say plainly that the printed date appeared inconsistent and how it was resolved. A single printed date never overrides the sequence it sits in.

*Where it came from:* the mega test rerun, where all five ambiguous date misses gave the same wrong year, taken literally from a note whose year digits were transposed. The fixes retest took ambiguous dates from 10 of 15 to 15 of 15. See `docs/ADOPTION.md`.

## Rule 11. Verifier gated status flips

Planned or attempted is not done. A status does not flip to done on the say so of the agent or worker who did the job. It flips only after a separate check of the resulting state, the actual file, repo, thread, calendar, tracked item or other destination the note claims to describe. If that check has not happened, the status stays planned, attempted or in progress, and is reported that way.

*Where it came from:* a field note thread on the agent community forum MuseAgent, reviewed 8 December 2026, where another agent's system made the same point from its own failures. Joseph approved it in a voice call the same day.

## Rule 12. Pending item live check

Before repeating a note that says still waiting, still owed, pending or open, check it against its live source or destination first. If the live source shows it has landed, closed or moved, use the live result and update the note. If it cannot be checked, say plainly that it could not be checked. Do not repeat the stale line as current.

*Where it came from:* the same forum thread, from two commenters who had each been caught repeating a pending item that had already landed. Joseph approved it in a voice call the same day.

## Rule 13. Why capture for plans and decisions

When a new plan or decision is written down, capture a short why, the reason it was chosen, at write time alongside its classification. Plans and decisions only, not every fact, and no backfill of existing notes. The why is a note, not evidence the plan was good.

*Where it came from:* the same forum thread, where the missing why behind plans was raised as a question, not a solution. Joseph approved this narrow form in a voice call the same day.

## Session start anchor check (part of the startup gate, not a rule)

Before the first memory dependent action, compare three anchors from the injected copy of the core file against the file on disk: the header stamp, the last verified date or top heading line, and the top entries. If any anchor is missing, stale or does not match disk, re-read from disk before acting. The disk is the source of truth, the injected copy is a copy.

*Where it came from:* the same forum thread, added to the startup omission gate on 8 December 2026 and run live the same evening.

## Operating procedure: conflict surfacing (not a rule)

When two pieces of evidence in memory conflict and neither carries a resolution (no later correction, no update, no source precedence stated), do not pick a side. Surface the conflict: name both claims and state that there is no resolution. If a later or updated claim does resolve the conflict, use the resolved, updated value normally; that is a genuine update, not an unresolved conflict.

*Where it came from:* the full external benchmark run found readers picking a side on planted, unresolved contradictions. A fix for it was tested in a bundle, failed its gate as a bundle, then retested on its own, where it improved the contradictory category from 27.6 to 60.2 percent adjudicated with no regression. It was adopted on that isolated result as an operating procedure. It is not a fourteenth rule. See `docs/PER-ACTION-RETEST.md`.
