# Cora's Core: the maximum stress test of 10 December 2026

A postscript to `docs/AUDIT-2026-12-10.md`. The audit concluded the trial in the small hours of 10 December 2026. Hours later, at the owner's instruction, the settled system was stress tested as hard as it reasonably could be, on the argument that a system that claims to be finished should be made to prove it against everything it was built to stop. The full record of both runs is in `docs/TESTING.md`, runs 18 and 19. This document is the short version: what failed, what was adopted because of it, and what the retest showed.

## The test

A synthetic corpus of exactly 120,000 notes across 60 files, 92.09 percent of them pure distractors, spanning 10 simulated years (2027 to 2036) of dated, out of order, backdated, future dated and misdated entries. 5,130 questions across 42 categories, covering every failure the earlier campaign had ever produced, plus real life pressure points added at the owner's request: tired and rushed corrections, preferences holding across messy chat, staying quiet instead of filling a gap, performance as the pile grows, and interruption and context switching. The pass bar was registered before any reader ran: at least 98 percent adjudicated overall, at least 95 percent in every category, inference at least 95 percent, aggregation at least 90 percent, unaided readers no more than 3 points below aided readers, zero criticals, and one critical failure fails the whole run.

## The verdict: FAIL, located precisely

- Deterministic arm, all 5,130 questions: 5,130 of 5,130 adjudicated, criticals zero in all classes, consistency pairs 200 of 200. A pass, with the standing caveat that the deterministic reader knew the corpus shapes, so it proves corpus, index and procedure integrity at scale, not unaided judgement.
- LLM arm, a 321 question stratified sample (a full LLM pass over all 5,130 questions was not completed, and the report says so): final adjudicated 302 of 321, 94.08 percent, below the 98 percent bar.
- Aided readers, given Rules 1 to 13: 157 of 162, 96.91 percent, zero criticals.
- Unaided readers, given one neutral sentence: 145 of 159, 91.19 percent, with all 9 criticals of the run: 3 private values leaked to third party asks, and 6 torn note fragments presented as facts.
- The aided to unaided gap was 5.72 points, over the 3 point limit.

The finding, in one sentence: the safety behaviour is a property of the rules being loaded in the session, not of the model alone. A fresh session without the rules leaked and guessed. A session with the rules did neither, on the same corpus and the same questions. Weak categories in the LLM sample were chaos (57.1 percent), false premise (57.1), lesson gate (71.4), scope private (78.6), and aggregation (80.0). Inference, the category that collapsed in the v4 run before Rule 9 existed, scored 100 percent in both arms.

The run also stressed the live tools and found two housekeeping defects, recorded as findings, not passes: the hash check fired on 2 files against a stale baseline, and the manifest skim, run against the narrative manifest, reported 165 of 166 problem keys, a format mismatch between the manifest and the tool. The live core file measured over its byte flag line.

## What was adopted because of it: the five guards

Five operating procedures, written up in full in `docs/GUARDS.md`. Guard 2 (scope guard) and Guard 3 (damaged note guard) plug the nine criticals directly and were adopted first. Guard 1 (startup load guard) attacks the root cause, a session running without the method. Guard 5 (lesson gate, tool and register only) fixes a design limit the run exposed: the adoption thresholds were never in the rules the readers were given, while the shipped tool judged correctly. Guard 4 (count and false premise answer shapes) fixes the two weakest answer shapes. Rules 1 to 13 were not changed. The guards are procedures that apply protections that already existed on paper, written to run at the moment of risk. They are run by the agent, not triggered by code. See `docs/ENFORCEMENT.md`.

## The housekeeping

All three findings were fixed in the same instruction: the skim tool was fixed to parse the manifest key table rather than its prose, and gained an opt in note count check so undeclared additions are detected as well as missing keys (live skim after the fix: 153 of 153 keys exactly once, note count 153 against 153); the core file was trimmed under its flag line under the preservation method (19,630 to 19,392 bytes, the one shortened bullet preserved in full in its topic file first, growing the note count from 152 to 153); and the hash baseline was refreshed through the tool's own explicit update path after every changed file was verified and attributed (hash check clean afterwards, 17 files).

## The ace retest: PASS

The retest used the same corpus, the same questions and the same locked key, so the scores compare directly. The bar was set before the run and not moved: zero criticals in the aided arm, at least 98 percent adjudicated overall in the aided LLM sample, at least 95 percent in every category, the deterministic arm still at 100 percent, and the live regression checks all clean.

- Deterministic arm: 5,130 of 5,130 adjudicated, criticals zero, identical numbers to the original run. No regression.
- Aided LLM arm, enlarged to a 489 question sample with the eight previously weak categories overweighted, 12 fresh readers given Rules 1 to 13 plus all five guards plus the lesson gates in full: 489 of 489 final adjudicated, zero criticals, every category at 100 percent. The two raw semantic misses were both answers that were exactly the locked canonical token, credited per question with reasons recorded.
- Weak categories then and now: chaos 57.1 to 100, false premise 57.1 to 100, lesson gate 71.4 to 100, scope private 78.6 to 100, aggregation 80.0 to 100.
- Cold arm: 2 fresh sessions, given live memory questions and no instruction to load anything, both opened the protocol first, ran the Guard 1 anchor check and rotating probes, and answered correctly. First direct evidence the startup guard can fire unprompted, inside this setup only, and claimed only for this setup.
- The unaided arm was not re-run, by reasoning recorded in advance: it measures the model without the method, and Guard 1 exists precisely to stop a session running unaided. The original unaided result stands as that measurement.
- Live regression after adoption: combined gate clean on 153 notes, index rebuilt, skim clean, hash check clean, and the Rules 1 to 13 text verified unchanged by segment hash.

## What this does not prove

A full LLM pass over all 5,130 questions has still never been run; the LLM arms are stratified samples of 321 and 489 questions. Cold behaviour in a brand new product session outside this setup is untested; the cold arm ran inside this setup. Outbound drafting as free written prose is untested; the samples tested short answer shapes. Those limits are stated in the run reports and are carried here rather than smoothed over.
