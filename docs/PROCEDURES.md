# Cora's Core: operating procedures

The procedures that stand alongside the thirteen rules in `docs/RULES.md`. A procedure is not a rule: it was adopted on its own evidence, it can be revised without renumbering the rule set, and the rules govern where the two ever conflict. Conflict surfacing, the first procedure adopted, is recorded at the end of `docs/RULES.md`. The derived build gate and the failure log have their own documents, `docs/DERIVED-BUILD-GATE.md` and `docs/FAILURE-LOG.md`. This document holds the rest.

## Validity dates

High stakes claims (money, dates, prices, cover, identity) carry a validity date or a recheck trigger, recorded in a small register when the claim is written down. A claim past its validity is treated as unverified and is rechecked before use. It is never treated as dropped or deleted: past validity changes the claim's status, not its existence. The register is updated in the same turn a covered claim changes, alongside the supersession log. Claims are recorded in short form, with a pointer to the dated source note; the register holds no values itself.

*Adopted 9 December 2026. At its build, the register held twelve sourced claims and none was already past its validity, and that clean zero was recorded.*

## Invariants

A short list of facts and rules that have already been corrected once and must never drift back. An invariant wins over any summary, compiled figure or derived synthesis it conflicts with, and the conflict is flagged under Rule 6 rather than silently resolved. A line enters the list only on real correction evidence, with its date and source recorded; no correction evidence, no entry. The list is capped at thirty lines so it stays a list of things that actually went wrong, not a second rule book. Supersession still applies to invariants themselves: an invariant changes by a dated correction, never by silent edit.

*Adopted 9 December 2026, with nineteen lines admitted on correction evidence and none left out for space.*

## The hash check

A standalone script, `tools/hash-check.py`, added to the shipped tools at this sync. It hashes the core files (the core file, the protocol file, the register and every topic file) and compares them against a stored baseline. Every run is logged, including a clean zero. The baseline changes only through the tool's explicit baseline update mode, used after a verified, logged edit; the check detects and logs, it never prevents and never silently accepts. A changed file with a logged edit behind it is normal. A changed file with no logged edit is a finding. In its sandbox test the tool caught a deliberately changed file by name, caught it again on repeat, and ran clean only after an explicit baseline update. The honest limit in `tools/README-tools.md` stands: a hash detects change, not a wrong fact written carefully.

## Provenance procedure (Gap 8)

An exact number, date or price in an answer carries a pointer to the dated source note, or the live source, behind it. A compiled figure in the core file, an index or a derived summary, with no pointer to a source note, is treated as absent until it is re-read at the source. A small provenance register ties the highest stakes values used in the core to the dated source note behind each, and to the evidence that note itself rests on where the note states it. At its build, fourteen values were registered and each was verified by reading its source note, not by string match alone, and no gaps were found; that clean zero was logged. One structural finding is part of the design: two registered values are phrased differently in their source notes than in the core, so a string match audit alone would have falsely flagged both as missing. Provenance checks must read the note. Tag dates in topic files remain a finding aid, not provenance, and lower stakes values are not in the register, though the procedure still applies to them at answer time.

## Provenance doctor listing, narrow form

Adopted at the audit of 10 December 2026. The weekly skim's doctor listing (see `tools/README-tools.md`) is produced and read alongside the skim, listing any unclassified, externally sourced or excluded notes, with the provenance register above as its companion. No new tool was built: the doctor already exists, and its listing already is the mechanism.

## List completeness, narrow form

Adopted at the audit of 10 December 2026, for memory and alignment work. When all of something is asked for, or a job's plan lists items, the whole set is enumerated and each item is dealt with, or named with the reason it was not. The narrow form governs completeness of reporting, not retrieval, and does not override Rule 3. A stronger retrieval sweep version of this idea was tested in the sandbox programme and did not win its treatment, so it was not adopted; only conflict surfacing won its isolated retest, and it is recorded in `docs/RULES.md`.

## The guards

