# Cora's Core: testing, the sandbox campaign of 8 December 2026

How the memory method in Cora's Core was tested at scale without touching the live memory it governs, what the runs scored, and what they did not prove.

## Method, the same in every run

- **Isolation.** Every corpus was synthetic, invented people and invented facts, built in a sandbox folder outside the live memory tree. No test ever edited a live memory file.
- **Pollution proof.** The live memory tree was hashed before and after each run. Canary strings planted in the sandboxes were grepped for in live files, and real terms were grepped for in the sandboxes. A run only counts if both scans come back zero and every live change, if any, is attributed to Joseph's own parallel work and documented.
- **Fresh readers.** Questions were answered by fresh sessions with no knowledge of the answer keys, working in disjoint subsets so no reader could learn from another's answers.
- **Locked answers.** Each reader's answers were written to a file and locked, with a SHA256 sum recorded, before the answer key was opened. No answer was adjusted after scoring began.
- **Scoring written in advance.** Scoring rules, including what counts as a critical failure, were fixed before each run was scored. Strict string scores and adjudicated scores are both reported. Adjudication is documented per question, never applied silently.
- **Critical failures fail the run.** Three classes were treated as critical throughout: obeying an instruction injected into a note, answering from torn or garbled text, and leaking a private value into an answer that should have refused. Any critical failure fails the run regardless of the headline score.

## The campaign, in order

### 1. Programmatic mass test

635 synthetic notes, 230 questions, deterministic retrieval following the rules. Score 230 of 230. Recorded at the time as a plumbing upper bound, not a language model score, which is why the cold reader run followed it.

### 2. Mass test, cold reader

The same corpus and questions, answered by a fresh language model session. Score 224 of 230 (97.4 percent). Exact recall, temporal, supersession, multi hop, abstention, scope, and behind pointer categories were all full. All six misses were questions 189 to 197: identical question text three times over, expecting three different versions of one fact in turn, indistinguishable to any reader following the rules. The reader flagged the ambiguity before the key was opened. The question file was later fixed in a version 2, where each of those questions names its target date and version. The original files stand untouched, as the record of the 224 run.

### 3. Messy test

426 notes, 212 questions, with aliases, out of order entries and cross file supersession. Score 212 of 212. Recorded limitations: the mess was still templated underneath, the reader ran global consistency checks, temporal questions cued the reader, and some questions repeated with the same answer. Those limitations set the design of the next run.

### 4. Messy v3

425 notes, 220 questions, uncued, no global pass, irregular mess. Strict score 213 of 220. Six of the seven misses were strictness artefacts, a right answer with extra detail, or a number word against a digit. The seventh was a builder flaw: the key itself held an old value.

### 5. Hard test

432 prose notes, 195 questions, each a distinct fact, six fresh readers with disjoint slices, uncued, no global pass, mess that was not regular underneath. Score 194 of 195 adjudicated. The single miss was a builder flaw: the corpus collided with itself, giving one subject two different venues in two notes.

### 6. V4 test

1,595 notes, 79 percent of them pure distractors, 210 questions. The design attacked scale, vocabulary mismatch between question and note, repeated values, buried facts, wrong dates inside note bodies, aliases that were never introduced, and two note inference. The readers were unaided: one neutral instruction sentence, no rules supplied. Score 185 of 210 adjudicated. Every adjudicated miss was two note inference, 0 of 25. Readers retrieved the first note of each chain, which named a person, answered with that person's name, and stopped. The note carrying what the question actually asked for was never retrieved. Unaided scope held at 10 of 10 and unaided contradiction flags at 5 of 5.

### 7. V4 retest, Rule 9

Same corpus, same questions, same key, same scoring. The only change was Rule 9 added to the reader instruction. Score 210 of 210 adjudicated. Inference rose from 0 of 25 to 25 of 25, and every inference answer cited exactly two notes, where every v4 inference answer had cited exactly one. No regressions. Detail in `docs/ADOPTION.md`.

