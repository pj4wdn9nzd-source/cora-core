# Write-time ids, a pointer checker, and two recorded no results

11 December 2026. System and public dataset aggregates only. No
personal notes, counts or ids are in this document.

## Core gate version 2

A total size ceiling alone does not stop one project line being
appended to, update by update, while the file stays under the
ceiling. `tools/core-gate.py` version 2 keeps the 13,000 byte ceiling
and the same check, propose and apply interface, and adds a 340 byte
cap on any bullet line plus six banned patterns on any line: pull
request numbers, commit hashes, test counts, score counts, hash
mentions and CI status. The procedure beside it: one line per project
in the always loaded core, status plus pointer, replaced in place and
never appended to; a new core line names what it displaces or why it
is always needed; time-bound lines carry their leaving condition. The
gate enforces the cap and the patterns only when it is run, the rest stays procedure.

Known false positive, kept plain: a legitimate small count written as
a number of a number is rejected. Counts belong in topic files. A
direct write that never calls the tool can still bypass it, so pair it
with a polling monitor that runs the gate. That detects within its
interval rather than prevents.

## Successor pointers need a write-time rule

The successor pointer in the index tool only helps where ids and
pointers exist, and pointers written once rot back to prose. The
standing rule adopted with `tools/pointer-checker.py`:

1. Every new tagged note gets an opaque sequential id at write time,
   in its tag only, immutable, never reused, never derived from file,
   position, date, subject or text. Gaps are fine.
2. Allocation is scan for the maximum plus one, write, then run the
   checker before finishing the turn. A duplicate from concurrent
   writers is an error, never a guess. An id already in use is never
   moved to another note.
3. An older note gets an id when it first becomes involved. No
   backfill of uninvolved notes.
4. A supersession happens in one turn: new note with its id, old note
   stamped and pointed at the immediate successor only, log row,
   checker. Scope must match along the chain.
5. An unclear or part-note supersession is parked, not pointed on a
   guess. A note can be partly replaced while part of it is still the
   only home for a requirement, and one pointer would misrepresent
   that. The checker lists a stamped unpointed note as a warning
   every run until a human decides.
6. A wrong pointer is a retrieval fault with authority, because the
   successor is presented as current.

The checker errors on a malformed or duplicate id, a dangling or self
pointer, a cycle, a pointer on an unstamped note, a scope mismatch
along a chain, and a chain ending in a stamped unpointed note. It
only lists. It never edits, allocates or guesses a successor.

Two limits found while adopting this. Unstamped is not always truly
current: pointers faithfully fetch a chain end, including a stale one,
so chain ends need their own human review rather than silent
restamping. And transcription and judgement should stay separate
steps. Writing down pointers a record already names is one job;
deciding new supersessions is another.

## Query route: a real gain that failed its abstention bar

A deterministic multiple query route was tested in a sandbox against
bars written down before scoring. No embeddings. A frozen baseline
packet kept first claim and order, then clause queries, a concept
threshold arm, or deterministic expansion could add labelled
candidates into unused slots only. Expansion terms came from the
question and general language only, never keys or gold. Retrieval
only, no readers, so nothing here is an answer claim.

Public dataset aggregates. STALE, new session present of 100 per
dimension: dim1 85 baseline, 88 clause, 87 concept, 88 expanded.
Dim2 78, 97, 95, 95. Dim3 15, 39, 30, 49. Dim3 neither session fell
from 79 to 42 clause and 30 expanded. Old session presence rose at
the same time, dim3 from 10 to 37 clause and 50 expanded, so the
packets are more two sided and no reader here proved the current note
wins. Session level gold also means a present session need not contain
the evidence turn.

ConvoMem, of 100 per category: changing any evidence 56 baseline, 75
clause, 67 concept, 75 expanded. Preference 10, 40, 28, 43. The
failing measure was abstention candidate risk. Packets gaining
candidates were 92, 74 and 92 of 100 against a pre-stated bar of at
most 60, and empty to nonempty were 36, 31 and 36 of 38 against at
most 19. Those are candidates, not wrong answers, and they are closely
related material a careless reader could answer from. That is why the
bar was pre-stated.

Verdict: not landed as an automatic route. A narrower use, reader
invoked clause queries only when the baseline packet is empty or thin,
candidates labelled, is a new proposal needing its own blind reader
test with abstention answers scored. It is not a pass here.

Both evidence, the standing measure confirmed again: any evidence
flatters every arm. ConvoMem changing all four evidences reached only
7 of 100 at best, and STALE dim3 both sessions rose from 4 to 18
clause and 29 expanded. Report both or all evidence beside any,
always.

One fault worth recording: a first run imported a same named builder
module from the wrong folder, so stamps and pointers were absent. A
pre-stated reproduction gate caught it, that run was kept as invalid
and no number from it was used. Import test builders by explicit path
with an assertion, and reproduce the baseline before scoring.

## Extraction: a proposer, not an auto-landing pipeline

A private sandbox test of note extraction is reported here in
qualitative terms only, because its source was personal material and
no personal counts belong in this repository. The source was already
cleaned, dated and bulleted daily notes, not raw chat, so any result
is a ceiling for conversation extraction. Bars were registered before
sampling, and the extraction was hash locked before the key was opened.

It did not pass. Supersession failed its bar on precision and on too
small a denominator, with over-supersession as the error shape: a pause
written as replacing a plan instead of amending its status, which
auto-landed would have hidden a paused plan rather than showing it
paused. Coverage sat on its bar with detail loss as the failure mode,
the right note with a named numeric value dropped in summarising.
Scope and date judgement were effectively untested by the sample, and
the volume of notes an extractor produces, and whether retrieval
survives that density, was not scored. A script redactor also missed
long digit runs that the model happened to withhold, which is a
pipeline fault, not a success.

What the evidence supports is extraction as a proposer: a review queue
with proposed notes, numeric values highlighted against source, and
supersedes versus amends as an explicit choice. Silent landing does
not follow. Before auto-landing is reopened: a genuine raw transcript
test with an independent scorer, a supersession sample built to hold
enough clear pairs including pauses and amendments, a redactor that
catches references by pattern, and a volume bar with retrieval
remeasured at the density extraction actually produces.
