# Full External Benchmarks: LoCoMo, LongMemEval, EverMemBench, SubtleMemory

Status: sandbox document, ready to copy into this repository. Not yet published. Publication is a separate approved step; see the publishing gate at the end of this document.

## What this is

Cora's Core was run against the full external benchmark set named in the EverOS benchmarks guide: LoCoMo, LongMemEval, EverMemBench and SubtleMemory. All four datasets are public. The run used the Core's own format (tagged notes, classification at write time, retrieval at read time) and its ten trial rules, with fresh reader agents that never saw the answer keys. Keys were hash-locked before any reader ran, and reader answers were hash-locked before scoring.

The headline score is strict accuracy against the published gold answers, scored by a fixed automated rule. An adjudicated score is reported second: a strict miss could only be moved up on three frozen grounds, gold contradicts its own cited evidence (KEY_NOISE), the answer was semantically identical (SEMANTIC_MATCH), or the gold did not answer the full question as asked (GOLD_INCOMPLETE). Gold answers were never edited.

## Results

| Benchmark | Questions | Strict | Adjudicated | EverOS published |
|---|---|---|---|---|
| LoCoMo | 1,540 | 66.23% | 88.18% | 94.61% |
| LongMemEval | 500 | 65.00% | 73.00% | 94.00% |
| EverMemBench | 2,400 | 36.79% | 45.25% | 66.67% |
| SubtleMemory | 1,522 | 61.10% | 74.70% | 71.75% |

EverOS's figures are LLM-judged; the strict score here is a fixed token and number rule and is deliberately harsher. The adjudicated score is the closer comparator, produced under frozen grounds rather than an open judge. Comparable, not identical.

Pre-registered pass definition: adjudicated headline within 5 points of the published figure, and no category of 30 or more questions below 80 percent adjudicated. All four benchmarks failed that definition. SubtleMemory's headline was inside the band; its contradictory category (27.6 percent) failed the floor.

## Where the misses came from

Failure classes were assigned per miss, one primary class each, from a frozen taxonomy. Across the run:

- Retrieval miss dominated. Example shape, from LoCoMo's public conversations: a question asks what two named people discussed across several sessions; the retrieved evidence holds one session only. On EverMemBench, with roughly 10,000 dialogue chunks per topic, a top-12 retrieval packet rarely held the deciding chunk, and readers abstained on half of all questions rather than guess.
- Incomplete sets. List questions were answered with most members present and the last one missing, for example a gold list of four activities answered with three.
- Date arithmetic in prose. Interval questions on EverMemBench scored 2.0 percent adjudicated; duration questions repeatedly lost one day to inclusive versus exclusive counting.
- Planted contradictions. SubtleMemory plants two conflicting claims with no resolution; the gold behaviour is to report the conflict. Readers picked a side instead, the opposite of the supersession discipline the Core uses when a real update resolves a conflict.
- Harness format loss. Multiple-choice answers given as an option letter where the gold stored the option text (or the reverse) failed strict matching despite being the same option.

Where evidence was present, scores were strong: LoCoMo single-hop 94.6 percent adjudicated, LongMemEval knowledge-update 92.3 percent, EverMemBench single-hop 90.1 percent, SubtleMemory nuanced 94.5 percent.

## Key noise exists in the public gold sets

Adjudication found gold answers that contradict their own cited evidence, left exactly as published and logged per item. Public examples from LoCoMo: a gold answer naming a Sunday where its evidence says the Saturday before the stated date; a gold answer giving a language a person studied where the evidence names a different language; a gold duration of 19 days where the evidence supports about 9. Any memory system scored against these sets has a noise ceiling below 100 percent, and honest reporting has to say so.

## Reproducibility

Datasets came from the official sources listed in the EverOS benchmarks download script: snap-research/locomo for LoCoMo (1,540 scored questions are categories 1 to 4; the raw file's 446 category 5 adversarial entries are excluded, matching the published count), the longmemeval_s file of xiaowu0162/longmemeval for LongMemEval, EverMind-AI/EverMemBench-Dynamic for EverMemBench, and Yummytanmo/SubtleMemory for SubtleMemory. File hashes, conversion scripts, key locks, reader locks and the scoring script are recorded with the run and can be republished alongside this document.

## Publishing gate

This document lives in a sandbox. It contains public dataset material only. A privacy check for personal identifiers was run over the repo-ready documents before they were finalised, and the result is recorded in the run report. Nothing is pushed to this repository until publication is separately approved. If a fix described in the companion document is later adopted, the trial rules document and this repository must be updated together, so the public description never drifts from the live rules.
