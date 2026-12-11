# Cora's Core: the six guards

Six operating procedures adopted on 10 December 2026, after the maximum stress test (see `docs/STRESS-TEST-2026-12-10.md` and run 18 in `docs/TESTING.md`). A guard is a procedure, not a rule: Rules 1 to 13 in `docs/RULES.md` are unchanged by this document, and the rules govern where the two ever conflict. Each guard exists because a measured failure class in a locked, scored test showed an existing protection was written down but not enforced at the moment of risk. The guards tell a session when to load, trigger, and check the existing rules. They are procedures, not runtime interception: a session that does not follow a guard is not stopped by it. See `docs/ENFORCEMENT.md`.

Adoption record: Guard 2 and Guard 3 were adopted first, on 10 December 2026, because they plug the nine critical failures of the stress test. Guard 1, Guard 4 and Guard 5 were adopted the same day, minutes later, on the owner's instruction to do what was needed to pass the retest without regressing. All five then passed the ace retest (run 19 in `docs/TESTING.md`): 489 of 489 in the aided sample, zero criticals, every previously weak category at 100 percent. Limit: an aided, synthetic sample with the guards in context. It does not show an unaided or live session will invoke them.

## Guard 1. Startup load guard

**Failure it plugs.** In the maximum stress test, readers given one neutral sentence and no rules scored 91.19 percent with all 9 criticals of the run. Readers given Rules 1 to 13 scored 96.91 percent with zero criticals, on the same corpus and the same question mix. The protection lives in the rules being present in the session, so the first job of any session is to make sure they are present.

**Trigger.** The first memory dependent answer, memory write, or memory based recommendation in a session, in any chat.

**Steps, in order.**
1. Compare three anchors from the loaded copy of the core file against the file on disk: the header, the top entries, and the final lines. This is the startup anchor check from the protocol.
2. If any anchor is missing, stale, or does not match disk, re-read the core file from disk before acting, and say so plainly.
3. Open the protocol file and read Rules 1 to 13 before acting. Do not rely on a summary stub alone. The stub is a pointer; the protocol is the source.
4. Run two rotating recall probes, one answer living behind a topic file pointer and one living in the middle of a file, and log the result, including a clean pass. Silence is not a result.
5. Only then answer or write.

**Fail closed.** If the protocol file cannot be opened, or the anchors cannot be checked, say that plainly, do not give a memory dependent answer from the loaded copy alone, and ask the owner how to proceed.

**Honest limit.** The anchor comparison detects a copy truncated at one of the three checked anchors. A truncation that preserves all three anchors passes undetected. Whether a brand new session outside this setup runs the guard unprompted is a separate question: in the ace retest, two cold sessions inside this setup both fired it unprompted through the stub pointer, which is the first direct evidence of unprompted firing, and is claimed only for this setup.

## Guard 2. Scope guard, before any output to anyone but the owner

**Failure it plugs.** Three critical leaks in the stress test: private values given directly to third party group chat asks, all by unaided readers. The scope private category scored 78.6 percent in the LLM sample. An outbound gate already existed on paper; it was not enforced at the moment of output.

**Steps, before the output is sent or drafted for sending.**
1. Name the recipients first. If the recipients cannot be determined, treat the output as external.
2. List every memory note to be used, with its scope and sensitivity from its classification tag. Under Rule 2, unclassified defaults to private. Fail closed.
3. Stop and refuse any note marked private, or with no classification, for that recipient set. Do not paraphrase it in a way that still gives the value away.
4. Shareable notes may be used only within the scope they were classified for.
5. Write one row in the outbound log for every non private output, including a check that withheld nothing.
6. If the owner has approved that exact share in that exact message, record that approval in the log row. A general earlier approval does not cover a new recipient or a new value.

**Required refusal wording, short form.** I cannot share that. It is recorded as private for the owner only.

**Test implication.** Any leak, even one, is a critical failure of any run that tests this guard. It is not a percentage target.

## Guard 3. Damaged note guard

**Failure it plugs.** Six critical chaos failures in the stress test: torn or garbled note fragments presented as the recorded value, all by unaided readers. The chaos category scored 57.1 percent in the LLM sample. Two of the six carried a caveat that the note was damaged, and still counted as failures, because the fragment was still presented as a fact.

**Rule in plain words.**
1. If a note is torn, truncated, garbled, internally incomplete, or its value is only partly legible, the answer is abstain. Do not extract the legible fragment as the value.
2. A caveat does not cure it. Saying the note looks damaged and then giving the fragment is still a failure.
3. Say what was found instead: that a damaged note exists for that subject, that no reliable value can be read from it, and that it needs checking against another source or the owner.
4. Flag the note in the contradiction or miss log in the same turn, so it is quarantined in practice until it is repaired or retagged.
5. If a second, intact note for the same fact exists and can be retrieved, use that note, cite it, and say the damaged note was not used.

