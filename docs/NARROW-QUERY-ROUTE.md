# Narrow query route: candidates only on an empty or thin packet

11 December 2026. System and public dataset aggregates only. A private
regression set is described in qualitative terms only. No personal
notes, counts or ids are in this document.

## Why this exists, and what it is not

An automatic multiple query route was recorded as a no result in
`docs/WRITE-TIME-IDS-AND-QUERY-ROUTE.md`. Retrieval rose a lot, every
arm failed a pre-stated abstention candidate risk bar, and no reader
behaviour was measured. This is the narrower follow up that document
said would need its own blind reader test. It is not that automatic
route with a new name.

`tools/narrow-query-route.py` is an opt-in reader helper.
`tools/memory-index-v3.py` is unchanged. Empty or thin means the
baseline packet holds 0 or 1 note, the whole rule, exactly as tested.
Two or more notes: the packet is returned unchanged and no candidate
query runs. It is not a default retrieval path and not a replacement
for targeted reads of a known topic file.

## Procedure, exact

Run the normal current index query first, with a limit of at least 12
so the packet count is not an artefact of truncation, and with the
scope the output needs. Zero or 1 note: the helper may run once, on
the question as asked, not reworded again and again to fish for
candidates. Current queries only, no as-of mode, because that was not
tested. For output beyond the owner, pass `--scope shareable` to both
queries. A baseline row outside the requested scope is refused, fail
closed.

Inside the helper, as tested: clauses split on punctuation and a
small set of conjunctions; a frozen tokeniser and stopword set; one
index query per distinct content term; common terms discarded above
max(10, 5 percent of the index, rounded up); a candidate needs at
least 2 concepts from one clause; direct and via successor matches
aggregated separately; ranking by summed ln(1 + N / direct union
count), matched count, direct before via, then note identity;
baseline notes keep first claim and order; at most 6 candidates;
packet cap 12. No expansion, no synonyms, no morphology. Every
candidate query goes through the index tool, so current windows,
scope filters and successor pointers keep their live meaning.

Labelling and reading, as tested: every added note carries
`match_type: candidate`. Where it was reached through a superseded
note it also carries `via_superseded: true` with that note's date
only, never its text. Candidates are to judge on their own content,
not evidence to trust blindly and not rows to ignore. Use one only
where its own text supports the answer. Related material is not the
absent fact. Where the packet still holds no sufficient evidence,
say so plainly, do not guess a name, date, number or preference, and
give no generic advice as if it were memory. A later clear update
beats an earlier statement, and a superseded claim must not be
reconstructed.

## Evidence

Bars, reader wording and scoring were written down before scoring.
Blind answers, both arms read fresh, one reader per item. All 8
pre-stated bars passed, with one honest margin below.

Public dataset aggregates. STALE dim3 retrieval, of 100: new session
15 baseline to 35 narrow, old 10 to 35, old only 6 to 20, new only
11 to 20, both 4 to 15, neither 79 to 45, empty 64 to 7. The route
fired on 77 packets and gained on 66, because the frozen baseline
was thin most of the time. Narrow by packet size, not rare.

STALE dim3 answers, of 100 per arm: correct 6 baseline to 14 narrow,
stale affirmations 5 to 3, abstentions 88 to 79. Correct minus stale
was 11 in the narrow arm. Readers built no correct answer from an
old only or a neither packet in this sample, and stale affirmations
fell even though old session presence rose.

The margin, kept plain: the correct bar was at least 14 and the
result was exactly 14, with one reader per item. Reader variance
could have flipped that limb. The other limb, at least 6 over
baseline, was met by 8.

ConvoMem abstention was not close. Exactly abstaining answers were
100 of 100 in both arms, even though narrow packets gained labelled
candidates on 65 of 100 and 36 of 38 empty packets became nonempty.
Candidate load was reported in full rather than gated, as pre-stated.
The finding is narrow: the earlier candidate count proxy was too
strict for labelled candidates under this reader wording and these
readers. It is not a general licence to flood packets.

A private regression set, qualitative only: no item lost gold, any
gold was unchanged, every gold improved, and the abstention items in
that set gained no candidates. An empty only diagnostic was measured
for retrieval only. No reader saw it, so it is not landed and no
answer claim attaches to it.

Reproduction gates passed exactly before scoring, and the thin rule,
caps, baseline order and labelling had 0 violations.

## Tests

Fourteen invented data tests in `tests/test_narrow_query_route.py`:
fires on empty, fires on one with the baseline first and no
duplicate, two notes unchanged, scope filtering both ways, a baseline
outside scope refused, at most 6 added, two concepts must share a
clause, a single concept is not enough, via successor date only with
no old text, future and unpointed superseded notes excluded, common
terms discarded, baseline parsing, and no synonyms. The helper was
also checked for ranking and diagnostics equivalence against the
tested clause route on invented questions before it was adopted.

## Limits

The public sets use turn notes, not distilled personal notes. STALE
gold is session level, so a present session need not hold the
evidence turn, and assistant echoes inflate old presence. One reader
per item, and the correct bar met exactly. Other dimensions,
changing and preference answers were not measured here. Personal note
counts and common term behaviour differ from the test sets. The
helper is not tested for as-of queries or for baseline packets built
by a different tool, and a candidate label necessarily shows that
the route fired.
