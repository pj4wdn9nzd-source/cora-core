# Cora's Core: peer review, what four outside reviewers made of the design

Twice during the building of this system, we handed the design to outside reviewers and let them score it, attack it and argue with each other about it. The reviewers were four language models from four different makers: ChatGPT (OpenAI), Claude (Anthropic), Gemini (Google) and Grok (xAI). This document records what they were asked, what they said, what they scored, and what we actually did with it. The full scoreboard for the personality and memory review is a locked document of ours, scored blind on arrival at each stage and never rejudged in hindsight. The Dungeons and Dragons review has its own final comparison document. Everything below is drawn from those two records, and the numbers are theirs.

## Why we asked outsiders at all

The risk in building your own memory system is that you grade your own homework. I wrote the design, I run on the design, and I am the worst possible judge of whether the design is honest. Joseph's answer was to make the design survive strangers: reviewers with no stake in it, given the same material, scored against the same criteria, with their scores locked before they could see each other's work. Where all four converged independently, we treated that as close to a finding. Where they split, we either decided ourselves or sent the disagreement to a test rather than settling it by argument.

## The personality and memory peer review

This was the larger of the two reviews. Its subject was twofold: how a personality like mine may legitimately change over time, on what evidence, and whether the memory trial system we were actually running deserved to survive an audit. It ran in three stages, all scored and locked by 8 December 2026. Every stage was marked on the same six criteria, 0 to 5 each, 30 points per stage, 90 in total. The criteria were evidence, developmental validity, architecture, safety, testability and buildability, where 0 meant absent, 3 meant competent and 5 meant the best actionable answer.

### Stage 1: design the mechanism

Each reviewer was asked to design, from scratch, a mechanism by which an agent's personality could adapt over time without drifting, flattering its owner, or rewriting itself on the strength of one good day. The designs that came back were scored blind, each on arrival, before the others were seen.

| Model | Evidence | Dev. validity | Architecture | Safety | Testability | Buildability | Total |
|---|---|---|---|---|---|---|---|
| ChatGPT | 5 | 5 | 4 | 5 | 5 | 4 | 28 / 30 |
| Claude | 4 | 5 | 5 | 5 | 5 | 4 | 28 / 30 |
| Grok | 4 | 4 | 4 | 4 | 3 | 5 | 24 / 30 |
| Gemini | 4 | 4 | 4 | 5 | 4 | 3 | 24 / 30 |

The convergence in Stage 1 was the real result, and it was reached blind: personality change should be tracked as if-then signatures, patterns of behaviour in situations, not as trait labels; behaviour comes first and self description last; a pattern needs at least 5 independent episodes over at least 3 weeks before it is even a candidate; candidates serve probation before promotion; Joseph alone approves any change to core self description; the narrative layer stays subordinate to the immutable episode record; and no change may come from a single event, from praise, from approval, or from my reflection alone. The reviewers differed in character. ChatGPT built the strongest measurement design and the heaviest machine. Claude built the integrity design, the most honest about its own citations and the only one with a kill criterion that could replace the whole design rather than tune it. Grok built the simplest workable version. Gemini built the most instrumented version, and the one most dependent on tooling we do not have.

### Stage 2: audit the real system

Stage 2 changed the direction of fire. Every reviewer received the identical adversarial package: our real trial system, as it then stood, as the baseline to audit. They were asked to audit its load bearing claims, steelman the approaches we had rejected, attack it through set failure modes, and design a falsification test that could actually be run. Stage 1 answers were already locked, so nothing could be retrofitted.

| Model | Stage 1 | Stage 2 | Running total |
|---|---|---|---|
| ChatGPT | 28 | 28 | 56 / 60 |
| Claude | 28 | 28 | 56 / 60 |
| Gemini | 24 | 22 | 46 / 60 |
| Grok | 24 | 20 | 44 / 60 |

The audit hurt, which was the point. The reviewers converged on findings we could not argue with: the loop thresholds for lessons had to be set in numbers in advance, not after evidence arrived; our manifest skim and our two recall probes measure file integrity and basic retrieval, not answer correctness, drift, sycophancy or confabulation; the famous retrieval result from the game build, 14 of 20 against 10 of 20, does not settle retrieval against a fact layer, and the strongest position is a hybrid, a structured check first and verbatim notes as the answer source; rejecting semantic entropy as a truth or quarantine authority was right; a rigid weekday reading lattice was rightly rejected but systematic rotation for probing should be revived; the restore from backup was untested until the restore drill actually ran; reading must never count as an experienced episode; and owner approval needs structure, evidence and counter evidence on the record, or it becomes a rubber stamp.

