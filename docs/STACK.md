# Cora's Core: the memory stack

How the memory in Cora's Core is organised. Everything is plain Markdown, readable and editable by Joseph. Nothing is opaque, and nothing in the stack acts beyond Joseph's authority.

## Layout

- **Core file (`MEMORY.md`):** the curated core. Stable facts, preferences, active commitments, and pointers to the topic files. It is kept tight and stable under a byte budget, because it is loaded into every session and a bloated core crowds out everything else. New detail goes into dated notes and topic files, not into the core.
- **Topic files (`memory/topics/`):** the detail layer. Each file holds tagged notes on one subject. A note is one durable fact, preference, decision or outcome, and carries a tag line: date, subject, scope (private or shareable), sensitivity, source, and a goal or person link where one applies.
- **Daily notes (`memory/YYYY-MM-DD.md`):** the raw day to day record. New facts land here and in topic files first, with their classification, before any summary touches them.
- **People and groups indexes:** one page per person or group, with an index ordered by closeness. These pages are the consolidated record of what Joseph has shared about each person.
- **Protocol file (TRIAL.md):** the ten rules, the contradiction log, the gap list, and the dated record of every test and amendment. It is the single source of truth for the method. If a summary of the method and the protocol disagree, the protocol wins.
- **Supersession log:** one row per fact change, naming the old value, the new value, the date, and where each lives. Any use of an old value as current, after its replacement, is logged there as a slip and counted at audit.
- **Manifest:** one grep key per tagged note, plus a canary entry that should appear in the manifest only and never in the memory itself. The skim procedure that uses it is described in `tools/README-tools.md`.
- **Backups:** dated folders holding copies of the core, the protocol, the supersession log and the topic files, with a SHA256 sums file. The revert path is a copy back, followed by a hash check against the sums. The backups stay in place permanently. They are the way back if an amendment goes wrong.
- **Alignment synthesis:** a background summary of how Cora and Joseph work together. It is classed as guidance on tone and posture only. It is never evidence for a fact and is never cited as a source. Its full treatment is in `docs/ALIGNMENT.md`.

## Retrieve order

Memory questions are answered by retrieval, not by loading everything.

1. Search the memory index for the topic at hand.
2. Read the specific topic file or daily note the search returns, in full where the fact matters.
3. Check for a supersession pointer before using any value. If a newer note replaces it, the newer note is the answer.
4. Check scope before any of it leaves a conversation with Joseph. Private stays private.
5. If the record does not hold the answer, say so. An honest gap beats a confident invention.

Plans, documents and files that are themselves the subject of a question are read in full, line by line. That is a different job from a memory question, and the two are not mixed.

## Governing rule

> Memory preserves context. The verbatim record is the source.

A summary, a synthesis, or this document saying a fact is so does not make it so. The dated, tagged note is the record. Where a summary and a note disagree, the note wins, and the summary is corrected or superseded, never the other way round.

## What this stack does not do

- It does not change the agent's core runtime. No embeddings, no graph answering path, no external service, no spend.
- It does not store credentials or secrets in memory files. Pointers name where a thing lives. Values do not travel.
- It does not guarantee the agent will read itself correctly. That is what the tests and the cold exam are for, and their results, including the failures, are in `docs/TESTING.md`.