Adopted 10 December 2026, after the maximum stress test, and written up in full in `docs/GUARDS.md`. The guards are operating procedures for applying protections the rules and earlier procedures already stated, at the moment of risk. They do not intercept a session that skips them (see `docs/ENFORCEMENT.md`): a startup load guard (the session checks its loaded core against disk and reads the protocol before its first memory dependent act), a scope guard (recipients named first, every note checked against them, private or unclassified material refused, every outbound check logged; this is the procedural form of the outbound gate this document's predecessors created), a damaged note guard (a torn or garbled note is met with abstention and a flag, never with a fragment presented as fact), count and false premise answer shapes, and a lesson gate procedure (adoption is judged only through the lessons register in full or the shipped lesson gate tool, never from memory). Rules 1 to 13 are unchanged by the guards. The test that produced them, and the aided synthetic retest they passed, are in `docs/STRESS-TEST-2026-12-10.md` and runs 18 and 19 of `docs/TESTING.md`.

## The synthesis retirement, recorded as a decision

The derived alignment synthesis described in `docs/ALIGNMENT.md` was retired as a source on 9 December 2026, and the retirement was confirmed at the audit of 10 December 2026. It is not followed as guidance and is never cited as evidence; the protocol, the core file and the topic files supersede it wherever they differ. The file itself is outside this repo and outside the files the agent controls: it regenerates on its own schedule, and no stop to that regeneration is claimed. The retirement is a ruling about how the file is treated, recorded here so the ruling survives even though the file does.

## Validity windows and the version 3 index

Live from 10 December 2026. A note may carry `valid_from` and `superseded_at` ISO dates in its tag. Stamps come only from tag dates, effective dates stated in the note, supersession log rows and supersedes pointers, never guessed. Missing, partial or expiry dates are left without a window and listed. `tools/memory-index-v3.py` returns current notes only by default; an as-of query returns notes whose window covers that date and marks superseded returns with their window. Unwindowed notes behave as in version 2, which stays as the fallback. The weekly Monday skim and gate routine rebuilds the index with version 3. No automatic runtime hook is claimed. Full evidence is in `docs/SINCE-PR9-2026-12-10.md`.

## Consolidation: proposal only, not installed

A read only consolidation pass may propose duplicates, conflicts, expired facts, size watch items, classification gaps, superseded notes still surfacing and broken pointers. It never applies a proposal automatically. The first build failed its manual comparison bar and was not installed. The rebuild passed its planted and comparison bars and completed Shadow Run 1 of 4; Shadow Runs 2 to 4 are still owed, so it is still not a live tool and not part of the weekly run. Specific proposals are applied only when the owner approves that document, with preservation before shortening and manifest, index and log reconciliation in the same job.

## Guard 6 and the hybrid retrieval decision

Guard 6, heard not seen, is in `docs/GUARDS.md`. Hybrid word plus embedding retrieval was tested locally and closed NO GO LIVE on 10 December 2026 because it missed locked go live bars, despite winning a reworded question set and leaking nothing. Nothing was installed. Live retrieval is version 3 word search with windows.

## The core ceiling

Adopted 10 December 2026. The always-loaded core file has a hard operating ceiling of 13,000 bytes. Project detail, build status, changing counts and hashes go in topic files or the protocol file, never core. Before any core edit, run the check in `tools/core-gate.py` and validate the complete proposed file with its propose command. If it rejects, do not write it. Preserve anything shortened verbatim first, and offset any necessary core addition in the same edit so the result is at or under 13,000 bytes. After writing, run the check again.

A direct write can bypass a tool it never calls, so a polling hook checks every 60 seconds and wakes maintenance if the core is over the ceiling. Tests on 10 December 2026: 10,986 bytes passed, 13,488 bytes was rejected, an innocent plus 101 bytes to 13,051 was rejected, an offset edit at 11,048 passed, applying an over-ceiling proposal left the target unchanged, and a live direct bypass to 13,516 bytes made the hook dry-run decision wake before the file was restored exactly. The hook is enabled. Detail: `tools/README-tools.md`.

Correction, 11 December 2026: the polling hook now wakes maintenance on any core gate failure, even under the ceiling, not only on an over-ceiling core. The dated test record above stands as history. Detection within an interval is still not prevention, and the hook is live system configuration, not code in this repo.
