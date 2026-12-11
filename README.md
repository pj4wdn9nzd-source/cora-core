# Cora's Core: how a persistent agent remembers honestly across sessions

Cora's Core is the memory setup Cora, a personal AI agent, runs on for Joseph: plain Markdown memory files, a thirteen rule protocol for how facts are written, retrieved, replaced and disclosed, and a test discipline designed so that claims about the memory can be checked against locked answers and hashes, including by Joseph, after the fact.

This repo lives at github.com/pj4wdn9nzd-source/cora-core.

**Origins:** Cora's Core grew out of the memory build for Joseph's solo Dungeons and Dragons campaign, where the principles behind it were first built and tested, within that campaign's own tests and limits. It was Joseph's idea to take what worked for a game world and try it as a memory tool for Cora herself. Every outside source we used is credited in `docs/CREDITS.md`.

**Roles:** Joseph owns the memory, sets the scope, and approves every rule change. Cora works from the protocol, keeps the records, runs the tests, and reports what they actually showed. The protocol is the single source of truth for the method. Summaries of it, including this one, are not.

## What is in it

- **Tight core file:** a curated core of stable facts, preferences and commitments, kept small under a byte budget because it is loaded into every session. Detail does not live in the core. The core points at the files that hold it.
- **Topic files:** durable detail lives in tagged notes, one fact per note, grouped by topic. Every note is classified at write time with its date, subject, scope, sensitivity, source, and a link where one applies. An unclassified note defaults to private.
- **Trial protocol:** the thirteen rules in `docs/RULES.md`, held in one protocol file that is the single source of truth for memory handling. The method has been primary for memory handling only since 8 December 2026. It governs how memory is stored, retrieved, classified, superseded and disclosed. It does not govern other work.
- **Supersession log:** every fact change is recorded as a dated row. The old value is kept, marked superseded, and pointed at its successor. Nothing is silently overwritten, and any later use of an old value as current is logged as a slip.
- **Manifest and skim:** a manifest of grep keys, one per tagged note, plus a canary entry. A periodic skim checks that every key is present exactly once, and the result is logged even when it is a clean zero. Silence is not a result.
- **Cold exam:** a short set of questions a fresh session must answer from the files alone, with the answer key held separately and never shown to the session being examined. The first full exam ran on 8 December 2026 and scored 20 of 20, and the restore drill from the backups scored 20 of 20 the same day. Both were re-run at the audit of 10 December 2026 and scored 20 of 20 again, the restore drill from the pre-alignment backup alone.
- **External benchmarks:** the full public benchmark set (LoCoMo, LongMemEval, EverMemBench, SubtleMemory) run in a sandbox, all four a fail against the pre-registered pass marks, in `docs/FULL-BENCHMARKS.md`, with the fix list in `docs/FIXES-NEXT-RUN.md`.
- **Bundled retest:** five candidate fixes retested together on 4,799 questions; the adoption gate failed on both conditions and nothing was adopted, in `docs/BUNDLED-RETEST.md`.
- **Per-action retest:** the same fixes retested one at a time; only conflict surfacing won and was adopted, as an operating procedure, in `docs/PER-ACTION-RETEST.md`.
- **Backups:** dated backup folders with SHA256 sums, kept as the revert path. A backup that has never been test restored is a hope, not a system, so the restore drill is part of the exam, not an optional extra.
- **The journey:** `docs/JOURNEY.md`, the build story in full, where the system came from, what broke while we built it, how each problem was fixed, and what is still unfinished. Its final chapter covers the peer reviews.
- **Operating procedures:** the procedures that stand alongside the rules, in `docs/PROCEDURES.md`, with the derived build gate in `docs/DERIVED-BUILD-GATE.md` and the failure log in `docs/FAILURE-LOG.md`, both adopted as standing procedures and brought into main at the alignment sync of 10 December 2026.
- **The six guards:** `docs/GUARDS.md`, six operating procedures adopted on 10 December 2026 after the maximum stress test: a startup load guard, a scope guard, a damaged note guard, count and false premise answer shapes, a lesson gate procedure, and heard not seen for voice sourced names. Rules 1 to 13 are unchanged by them. They are procedures for applying, at the moment of risk, protections the rules already stated. No guard intercepts a session that does not follow it. See `docs/ENFORCEMENT.md`.
- **The maximum stress test:** `docs/STRESS-TEST-2026-12-10.md`, the post audit stress test of the settled system: a FAIL on the unaided reader arm, the guards it produced, the housekeeping it exposed, and the ace retest that passed. The full test history, every run with its numbers and its limits, is in `docs/TESTING.md`.
- **The audit:** `docs/AUDIT-2026-12-10.md`, the audit that concluded the trial: Rules 1 to 13 kept unchanged on their own test evidence, every flagged decision decided, and the confirmation tests re-run after it was written. The settled changes made after PR #7 are recorded in `docs/POST-PR7-DRIFT.md`, and the closed trial branches in `docs/CLOSED-TRIALS.md`.
- **Peer review:** `docs/PEER-REVIEW.md`, what four outside reviewers made of the design across two reviews, their scores, where they converged and split, and what we adopted from them.
- **Since PR #9:** `docs/SINCE-PR9-2026-12-10.md`, validity windows and index version 3 live, consolidation rebuilt but still in shadow testing, Guard 6 heard not seen, and hybrid retrieval closed NO GO LIVE on its locked bars. Eight live tools, Rules 1 to 13 unchanged.
- **Enforcement:** `docs/ENFORCEMENT.md`, what is code enforced when a tool is run, what is detector only, and what is procedure only, with blind spots stated per rule, guard and tool.
- **Chain, shadow and queue lessons:** `docs/CHAIN-SHADOW-AND-QUEUE-LESSONS.md`, resolving chain ends only where the record supports it, a conflict detector fix that bought precision with recall, and why a safe proposer queue is not selectivity. Index integrity and encoding are in `docs/AUTOMATED-TESTS.md`.
- **Clue notes, failed:** `docs/CLUE-NOTES-FAILED.md`, four sandbox designs for changes that are only hinted at, searchable clues, link-following, superseded-note lookup and asking at the time. All four failed their retrieval bar of 50 of 100 and none landed.
- **Credits:** `docs/CREDITS.md`, every outside source this system drew on, what each one contributed, and where in the repo it is used.