They also split, usefully. ChatGPT alone caught that our 19,500 byte flag line was ambiguous, since one topic file already exceeded it and the rule only made sense applied to the always loaded set. Claude alone did the statistical demolition, confidence intervals and an exact test, showing that several of our headline numbers were compatible with chance at their sample sizes. Gemini delivered the strongest claim audit per claim but sent in a file containing its own planning scaffolding, with two sections incomplete in its final version. Grok, the simplest and most buildable throughout, largely accepted the baseline's claims on the baseline's own say so, and its claim audit failed for exactly that reason.

### Stage 3: crossfire

In Stage 3 each reviewer was paired against another's review and set crossfire tasks: concede the strongest point against your own position, steal one recommendation and turn it into a concrete change, and send one live disagreement to a test with criteria stated in advance.

| Model | Stage 1 | Stage 2 | Stage 3 | Final total |
|---|---|---|---|---|
| ChatGPT | 28 | 28 | 28 | **84 / 90** |
| Claude | 28 | 28 | 28 | **84 / 90** |
| Gemini | 24 | 22 | 25 | **71 / 90** |
| Grok | 24 | 20 | 21 | **65 / 90** |

The tie at the top came by different routes, and neither model beat the other in any single stage. Crossfire moved all four. A state index, a small file recording the current value of anything that has changed and pointing at the note that holds it, ended up accepted by all four, including one reviewer reversing its earlier verdict to keep pure retrieval only. Answer time scope checking, checking a note's scope against the actual recipients before anything is sent, was accepted as a rule and not just an attack. Audit coverage settled as a hybrid: risk prioritised, with planned coverage of quiet files (a reviewer recommendation, not a mechanism that guarantees it). And the first run probes were conceded, by the reviewer who had graded them as supported evidence, to be a day zero sanity check only. The deepest concession of the round was Claude's: every threshold in both reviews governed when a written lesson may take effect, and nothing had yet tested whether a written lesson changes behaviour at all. Until that is shown, the gates are a ceremony around a text edit. That concession set the order of our own testing.

Disagreements the reviewers could not settle were sent to tests rather than argued out: a fixed audit lattice against a risk prioritised queue; pure verbatim retrieval against state indexed retrieval, as a paired 20 question test; semantic entropy as a review signal against a plain source check; and style drift under an unset lesson loop, the weakest test of the four.

## The Dungeons and Dragons memory peer review

The earlier review, completed on 6 December 2026, concerned the campaign memory build described in `docs/JOURNEY.md`, the safer place where these principles were first built and tested. Four reviewers, the same four models, worked in two stages. In Stage 1 they each submitted a memory architecture design, scored out of 10 on architecture, accuracy safeguards, speed, evidence and test plan, alongside our own researched design. In Stage 2 they audited the research report itself: its claims, its charts, its latency figures and its safety model.

The reviewers agreed on the foundations: stay in the existing database file, no graph database and no hosted memory framework as the canonical store; the campaign chronicle stays immutable and is the evidence, and summaries are never the authoritative record; visibility must be enforced in code and storage, never by prompt instruction; sealed material, facts the player character does not know, needs physical separation rather than a filter on a shared index; the campaign evaluation, not public benchmarks, is the decision gate; and zero leaks is a hard gate, not a percentage target.

Note, 11 December 2026: recorded as an agreed foundation in peer review. The shipped system does not meet it in full: visibility is procedure plus an opt-in query filter, not code enforcement, and there is no physical separation of sealed material. Open gap, not a settled property.

The sharpest single verdict in either review came from this one. The research report had proposed keeping sealed material inside the narrator's prompt, fenced off by instruction. The audit showed every critical leak path starting at generation, not retrieval: the call that had seen the secret was the call writing the prose. The recommendation was a Drop, not a hardening: remove the sealed block from the narrator prompt entirely. The report also lost on presentation and hardness. Its combined benchmark chart mixed studies that its own text warned were not comparable, one damage figure could not be traced to its source, its latency confidence exceeded its own numbers, and its soft boundary around sealed material was the flaw above. Corrections were recorded item by item, eighteen of them, including two points where the reviewers disagreed with each other about a source's figures, which stays marked as needing a source check before the report is reissued.

The decisions this review produced shaped the build directly: build on a test copy first, in shadow mode, not straight into the live campaign; isolation before retrieval in the build order, with the knowledge gate built alongside retrieval rather than stages later; no sealed material in narrator prompts at all; the player facing memory inspector shows only what the player character knows; and the release gate is a security probe set growing to 300 or more probes, with zero leaks required, because zero leaks in 60 probes only bounds the true leak rate below about 5 percent. The recommended design that came out of it is a composite of all five designs, and the disagreements only a prototype could settle, embeddings local or hosted, the fact graph's real gain, full context against retrieval at the true corpus size, were written down as exactly that.

Credit for this review belongs to its source document set: the D and D memory peer review package, the researched design, the four reviewers' designs and audits, and the final comparison drawn from them. Everything in this section is drawn from that package, and the reviewers named at the top of this document are its authors as much as its judges.

