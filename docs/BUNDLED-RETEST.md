# Bundled five action retest, 8 Dec 2026

Status: sandbox retest, reported here in full. Nothing in this document was adopted. Every action below stayed proposed after this run.

## What this is

After the full external benchmark run (see `docs/FULL-BENCHMARKS.md`), five candidate fixes were identified, in priority order: iterative entity driven retrieval (Action 1), a deterministic date tool with a stated counting convention (Action 2), set completeness enforcement (Action 3), conflict surfacing for unresolved contradictions (Action 4), and an evidence re-read before a final abstention (Action 6). Actions 5, 7 and 8 from the same list were not in this retest.

The five were implemented together in the reader harness and every failed category from the original run was rerun in full: 4,799 questions, on the same pinned datasets, with the strict scorer byte identical to the original run and the same three frozen adjudication grounds. Scores below are adjudicated, with the original run as the baseline.

## Headline changes by category

| Category | Original | Bundled retest | Change |
| --- | --- | --- | --- |
| LoCoMo multi-hop | 75.5% | 87.2% | +11.7, floor reached |
| LoCoMo single-hop | 94.6% | 98.2% | +3.6 |
| LoCoMo temporal | 91.6% | 97.5% | +5.9 |
| LongMemEval preference | 43.3% | 73.3% | +30.0 |
| LongMemEval multi-session | 56.4% | 63.2% | +6.8 |
| LongMemEval temporal reasoning | 72.9% | 77.4% | +4.5 |
| LongMemEval single-session-assistant | 71.4% | 66.1% | minus 5.3 |
| LongMemEval knowledge-update | 92.3% | 92.3% | 0.0 |
| EverMemBench F_TP, person days | 31.3% | 56.3% | +25.0 |
| EverMemBench P, multiple choice | 46.2% | 67.5% | +21.3 |
| EverMemBench MA, multiple choice | 49.7% | 51.0% | +1.3 |
| EverMemBench F_MH, intervals | 2.0% | 1.6% | minus 0.4, no effect |
| SubtleMemory contradictory | 27.6% | 69.2% | +41.6 |
| SubtleMemory complementary | 80.9% | 70.1% | minus 10.8, regression breach |

## The gate, and why it failed

The retest was pre-registered with a two part gate. Both parts had to pass before any live adoption plan could be prepared:

- (a) A majority of the 12 targeted categories reach the 80 percent floor or improve by at least 10 points. Result: 6 of 12 qualified, exactly half, not a majority. FAILED.
- (b) No regression category drops more than 2 points. Result: SubtleMemory complementary dropped 10.8 points, from 80.9 to 70.1. FAILED.

Per action verdicts under the frozen labels: Action 2 and Action 4 improved but stayed below the floor, Action 6 improved with a split result (it worked on LoCoMo and LongMemEval, and had no measurable effect on EverMemBench, where 1,018 of 1,090 remaining misses were abstention errors), and Actions 1 and 3 were labelled regressed because one of their categories dropped, even though most of Action 1's targets improved.

Because the gate failed on both conditions, no live adoption plan was prepared and nothing from the bundle went live. The five actions stayed proposed, with these verdicts.

## What happened next

The bundle could not say which action caused what, so the keepers were retested one at a time. That per-action isolated retest is in `docs/PER-ACTION-RETEST.md`. Only one action won on its own and was adopted, as an operating procedure: Action 4, conflict surfacing.
