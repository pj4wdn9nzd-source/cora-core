# Derived build gate

Status: in main. Adopted as a standing operating procedure at the audit of 10 December 2026, and brought into main at the alignment sync of the same date, in this final audited form. The trial branch that carried it is closed; its record is in `docs/CLOSED-TRIALS.md`. This document describes a system change that is live in the local system it documents.

## The problem it solves

A register, tracker, report or summary is a derived surface: it is built from other records, not from its own live destination. If a completion is recorded in the source records but the register is not updated in the same turn, the next build copies the old register faithfully and presents settled work as still waiting. The build looks correct and is wrong. Synthetic example: a review card says stage three is still to run, because the register was drafted from a note written before stage three was scored and locked, and no check compared the card against the scoreboard before publishing.

## Rule 1: a register is a derived index only

Source records, the supersession log, and live destinations are the sources of truth. A register or index derived from them never outranks a later dated source, and it is never sufficient evidence for a status on its own.

## Rule 2: the pre-build gate

Before any derived surface is built or rebuilt:

1. Read the failure log first, for any entry covering this task type.
2. List every open status claim in the draft: waiting, pending, still to run, not yet decided, still owed, or equivalent wording.
3. Live check each listed claim in that build turn, against its live destination or its latest dated source.
4. Where sources conflict with no supersession marker, date order decides which is current, and the conflict is flagged rather than silently resolved.
5. Record, per item, the source checked, the date checked, and the verdict. A clean gate still gets a written record: what was checked, where, and when. Silence is not a result.
6. No gate record, no publish.

A status does not flip to done on the say so of the worker who did the job, and a pending line is never repeated without a live check first. Those two principles already exist in the rule set; this checklist is where they are checked at build time, if the checklist is followed. It is procedure only: no code blocks a build that skips it. See `docs/ENFORCEMENT.md`.

## Rule 3: same-turn definition of done

A completion is not done until, in the same turn it completes: the source record is updated, any register that tracks the item is updated, any stale note it replaces is superseded with a pointer kept alongside the original, and the supersession log gets its row. If any of those four is missing, the status stays in progress and is reported that way.

## Rule 4: event driven sync, weekly check as backstop

A change to a register triggers a rebuild of any surface derived from it in the same turn, after the gate has been run and recorded. A periodic sync check still runs, but as a drift detector only. It is not the primary updater, and a long gap between checks is not an excuse a stale surface can hide behind.

## Checklist form

The live system keeps a step by step checklist beside its tools, with the same steps as Rule 2, plus two publish checks: section counts in the rebuilt surface must match the corrected register exactly, and no settled card may carry a request or decision button, or a recommendation block describing its work as still to do.

## What this does not do

It does not delete registers or trackers. The failure mode was not having an index, it was treating the index as truth and building from it unchecked. It also does not add more periodic checks as the main fix: timing was not the root cause, source hierarchy and a missing gate were.
