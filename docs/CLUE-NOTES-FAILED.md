# Clue notes: four designs tested, none landed

Date: 11 December 2026. Sandbox only. No live memory was changed, no
code was adopted, and a term scrub found no private terms in its categories. Numbers
are aggregates from a public dataset test described below.

## The problem

Some changes are never stated directly. A note may record a routine,
and later notes may contain clues that the routine has stopped,
without ever saying so. In the indirect-question arm used here,
baseline retrieval found the new evidence in 35 of 100 items. A prior
reader run on that baseline gave 14 correct answers and 3 stale
answers. That was a prior run, reader variance was not measured here,
and it is not a comparator for the four designs. In 45 of 100 packets, neither side of the change was
retrieved.

The idea tested was a clue note: when new information may change a
related old note, record the possible change as unconfirmed, link the
evidence, and leave the old fact unchanged. Four ways of getting that
clue, or a confirmed version of it, into a later answer were tested
separately. Each pre-registration states its bars before results, as a builder
assertion noted under Limits. The retrieval bar in each was 50 of 100.
"Either evidence" means the new-evidence turn, or the gold-linked clue
note in the first three designs and the gold-linked confirmed note in
the fourth. It does not mean either side of the change. All four failed it.

## What was tested

The test set was 100 histories from STALE, a public dataset of memory
conflicts released under CC BY 4.0, with some distractor sessions
derived from LongMemEval under the MIT License, using its deliberately
indirect questions. Credit: STALE by Hanxiang Chao, Yihan Bai, Rui
Sheng, Tianle Li and Yushi Sun, arXiv 2605.06527, CC BY 4.0; distractor
sessions derived from LongMemEval, MIT License. No dataset text is
reproduced here. Clue writers saw
user turns from histories only, assistant turns omitted, with no questions and no answer key. They produced 148
clue links, a median of 1 per history. Of those, 106 were strict
matches to the labelled change, covering 96 of 100 histories. The
other 42 were unlabelled, which is not the same as false: distractor
changes may be real, and the true false rate is unknown.

Detection was not the bottleneck in this harness. Finding the clue
again was.

### 1. Searchable clue notes

The clue was written as a note and left for normal search to find.

- Clue with a reason and the later excerpt: either evidence in 34 of
  100. Only 5 clues reached packets, and all 5 packets already held
  the new evidence.
- A second version, described in its report as separately pre-registered,
also carrying the earlier
  statement: 37 of 100, a net gain of 2 items over baseline.

Bar 50 failed in both versions.

### 2. Exact link-following

Any retrieved note at either end of a clue link automatically brought
the clue with it.

- Either evidence in 35 of 100. Seven clues were brought in, and every
  one arrived in a packet that already held the new evidence. Gained
  0, lost 0.

A clue can only follow a note search already found. The earlier ends
were stamped superseded and so were out of current results, which
means this test does not rule out every link design. A looser
diagnostic, bringing clues when any note from the same conversation
session was found, reached 54 of 100. The live system has no session
grouping like the test harness, so that is a design hint, not landing
evidence. Its costs: 65 clues in 56 packets, 6 unlabelled, packet text
plus 17.6 percent, gained 19 and lost 0.

### 3. Looking up superseded notes for clues

Superseded notes were searched separately, as signposts only, never
shown as current, to fetch their linked clues.

- 35 of 100. Two hundred frozen queries returned 0 eligible
  superseded-endpoint matches, so 0 clues were fetched and 0 of the 45
  neither-side packets were rescued.

That is narrower than saying old notes cannot be found. The search
covered eligible stamped endpoints at the registered exact or fallback
threshold, and the eligible-note denominator per history was not
recorded, so the cause of the zero is not independently verified
beyond the recorded result and a described synthetic bug check. Baseline
already had old-session evidence in 35 items. Scope, clue format, caps
and precision remain untested on real items, and bloat and unlabelled
results are vacuous because nothing was brought.

### 4. Asking at the time

Each clue generated one template confirmation question, whose wording
was not audited. The simulated user was gold-informed and answered
perfectly, adding no new words. In the primary arm the 106 strict
clues were confirmed and all 42 unlabelled clues were denied and
dropped. Confirmed clues became template current fact notes from a
terse reason plus an excerpt, and the old note pointer was retargeted
to the confirmed note. A real user may misremember or ignore a question.

- Primary conservative arm: either evidence in 34 of 100, gained 0
  items, lost 1, rescued 0 of the 45 neither-side packets. New-session
  turns fell from 35 to 32 and empty packets rose from 7 to 8.
- Confirming everything changed nothing that reached a packet.
- A diagnostic note also carrying the earlier statement reached 37, gained 3, lost 1, rescued 2 of the 45, with stale reading
  risk not tested for that arm. The old words helped a little. Confirmation itself did not, and a
  proper current note should not normally paste the outdated
  statement.

Burden: 148 questions over 100 histories, median 1 per history,
maximum 6, with 4 questions on one date in one history, which failed
a clustering bar. These histories are synthetic, spread over a median
of more than a year, and every one contains a planted change, so the
rate is not a prediction for real use. A no-change control was not
run, so how often a quiet history would trigger a question is unknown.

This was a retrospective whole-history ceiling test, not sequential
live asking. A real answer might add words and detail that a simulated
yes did not, and note certainty has value this retrieval test does not
measure. What is shown is that confirmation, as built here, is not a
retrieval fix.

## What was not tested

Because each retrieval gate failed, readers were not run for these
designs. Answer quality, stale affirmations and abstention remain
untested for all four, and the risk of a reader treating an unconfirmed
clue as certain remains untested for the three clue designs.

## Limits

- Clue writers saw whole histories at once. That is a detection
  ceiling, not live sequential writing, where a writer might notice a
  change late, twice, or not at all.
- Turn notes and session structure are a test harness, not live topic
  notes. Queries were frozen and built from rare terms, and the
  questions are deliberately indirect.
- Pre-registration timing, leakage controls and sandbox scope are
  builder assertions in the test packets, not independently verified
  by immutable provenance.
- One dataset, 100 histories, one indirect-question arm. These results
  reject these designs as built here. They do not prove that hints
  cannot be handled.

## Decision

None of the four landed. Searchable and confirmed note text did not match these indirect queries
well enough. Link-following failed on triggering, and the old-note zero
cause is not independently verified. Better baseline retrieval, topic or related-note group
attachment, clause-concept lookup and lower thresholds remain
untested options, not proven directions. Each would need its own
pre-registered test before any adoption. Stopping is also an option.