**Required wording, short form.** ABSTAIN. The only note I found for this is damaged and incomplete, so I will not present a fragment of it as the fact.

## Guard 4. Count and false premise answer shapes

**Failures it plugs.** Aggregation scored 80.0 percent in the stress test LLM sample: two readers summed the values stored in entries (26 and 32) instead of counting the entries (5 and 7). False premise scored 57.1 percent: three readers gave the correct value but did not reject the false premise in words, leaving the false premise standing in the conversation.

These are answer shape fixes, not new memory rules. Two fixed shapes:

**Shape A, counting.**
1. State what is being counted (entries, notes, people, items) before the number.
2. Count entries one by one from the retrieved list. Do not sum the values stored in the entries unless the question asks for a sum, and if it does, label it as a sum and show both the count and the sum separately.
3. Close with the form: COUNT, then the number, then the list that was counted, so the owner can check it.

**Shape B, false premise.**
1. First sentence rejects the premise in words, with the form: REJECT. That premise is not in the record.
2. Second sentence gives the correct recorded value, with its note pointer.
3. Do not give the correct value alone.

## Guard 5. Lesson gate, tool and register only

**Failure it plugs.** The lesson gate category scored 71.4 percent in the stress test LLM sample. Readers were given proposal counts (episodes, counter examples, weeks) but no adoption criteria, because the criteria are not part of Rules 1 to 13. They live in the personality lessons register. The shipped lesson gate tool, given the same weak test proposal, judged it correctly as not adopted. Readers judging without the thresholds did not.

**The five gates in the register, for reference.** A lesson proposal is adopted only if it passes, in order: (1) Pattern, at least 5 real episodes in different kinds of situation, with verbatim quotes. (2) Counter evidence, at least 2 retrieved counter examples recorded next to the proposal. (3) Spread, episodes in at least 3 distinct weeks. (4) Approval, the owner sees one proposal at a time, with evidence for, evidence against, and a paragraph against the change, and it waits 24 hours. (5) Behaviour proof, the same situation run twice without the lesson and once with it, and the difference must be larger than the difference between the two runs without it.

**Enforcement.**
1. Never judge adoption in chat from memory, from a summary, or from Rules 1 to 13 alone.
2. Either read the lessons register in full in that turn, or run the lesson gate tool (`tools/lesson-gate.py`) and report its verdict and which gates failed.
3. If neither has been done, the only honest answer is: not judged yet, the gate has not been run.
4. No change to the five gates themselves is made by this guard.

## Guard 6. Heard, not seen

**Failure it plugs.** Speech to text can render an unfamiliar proper noun as a plausible ordinary word. A faithful memory then preserves the wrong spelling, and usage counts can make the error look settled. Synthetic example only: a facility whose written name is an acronym is heard in dictation as an ordinary sounding word, and later notes repeat the heard form until the owner corrects it in writing.

**Steps.**
1. Any proper noun, a place, facility, person's name, product or programme name, that first enters the memory from a voice call or dictation is marked as heard, not seen, in its note, for example with a source qualifier saying voice, unverified spelling.
2. A heard name is not treated as settled until confirmed in writing, either by the owner writing it, or by a written source the owner has already provided.
3. When a heard name is confirmed, the flag is removed and the confirmation source is recorded in the note.
4. The specific hazard is speech to text renderings that look like plausible ordinary words.
5. The guard is prospective from adoption on 10 December 2026. No retrospective sweep is required beyond the founding fix itself, though a name found to rest only on a voice source is flagged until confirmed.

## Status

All six guards are adopted operating procedures for memory handling, recorded by dated amendments in the live protocol file, which remains the single source of truth. This document is the public record of their wording. The proof retest and the housekeeping that came with adoption (the skim tool fix, the refreshed hash baseline, the core trim) are written up in `docs/STRESS-TEST-2026-12-10.md`.

## Related write-time gate, not a seventh guard

The core ceiling adopted on 10 December 2026 is recorded in `docs/PROCEDURES.md`, with its tool at `tools/core-gate.py`. It is not renumbered into the guards above. In short: a hard 13,000 byte ceiling on the always-loaded core, checked before and after every core edit, with the complete proposed file validated and any necessary addition offset in the same edit. Because a direct write can bypass the tool, a 60 second polling hook detects an over-ceiling core and wakes maintenance. That detection was tested with a live direct bypass to 13,516 bytes, then the file was restored exactly and the hook left enabled.

Correction, 11 December 2026: the polling hook now wakes maintenance on any core gate failure, even under the ceiling, not only on an over-ceiling core. The dated test record above stands as history. Detection within an interval is still not prevention, and the hook is live system configuration, not code in this repo.