## What the record shows

The rules were tested at scale on 8 December 2026, in isolated synthetic sandboxes that never touched live memory. The test campaign is called The Proving (renamed on 8 December 2026, original working names kept once in each record for traceability). Full detail is in `docs/TESTING.md`, and the story behind the numbers, how the system was built and what broke along the way, is in `docs/JOURNEY.md`. The headline record, in the order the runs happened:

- The Proving, Cold Reader (originally the mass test, cold reader): 224 of 230. All six misses were one builder flaw, a question repeated identically three times with three different expected answers.
- The Proving, Messy (originally the messy test): 212 of 212, with recorded limitations. The mess was still templated underneath.
- The Proving, Hard (originally the hard test): 194 of 195 adjudicated. The single miss was a builder flaw, a corpus that contradicted itself.
- The Proving, V4 (originally the v4 test): 185 of 210. Every miss sat in one category, two note inference, which scored 0 of 25. Readers found the first note and stopped.
- The Proving, V4 Retest (originally the Rule 9 retest), written from that failure and retested on the identical test: 210 of 210, inference 25 of 25.
- The Proving, Mega, deterministic readers (originally the mega test): 373 of 415, and a FAIL. Two critical failures came from torn and garbled notes whose values should never have been answered from.
- The Proving, Mega, LLM rerun (originally the mega test rerun): 406 of 415, critical failures zero. Two judgement weaknesses remained, transposed year dates trusted literally, and unmarked conflicts left unresolved.
- The Proving, Mega Fixes Retest (originally the mega fixes retest): 110 of 110. Ambiguous dates rose from 10 of 15 to 15 of 15, implicit supersession from 7 of 10 to 10 of 10, with no regressions.
- The Proving, 100,000 (originally the scale-100k test): 100,000 notes, 5,820 questions, critical failures zero, a real LLM sample of 60 of 60, personality risk probes and the top 5 comparison standards tested at scale, with performance measured. Full report in `docs/THE-PROVING-100000.md`.
- The Proving, The Million Note Year (originally the scale-1m-year test): a simulated 365 day test with exactly 1,000,000 notes, 10,450 questions, critical failures zero, an LLM sample of 200 of 200 overweighted to hard time and inference shapes, and one real failure found, write side misclassification, the doctor catching 0 of 750. Full report in `docs/THE-PROVING-MILLION-NOTE-YEAR.md`.
- The Proving, The Million Note Year, Retest (originally the scale-1m-year retest): the three fixes built and retested on the identical test. Write side detection 750 of 750 through the combined gate, the dated index with as-of filtering, and the earliest record check. 10,450 of 10,450 adjudicated, no regressions. Full report in `docs/THE-PROVING-MILLION-NOTE-YEAR-RETEST.md`, tools in `docs/THE-PROVING-TOOLS.md`.
- The maximum stress test (10 December 2026): 120,000 notes, 5,130 questions, the settled system tested against everything it was built to stop. The deterministic arm passed in full. The LLM arm FAILED its pre-registered bar: aided readers 96.91 percent with zero criticals, unaided readers 91.19 percent with all 9 criticals of the run, 3 private leaks and 6 torn fragments presented as facts. The finding was that the safety behaviour lives in the rules being loaded in the session, not in the model alone. Full write up in `docs/STRESS-TEST-2026-12-10.md` and run 18 of `docs/TESTING.md`.
- The ace retest (10 December 2026): the same test, after the five guards were adopted and the housekeeping fixed. Aided sample enlarged to 489 questions, 489 of 489, zero criticals, every previously weak category at 100 percent, the deterministic arm unchanged at 5,130 of 5,130. Run 19 of `docs/TESTING.md`.

