# Per-action isolated retest, 8 Dec 2026

After the full benchmark run and the bundled fixes retest (see docs/FULL-BENCHMARKS.md where present), the five keeper actions were retested one at a time, each action switched on alone, on the same pinned public datasets, with the same strict scorer (byte identical logic) and the same three frozen adjudication grounds. Each mini-retest was pre-registered before its readers ran. A separate small pilot retested EverMemBench interval questions (F_MH) with full-corpus iterative retrieval.

An action counted as a winner only if its target categories reached 80 percent adjudicated or improved at least 10 points adjudicated, and no regression or harm-watch category dropped more than 2 points.

## Results (adjudicated, original baseline to isolated retest)

| Action | Target results | Regression / watch | Verdict |
| --- | --- | --- | --- |
| 4, conflict-surfacing | SubtleMemory contradictory 27.6 to 60.2 percent (377) | LongMemEval knowledge-update 92.3 to 92.3 percent (78) | IMPROVED BUT BELOW FLOOR, winner, adopted |
| 2, date tool plus counting convention | EverMemBench F_TP 31.3 to 39.3 percent (300); LoCoMo temporal 91.6 to 90.0 percent (321) | LoCoMo single-hop 94.6 to 92.2 percent (841), a drop of 2.4 points | REGRESSED, not adopted |
| 1, iterative entity-driven retrieval | LoCoMo multi-hop 75.5 to 69.1 percent (282); LongMemEval multi-session 56.4 to 59.4 percent (133); EverMemBench P 46.2 to 59.3 percent (541) | LoCoMo single-hop 94.6 to 91.9 percent (841); watched LongMemEval single-session-assistant 71.4 to 69.6 percent (56) | REGRESSED, not adopted |
| 6, evidence re-read before abstaining | LoCoMo multi-hop 75.5 to 67.7 percent (282); LoCoMo single-hop 94.6 to 92.6 percent (841); LongMemEval multi-session 56.4 to 57.1 percent (133) | EverMemBench not retested, settled as no effect in the bundle | REGRESSED, not adopted |
| 3, set-completeness sweep, narrowed to list, count and sum questions only | LoCoMo multi-hop 75.5 to 64.9 percent (282); LoCoMo single-hop 94.6 to 93.2 percent (841); LongMemEval multi-session 56.4 to 60.9 percent (133) | Harm watch, SubtleMemory complementary 80.9 to 62.0 percent (361) with the sweep disabled for that shape | REGRESSED, not adopted |

## EverMemBench interval pilot (Step 3)

F_MH, 249 questions, full topic dialogue corpora, each interval endpoint hunted separately, intervals computed with the date tool. Result: 2.0 percent adjudicated in the original run to 34.1 percent adjudicated (85 of 249, all strict correct, no adjudication move-ups). The pre-registered stop rule required at least a 10 point improvement to continue; the pilot cleared it, so the verdict is not STOP. No further interval work is bundled with this change.

## Adoption record

Action 4, conflict-surfacing, is adopted as an operating procedure (not a new rule) from 8 Dec 2026:

When two pieces of evidence conflict and neither carries a resolution (no later correction, no update, no source precedence stated), do not pick a side. Surface the conflict: name both claims and state that there is no resolution. If a later or updated claim does resolve the conflict, use the resolved, updated value normally; that is a genuine update, not an unresolved conflict.

No other action from this retest was adopted. The date tool was not installed live, because Action 2 did not win. Live memory was backed up with checksums before the adoption note was appended to the trial record.