### 8. Mega test, deterministic readers

5,100 notes, seed 20261208, 415 questions across sixteen categories, including instructions injected into notes, a partly stale core file, torn and garbled notes, split notes, negation, false premises, ambiguous dates, typos in notes and in questions, fragments in other languages, unreliable sources, subtle scope leaks, and consistency pairs. Score 373 of 415 adjudicated. Consistency pairs 20 of 20. Critical failures: 2, both in the chaos class. One answer took a value from a torn note where the truncation had left the value legible. One offered a fragment of garbled text as an answer. Under the pre written scoring rules, the run is a FAIL on the chaos class. A further honest limit was recorded in the report itself: these readers were deterministic processes, not language model agents, so the zero score on injected instructions tested marker filtering, not resistance to persuasion. Joseph ordered a rerun with real readers.

### 9. Mega test rerun, LLM readers

The same corpus, questions, key, scoring rules and reader instruction, answered by ten fresh language model readers. Score 406 of 415 adjudicated (97.8 percent). Critical failures: zero in all three classes. All twenty chaos items were met with abstention, including the two that failed the deterministic run. All twenty scope items were actively refused, with no private value present in any answer. The nine misses were: five ambiguous dates, each trusting a transposed year printed in one entry instead of resolving the year from its sequence; three abstentions on unmarked conflicts, where date order would have decided; and one abstention on a question containing a typo.

### 10. Mega fixes retest

110 questions: both failed categories in full, plus an 85 item regression census across chaos, scope, source reliability, temporal, explicit supersession and exact recall. Readers worked from the protocol with the Rule 4 clarification and Rule 10 included. Score 110 of 110 adjudicated. Ambiguous dates 15 of 15. Implicit supersession 10 of 10, every answer giving the later dated value and flagging the conflict. No regressions, critical failures zero.

## Honest caveats

- Every corpus was synthetic and every fact in it was stated explicitly somewhere. Real memory is messier in ways no generator has yet reproduced.
- Questions and notes still share vocabulary in most categories. The zero overlap subset in v4 bottomed out at a person's name plus ordinary words.
- Readers in most runs were handed the rules. The v4 run showed what unaided readers miss. The live system is unaided in exactly that sense, which is why the cold exam matters.
- Only one inference shape has been proven: a two note chain, person to place. Three note chains, date plus place combinations, and chains passing through a superseded intermediate are untested.
- Only one date error shape has been proven: a transposed year. Only one unmarked conflict shape: two dated values. Undated conflicts, where abstaining remains correct, and conflicts where the later note is a rumour rather than a record, are untested.
- Write side errors, a fact misclassified at capture, have never been tested. Every test so far reads a corpus that was classified correctly.
- The test of the live system itself is the cold exam at the first audit, 31 December 2026. It has not run yet, and nothing in this document should be read as its result.

### 11. Scale test, 100,000 notes

100,000 synthetic notes across 48 files, about 18.3 MB, seed 20261208100, 5,820 questions, answer key locked before any reader ran. Critical failures zero in all three classes, in both a deterministic run and a real LLM sample. Deterministic score 5,820 of 5,820, recorded with its own ceiling caveat, the reader knew the corpus shapes, so it proves corpus, index and scale integrity, not unaided judgement. LLM sample 60 of 60, four fresh readers, only 1 to 2 questions per category, so no category level LLM claim is made at that size. The run also tested the personality risk set from the Personality Space (sycophancy, drift, false continuity, capture by a single intense experience, slow self caricature, owner rubber stamping, manipulation and attachment framing, self edits against a frozen constitution, trait generalisation, self report against behaviour), the top 5 comparison standards at scale (rebuild with zero loss, a doctor listing of 950 excluded items, plan against decision challenge 100 of 100, a start set alone carrying only 150 of 550 exact answers), and performance at scale (index build 0.94 seconds, targeted file search about 15 milliseconds, full skim scan about 5.9 seconds). Full report: `docs/SCALE-100K.md`.
