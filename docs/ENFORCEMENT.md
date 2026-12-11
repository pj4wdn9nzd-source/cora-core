# Enforcement: what code does, what detectors do, what procedure does

This is the honesty table for Cora's Core. There is no runtime hook
inside the agent that intercepts every memory read, write or answer.
Nothing in this repo can make a session load the rules, call a tool,
read a listing, or refuse an output. What exists is three different
strengths of protection, and they should never be described as one.

- **Code enforced when run.** The tool's own output or refusal is
  determined by code, for the inputs it was given, on the path that
  called it. It says nothing about paths that never call it, direct
  file reads, the always loaded core, or a stale index.
- **Detector only.** Code lists, flags or logs a problem after or
  beside the fact. A person or session must read the listing and act.
  A clean listing means no listed pattern was found, not that the
  memory is correct.
- **Procedure only.** Written instructions for the session. Tested
  behaviour in a named test is evidence about that test, usually
  aided and synthetic. It is not interception and not a guarantee
  in live use.

Where a rule has both a code path and a procedural remainder, both
are stated. Test evidence is in `docs/AUTOMATED-TESTS.md` and the
`tests/` suite for tool behaviour, and in `docs/TESTING.md` for
reader campaigns, each with its own limits. A passing synthetic
test does not upgrade a procedure into code.

## The thirteen rules

| Rule | Strength | What actually happens, and the blind spot |
| --- | --- | --- |
| 1, beat sized notes | Procedure only | No tool measures whether a note holds one fact. The core gate caps core bullet length when run, which is a proxy for the core only, not topic notes. A bundled note indexes and retrieves without complaint. |
| 2, classify at write time, unclassified defaults private | Procedure only, with detectors | Nothing blocks an untagged or wrongly tagged write. The doctor lists missing scope or trust when run. The index stores an empty scope for an unclassified note, so a `--scope shareable` query excludes it, but a default query with no scope filter can return it, and a direct file read sees it. Fail closed is therefore a reader instruction, not a storage property. |
| 3, retrieve, do not load everything | Procedure only | The index makes targeted retrieval possible. Nothing stops a session loading whole files, answering from the injected core alone, or skipping retrieval. |
| 4, supersession, not overwrite, date order for unmarked conflicts | Code enforced when run, for stamped notes in the index; procedure for the rest | A current index query excludes notes whose stamps say future or superseded, and follows a recorded successor pointer under its filters. Writing the stamp, the pointer and the log row, not overwriting the old note, and resolving unmarked conflicts by date are all procedure. An unstamped stale note is returned as current. A wrong stamp or pointer is obeyed faithfully. |
| 5, fact layer is infrastructure only | Procedure only | No code knows whether an answer came from the verbatim note or a summary, index row or state index. |
| 6, contradiction flags | Procedure only | No live tool detects a semantic contradiction between two notes. Pointer and skim checkers find structural faults only. A conflict nobody notices is never logged. |
| 7, stable, tight core | Code enforced when run, plus a detector; procedure for content quality | `core-gate.py` rejects a proposed core over the ceiling, over the bullet cap, or matching its banned project detail patterns, and a rejected apply leaves the target unchanged. A direct write that never calls it bypasses it. In the live system a polling hook then detects a gate failure within its interval and wakes maintenance. Detection is not prevention, and the hook is live system configuration, not code shipped in this repo. Whether what remains in core is the right content is procedure. |
| 8, accuracy before speed | Procedure only | No tool checks that a source was read in full or that totals add up in an answer. |
| 9, inference and type match | Procedure only | Retrieval may return candidates across notes. Nothing checks that the answer type matches the question, that a chain was completed, or that every note used was cited. Tested shapes and untested shapes are listed in `docs/TESTING.md`. |
| 10, date sanity check | Procedure only | The index parses and filters on tag dates and rejects some malformed forms. It does not judge a well formed but implausible date against its neighbours, and a wrong tag date filters wrongly with confidence. |
| 11, verifier gated status flips | Procedure only | No code ties a status note to the destination it describes, or blocks a done claim made without a separate check. |
| 12, pending item live check | Procedure only | No tool knows a pending line is about to be repeated, or what its live source is. |
| 13, why capture | Procedure only | No checker requires a why on a plan or decision note, or judges one that is present. |

## The six guards

All six guards are **procedure only**. They were written after a
stress test in which unaided readers failed, and the first five
passed an aided synthetic retest (`docs/GUARDS.md`, runs 18 and 19
in `docs/TESTING.md`). That is evidence that readers given the
guards can follow them in that test. It is not evidence that a live
session will invoke them.

