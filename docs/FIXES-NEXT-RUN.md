# Fixes and Next Run

Status: sandbox document, ready to copy into this repository. Not yet published. Every fix below is PROPOSED, UNTESTED. A fix counts as resolved only after it is adopted, a targeted retest on the same pinned dataset version reruns its failed categories in full and reaches the category floor (no category of 30 or more questions below 80 percent adjudicated), and a regression set reruns at least one full passed category per affected benchmark with no drop over 2 points adjudicated.

## The action list, in priority order

1. Iterative, entity-driven retrieval. Readers issue follow-up queries built from entities and dates found in the first-pass evidence before answering or abstaining. Fixes the dominant retrieval-miss class in LongMemEval, EverMemBench and SubtleMemory.
2. Deterministic date arithmetic, plus a stated counting convention (both endpoints inclusive; person-days are weekdays multiplied by people unless the evidence says otherwise), scoped to interval and duration questions. Fixes EverMemBench interval and person-day shapes and the LoCoMo temporal residue.
3. Set-completeness enforcement. For list, count, sum and form-shaped answers, retrieval sweeps run until a full pass adds nothing new, tallies are computed from the swept set, and form answers are verified field by field.
4. Conflict-surfacing instruction. When two retrieved claims conflict and neither carries a resolution marker, the answer reports the conflict instead of picking a side. Genuine updates still supersede. This operationalises the Core's existing conflict rule for planted contradictions; it does not change the rule.
5. Multiple-choice format normalisation in the strict scorer (option letter and option text treated as the same answer). Test tooling only; must be declared in any future report so strict scores are compared honestly across runs.
6. Evidence re-read before a final abstention. The reader re-scans its evidence once, looking specifically for the asked entity, before abstaining.
7. Open-domain inference instruction. For open-domain questions only, answer with the best inference the evidence supports, marked as inference. The conflict instruction (item 4) takes precedence where both could apply.

## One proposal not recommended

A multiple-choice elimination instruction (commit to the least unsupported option instead of abstaining) was considered for EverMemBench and is not recommended. It clashes with abstention discipline, which live memory use depends on: a benchmark rewards committing because every question has a gold option, while a memory system is punished for storing a committed guess as fact.

## Clash and regression notes

- Raising retrieval depth globally would waste tokens on small corpora where targeted retrieval already works; item 1 uses iteration, not bulk, and any depth increase is scoped by corpus size.
- Item 4 must not leak into knowledge-update questions, where committing to the later fact is correct; the regression set for item 4 is LongMemEval knowledge-update in full.
- Item 2's counting convention is scoped to duration and interval questions so it cannot move LoCoMo temporal answers that follow evidence-relative dates.
- Item 5 changes strict scores by itself; a future strict headline must not be read as a memory improvement without noting it.

## Publishing gate

This document lives in a sandbox and contains public dataset material only. Nothing is pushed to this repository until publication is separately approved. If a fix above is adopted, the trial rules document and this repository must be updated together, per the standing working agreement, and the fix stays labelled PROPOSED, UNTESTED until the retest rule at the top of this document has been followed in full.