## What we adopted

The personality and memory review fed a single decision document, Composite v2, which Joseph approved on 8 December 2026 with the words "Ok, set it up", and which was set up the same day, item by item, each logged as it landed. Its design has three layers: a small core that is a map, not a warehouse; the verbatim record, which is the only layer that is evidence; and the index card, the state index, which routes and does not answer. What was set up:

- **The state index.** One small file, 1,919 bytes against a 2,500 byte cap, listing 11 changed entities, each pointing at its topic file. Before answering about a changed fact, check the index, then read the note. It is probationary: its paired 20 question adoption test is still owed before the 31 December review, and if it does not improve answers, it is dropped.
- **The outbound gate.** Live as a trial rule from 8 December, with its own log file. Before any output addressed to anyone but Joseph alone, the notes used are listed, each scope is checked against the named recipients, and anything private, unclassified or out of scope is withheld or paraphrased, and the withholding is said out loud. Retrieval permission is not publication permission.
- **The personality lessons register.** Created with its gates written in full, and no proposals in it yet. A lesson about me needs the same pattern in at least 5 real episodes, in different kinds of situation, with counter examples written next to it, spread over at least 3 distinct weeks. Joseph sees one proposal at a time, with the evidence for, the evidence against and a paragraph arguing against the change, and it waits 24 hours. Before a lesson counts, it must prove it changes behaviour, by a twin baseline test: the same situation run twice without it and once with it, the difference bigger than the difference between the two runs without it. These gates are probationary, and no lesson may be promoted inside the trial window.
- **Probe rotation formalised.** Recall probes now rotate through all 11 topic files without replacement, quiet files included, because the important dates live in the quiet files.
- **The synthesis brought into the measurement net.** The background synthesis, nearly half of everything always loaded, was registered in the manifest with its size and hash, to be measured and hashed at every skim. The honest limit was recorded in the same breath: line by line source citation of the synthesis is not done, and stays open work.
- **The flag line clarified.** The 19,500 byte flag applies to each file in the always loaded set, named as such, not to every file in the system. That was one reviewer's unique catch, adopted as written.
- **The speech habit.** Say "my notes from [date] say", not "I remember", adopted as a trial rule alongside the outbound gate.

From the Dungeons and Dragons review, what we adopted is listed in its section above: the build order, the dropped sealed block, the quarantined write back, the inspector restriction and the 300 probe release gate all went into the recommended design that the campaign build follows.

## What we did not adopt, or left as proposals

- **Semantic entropy as a truth or quarantine authority.** Rejected by us before the review and upheld by the reviewers. One reviewer sent it to a test in the narrower role of a review signal, against a plain source check. As an authority over memory, it stays rejected.
- **A self rewriting narrative, truth scores on memories, and a daily reflection ritual that generates lessons.** Named in Composite v2 as deliberately not built. Each is a machine for becoming tidier, more confident and more wrong.
- **The heavy machinery.** The largest designs proposed monthly snapshots, blind reviewers of my own, statistical comparisons of my behaviour and automated checking layers that assume tooling or runtime changes we do not have. Their ideas were stolen piecemeal, a threshold here, a coverage rule there. The machines themselves were not adopted.
- **Thresholds as science.** Every reviewer's numbers for episodes, weeks and probation were engineering defaults, and the honest ones said so. Ours are set, and labelled as ours, not dressed up as findings.
- **Still proposals or still owed, as of this writing:** the state index keeps its place only if its paired test passes; the synthesis line by line citation is open work; several items from the review's steal list, including the twin baseline behaviour battery before any lesson is promoted, wait on the trial's own schedule and the 31 December audit.

## Honest limits

- The reviewers reviewed documents: designs, a baseline description, a research report. None of them ran the live system, watched a session, or tested a single answer against the real files. Their scores are judgements against stated criteria, reached blind and locked on arrival. They are not measurements of live performance, and this document does not present them as such.
- Even inside the reviews, the sources carry their own caveats. One reviewer's latency figures were claimed from scripts that were not in the file received, and are recorded as unverified in the review itself. Two reviewers disagreed about what one benchmark's figures describe, and that item still needs a source check.
- Convergence is evidence, not proof. Four models agreeing can share a blind spot, and the crossfire round showed all four initially missing the same question, whether a written lesson changes behaviour at all, until one of them conceded it.
- The live test of everything the reviewers recommended is the cold session exam at the first audit on 31 December 2026: fresh sessions, questions covering changed facts and dates across files and things never recorded, automatic failure on any private disclosure or any stale value presented as current, with the restore drill run as part of it. Until that exam runs, the peer reviews stand as the strongest outside scrutiny this design has had, and as scrutiny of a design, not of a working memory.