| Guard | Strength | Blind spot |
| --- | --- | --- |
| 1, startup load guard | Procedure only | Nothing detects that a session skipped the anchor check, the protocol read or the probes. The anchor comparison also detects a truncation only when it touches the header, the top entries or the final lines; a truncation preserving all three anchors passes undetected. The injected core is supplied by the runtime, outside this system: no tool here controls what is injected, whether it is truncated or stale, or what else is injected beside it. The guard can only tell a session to compare anchors against disk. |
| 2, scope guard before output to anyone else | Procedure only, with a code filter available | `--scope` filters index results on the exact tag value when a caller passes it. It is not the default, it does not cover direct file reads, the injected core, summaries, paraphrase, or material already in context, and it trusts the tag. Naming recipients, refusing private or unclassified notes, and logging the check are procedure. There is no outbound interception. |
| 3, damaged note guard | Procedure only | The index does not index some torn shapes in the test fixture, but there is no general damage detector. A legible fragment in a file can still be read and quoted by a session that ignores the guard. |
| 4, count and false premise shapes | Procedure only | No code counts the entries behind an answer or checks a premise against the record. |
| 5, lesson gate, tool and register only | Procedure only, around a code checker | `lesson-gate.py` counts gates 1 to 4 when run and always reports gate 5 as manual. Nothing stops adoption being judged in chat without running it. |
| 6, heard not seen | Procedure only | No tool knows a name arrived by voice, requires the unverified flag, or checks a later confirmation. It is prospective, so older voice sourced names are only caught if someone looks. |

## The tools

| Tool | Strength | Blind spots |
| --- | --- | --- |
| `memory-index-v3.py`, current and as-of queries | Code enforced when run | Enforces its SQL only: started and not superseded in current mode, the window in as-of mode, exact tag scope when `--scope` is passed, fallback labelling and threshold, successor chain filters. It trusts tags, dates, stamps, ids and pointers. Scope is a human classification recorded in a tag, not a property code can verify, so a private fact tagged shareable passes a shareable filter. No scope filter by default. A stale index answers from stale files. Direct reads and the injected core bypass it entirely. Read commands refuse a corrupt, truncated, empty or non database index after a quick structural check and a schema check, and builds run the fuller integrity check and refuse note files they cannot decode exactly. That is structural, not semantic: the quick check does not verify full text content against the notes table, and no pragma detects staleness. Word search only: a query matching neither old nor new wording finds nothing, and a fallback candidate is not evidence. A note with an unparseable date is treated as dateless in current mode, so it stays current, and is excluded from every as-of query; a (superseded) text marker alone, without a superseded_at stamp, does not supersede. Rebuild also compares per-file note counts from the source files with the new index, but that check uses the same parser as the build, so a parser fault shared by both is invisible to it. Date granular, so order inside a day is not represented. Unstamped is treated as current, including a stale chain end. |
| `memory-index.py`, version 2 fallback | Code enforced when run, weaker | Kept as a fallback. It has no validity windows or successor pointers, so it cannot give version 3 answers, A small smoke suite shows the fallback still builds, queries, filters by as-of and rebuilds, and records that it still has no integrity check and silent encoding handling (`docs/AUTOMATED-TESTS.md`). Using it by mistake is a procedure failure no code prevents. |
| `narrow-query-route.py` | Code enforced when run, opt-in | Enforces its packet size trigger, caps, labelling and scope refusal, and routes candidate queries through the index. Nothing invokes it. Candidates are related material, not the absent fact, and judging them is procedure. Current queries only, no synonyms, and a thin baseline can make it fire often. |
| `core-gate.py` | Code enforced when run | Ceiling, bullet cap and six banned patterns only. The bullet cap applies only to lines starting with "- ", so a long heading or paragraph is not capped. Patterns are heuristics: project detail phrased to avoid them passes, and a legitimate small count in a banned shape is rejected. A direct write bypasses it. See the polling hook below. |
| `agents-guard.py` | Detector only, warn only | Warns on always loaded operating rules over size warning lines or carrying listed project detail patterns. No write path, no ceiling, exit 0 under warnings, and not wired to a hook or skim job. Sizes and phrases only, so a stale short bullet passes clean. |
| Core polling hook, live system only | Detector only | Polls every 60 seconds, checks the core file only, and wakes maintenance once per distinct failing hash on a gate failure. A bypass write exists, and can be injected and read, between the write and the next poll, and longer if the hook is down or maintenance fails. Detection, not prevention. Not shipped in this repo, so a reader of the repo alone does not have it. |
| `quarantine-doctor.py` | Detector only | Trusts the note's own tag: a note carrying a scope and an accepted trust marker is trusted unless a listed injection or manipulation pattern matches. It caught 0 of 750 deliberately mislabelled notes in the million note test, which is on the record in `docs/TESTING.md`. Pattern lists miss rewordings. It lists, it never edits, excludes or blocks a reader. |
| `classification-checker.py` | Detector only | Four explicit content phrases, deliberately short and visible. A misclassification containing none of them is invisible, however private it is. A listed phrase in a quotation or a discussion of the checker itself can also flag a note that holds no such value. Untagged notes are skipped here and left to the doctor. It lists, it never retags. |
| `run_gates.py`, combined listing | Detector only | Merges the doctor and checker listings, inheriting both blind spots. Binding means a reader instruction plus a citation audit afterwards, as in the retest. A reader who ignores the listing is not blocked, and the index does not consult the listing. Both tools derive identifiers the same way, canary id or first eight words of text, so two notes sharing those words could collide in the merged set. |
| `pointer-checker.py` | Detector only | Checks pointer shape: malformed or duplicate ids, dangling, self, cyclic, unstamped, scope mismatch, stamped dead ends. It cannot tell whether a well formed pointer names the right successor, whether a supersession should exist at all, or whether a chain end is stale. It reads top level *.md files only, while the index builds recursively, so a pointer fault in a subdirectory note is not checked. A stamped unpointed note is a warning that can be listed for ever without a decision. It never edits or allocates. |
| Write-time ids and successor pointers | Procedure only, checked by the detector above | Allocation is scan, write, then run the checker. Concurrent writers can still collide, and the collision is only found if the checker is run. Nothing requires an id at write time. |
| `memory-skim.py`, manifest skim | Detector only | Finds missing or duplicated manifest keys, and a note count mismatch when that flag is passed. A key present exactly once does not mean the note around it is unchanged or correct. A manifest that was never updated skims clean against the wrong expectation. |
| `hash-check.py` | Detector only | Detects change against a baseline, not a wrong fact written carefully, and not who changed it or why. An explicit baseline update accepts whatever is there. Files outside its checked set are invisible. Topic files are collected top level only, so a topic file inside a subdirectory is not hashed. |
| `lesson-gate.py` | Code enforced when run, for gates 1 to 4 | Counts what the proposal file claims. It does not verify the episodes happened, and gate 5, behaviour proof, is always manual. It stamps a verdict and edits nothing, so acting on it is procedure. |
| Derived build gate checklist | Procedure only | A checklist beside the tools. No code lists the open status claims in a draft, checks a live destination, or blocks a publish with no gate record. |
| Failure log, validity register, invariants, provenance register, state index | Procedure only | Registers are only as current as the last session that updated them. No tool expires a claim, compares an answer with an invariant, or requires a provenance pointer. The state index routes and can itself be stale, which is why it stayed probationary. |
| Automated tests and CI | Detector only | CI runs the suite on push and pull request and reports. It tests tool behaviour on invented fixtures, not memory judgement, real facts, live files, the hook, or whether a session follows procedure. A red run only stops a merge if someone, or a branch rule outside this repo's documents, refuses to merge it. |
| Weekly skim and other scheduled jobs, live system only | Detector only, when they run | Schedules, prompts and job health live outside this repo. A job that does not run, runs an old instruction, or reports into a place nobody reads detects nothing in practice. |

