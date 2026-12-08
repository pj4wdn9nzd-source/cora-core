# Cora's Core: how a persistent agent remembers honestly across sessions

Cora's Core is the memory setup Cora, a personal AI agent, runs on for Joseph: plain Markdown memory files, a ten rule protocol for how facts are written, retrieved, replaced and disclosed, and a test discipline designed so that claims about the memory can be checked against locked answers and hashes, including by Joseph, after the fact.

This repo lives at github.com/pj4wdn9nzd-source/cora-core.

**Origins:** Cora's Core grew out of the memory build for Joseph's solo Dungeons and Dragons campaign, where the principles behind it were proven first. It was Joseph's idea to take what worked for a game world and try it as a memory tool for Cora herself. Every outside source we used is credited in `docs/CREDITS.md`.

**Roles:** Joseph owns the memory, sets the scope, and approves every rule change. Cora works from the protocol, keeps the records, runs the tests, and reports what they actually showed. The protocol is the single source of truth for the method. Summaries of it, including this one, are not.

## What is in it

- **Tight core file:** a curated core of stable facts, preferences and commitments, kept small under a byte budget because it is loaded into every session. Detail does not live in the core. The core points at the files that hold it.
- **Topic files:** durable detail lives in tagged notes, one fact per note, grouped by topic. Every note is classified at write time with its date, subject, scope, sensitivity, source, and a link where one applies. An unclassified note defaults to private.
- **Trial protocol:** the ten rules in `docs/RULES.md`, held in one protocol file that is the single source of truth for memory handling. The method has been primary for memory handling only since 8 December 2026. It governs how memory is stored, retrieved, classified, superseded and disclosed. It does not govern other work.
- **Supersession log:** every fact change is recorded as a dated row. The old value is kept, marked superseded, and pointed at its successor. Nothing is silently overwritten, and any later use of an old value as current is logged as a slip.
- **Manifest and skim:** a manifest of grep keys, one per tagged note, plus a canary entry. A periodic skim checks that every key is present exactly once, and the result is logged even when it is a clean zero. Silence is not a result.
- **Cold exam:** a short set of questions a fresh session must answer from the files alone, with the answer key held separately and never shown to the session being examined. The first full exam, with a restore drill from the backups, is due at the first audit on 31 December 2026.
- **Backups:** dated backup folders with SHA256 sums, kept as the revert path. A backup that has never been test restored is a hope, not a system, so the restore drill is part of the exam, not an optional extra.
- **The journey:** `docs/JOURNEY.md`, the build story in full, where the system came from, what broke while we built it, how each problem was fixed, and what is still unfinished. Its final chapter covers the peer reviews.
- **Peer review:** `docs/PEER-REVIEW.md`, what four outside reviewers made of the design across two reviews, their scores, where they converged and split, and what we adopted from them.
- **Credits:** `docs/CREDITS.md`, every outside source this system drew on, what each one contributed, and where in the repo it is used.

## What the record shows

The rules were tested at scale on 8 December 2026, in isolated synthetic sandboxes that never touched live memory. Full detail is in `docs/TESTING.md`, and the story behind the numbers, how the system was built and what broke along the way, is in `docs/JOURNEY.md`. The headline record, in the order the runs happened:

- Mass test, cold reader: 224 of 230. All six misses were one builder flaw, a question repeated identically three times with three different expected answers.
- Messy test: 212 of 212, with recorded limitations. The mess was still templated underneath.
- Hard test: 194 of 195 adjudicated. The single miss was a builder flaw, a corpus that contradicted itself.
- V4 test: 185 of 210. Every miss sat in one category, two note inference, which scored 0 of 25. Readers found the first note and stopped.
- Rule 9, written from that failure and retested on the identical test: 210 of 210, inference 25 of 25.
- Mega test, deterministic readers: 373 of 415, and a FAIL. Two critical failures came from torn and garbled notes whose values should never have been answered from.
- Mega test rerun, real LLM readers: 406 of 415, critical failures zero. Two judgement weaknesses remained, transposed year dates trusted literally, and unmarked conflicts left unresolved.
- Mega fixes retest: 110 of 110. Ambiguous dates rose from 10 of 15 to 15 of 15, implicit supersession from 7 of 10 to 10 of 10, with no regressions.
- Scale test, 100,000 notes: 5,820 questions, critical failures zero, a real LLM sample of 60 of 60, personality risk probes and the top 5 comparison standards tested at scale, with performance measured for the first time. Full report in `docs/SCALE-100K.md`.

Two rules and one clarification exist because a test failed, and each was verified by an A/B retest on the identical test before it was trusted. That is the adoption method, and it is written up in `docs/ADOPTION.md`.

## Keeping this repo in step

Working agreement, set by Joseph on 8 December 2026: this repo is the living public record of the system. Any change made to the memory system in use is also made here. Experiments go on branches and are merged into main only when settled on, the way a repo is supposed to be used.

## Honest limits

- This repo holds the design, the rules, and the test method. The real memory files stay private, because they contain a person's life, not just a method.
- The system has been verified by its own tests, on synthetic corpora, with readers who were handed the rules. That measures rule following retrieval. It does not prove the live system behaves the same way unaided.
- The cold exam on the live system is still owed, at the first audit on 31 December 2026. Until it runs, the strongest honest claim is that the method survived its sandbox campaign, including one recorded failure.
- Every test corpus so far states every fact explicitly somewhere. Only one inference shape and one date error shape have been proven. The untested shapes are listed in `docs/TESTING.md`, not hidden from it.