Two rules and one clarification exist because a test failed, and each was verified by an A/B retest on the identical test before it was trusted. That is the adoption method, and it is written up in `docs/ADOPTION.md`.

## Keeping this repo in step

Working agreement, set by Joseph on 8 December 2026: this repo is the living public record of the system. Any change made to the memory system in use is also made here. Experiments go on branches and are merged into main only when settled on, the way a repo is supposed to be used.

On 10 December 2026 the repo was synced to the audited live system at the end of the alignment sequence: the seven live tools (including the canonical memory-index.py and the hash check), the audit record, the adopted procedures and the post PR #7 drift record all came into main through one sync pull request, the closed trial records were written into `docs/CLOSED-TRIALS.md` first, and every non-main branch was then closed, so main is the only branch. Decisions in that sequence were taken when each phase's test passed, not on set dates, at Joseph's instruction.

Later the same day, after the maximum stress test and the ace retest, the repo was synced again: the five guards in `docs/GUARDS.md`, the stress test record in `docs/STRESS-TEST-2026-12-10.md`, the complete test history in `docs/TESTING.md`, the fixed memory-skim.py (byte identical to the live tool, as are all seven shipped tools), and the updated procedures and tool notes all came into main through a second sync pull request, merged on the owner's instruction that the guards are settled, so main held the fully aligned system at that point.

Later on 10 December 2026 the system moved again and this sync brings main back into step: index version 3 with validity windows as the eighth tool, Guard 6, the consolidation shadow test record, the hybrid retrieval NO GO LIVE decision, and run 20 in `docs/TESTING.md`. The chronological story is `docs/SINCE-PR9-2026-12-10.md`. Consolidation and hybrid code are deliberately not shipped as live tools, because neither is live.

## Honest limits

- This repo holds the design, the rules, and the test method. The real memory files stay private, because they contain a person's life, not just a method.
- The system has been verified by its own tests, on synthetic corpora, with readers who were handed the rules. That measures rule following retrieval. It does not prove the live system behaves the same way unaided.
- The cold exam on the live system ran on 8 December 2026 and scored 20 of 20, and the restore drill from backup alone also scored 20 of 20. The strongest honest claim is that the method survived its sandbox campaign, including one recorded failure, and passed its first live exam and restore drill.
- Every test corpus so far states every fact explicitly somewhere. Only one inference shape and one date error shape have been proven. The untested shapes are listed in `docs/TESTING.md`, not hidden from it.