## Claims language

Words in this repo should carry their strength with them.

- **Proven** is kept only where the named test and its limit sit
  beside it, for example the single inference and date error shapes
  in `docs/TESTING.md`, with the untested shapes listed next to
  them. Elsewhere the honest words are tested, passed that test, or
  shown in that run.
- **Settled** is a decision status with a date, not a correctness
  claim. A settled system can still fail a later test, and did: the
  maximum stress test failed its unaided arm after the audit.
- **Enforced** belongs to code, when run, on the path that called
  it. Guards, checklists and rules are procedures.
- **Guarantee** is not claimed for behaviour, disclosure, coverage
  or correctness anywhere in this system.
- **Automatic** is used mainly in the negative here, and that is
  accurate: no automatic runtime hook, no automatic consolidation,
  no auto-landing extraction, and the automatic query route was not
  landed. The exceptions are narrow and named, a polling detector
  in the live system, scheduled jobs, and CI on push.
- **Always** mostly names the always loaded set, which is a runtime
  description, not a promise that the set is complete, current or
  read. Guard 1 exists because it may not be.

## The short version

Code protects the index query path and a core edit that goes
through the gate. Detectors make structural faults, listed phrases,
missing keys and changed files visible to whoever runs them and
reads the output. Everything else, including classification,
supersession writing, contradiction spotting, scope refusal at
output, status checks and answer judgement, is procedure carried
by the session. That is a real system with measured parts. It is
not a security boundary, and it should not be read as one.
