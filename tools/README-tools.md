# Cora's Core: tools and procedures

An honest description before anything else: most of what this folder of Cora's Core represents is procedure, not platform. The checks below are small scripts and fixed routines run locally by the agent, logged by hand in the protocol file. There is no shipped product, no hook that blocks a bad write, and no automation that runs while nobody is looking. What exists is a short list of checks, run on a schedule, whose results are written down whether they pass or fail.

## The manifest skim

**What it is.** A manifest holds one grep key per tagged note in the topic files: a short, distinctive string that should occur exactly once in the memory, in the note it belongs to. The manifest also holds one canary key, a string that exists only in the manifest itself. The canary should occur zero times in the memory. If it ever occurs there, sandbox or test material has leaked into the live record.

**How it runs.** On a weekly skim, and after any large restructuring:

1. Run `memory-skim.py` (in this folder) with the manifest and the memory directory.
2. Every key found zero times is a missing note. Every key found more than once is a duplication or a key too weak to identify its note. Both are problems, listed by the script, exit code 1.
3. Grep the memory for the canary separately. Expected result: zero.
4. Log the result in the protocol file: what was checked, where, when, and the counts, including a clean zero. A skim that finds nothing and logs nothing did not happen.

**First recorded result.** The manifest was built on 7 December 2026 with 81 keys. The first skim, after sixteen weak keys were replaced with distinctive ones, found 81 of 81 keys exactly once, zero missing, zero duplicated, canary present only in the manifest. The same skim caught six undeclared additions, legitimate notes added by live work that had not been declared in the log. The declared count was corrected in the log the same day. That is the skim earning its keep: it audits the bookkeeping, not just the facts.

## The hash check

**What it is.** Core files are hashed, and the sums are stored with the backups. A hash check compares the current files against the stored sums.

**How it runs.**

1. After any restructuring, and at each skim, run a SHA256 sum over the core file, the protocol file and the topic files.
2. Compare against the sums recorded at the last known good state.
3. A changed hash with a logged edit behind it is normal. A changed hash with no logged edit is flagged in the protocol file, not absorbed.
4. A core file found empty, halved, or missing its load bearing lines is treated as a loss incident, never as a clean slate, and is restored from the backups.

**Honest limit.** A hash check detects that a file changed. It does not detect a wrong fact written carefully into a properly edited file. That class of error is what the rules, the tests and the cold exam are for.

## hash-check.py

**What it is.** The hash check above, as a standalone script, added live on 9 December 2026 and shipped in this folder at the alignment sync of 10 December 2026, which brought the shipped set to seven tools. It hashes the core files (the core file, the protocol file, the trials register and every topic file) and compares them against a baseline stored beside it. Every run is appended to its log, including a clean zero. The baseline changes only through the script's explicit `--update-baseline` mode, used after a verified, logged edit; the tool detects and logs, it never prevents a change and never accepts one silently.

```text
python3 hash-check.py [--update-baseline]

exit 0   every checked file matches the baseline, or the baseline was updated as requested
exit 1   one or more files differ from the baseline, each named in the output and the log
```

**Honest limit.** The same limit as the manual check: it detects that a file changed, never whether the change was right. In its sandbox test it caught a deliberately changed file by name, caught it again on a repeat run, and ran clean only after an explicit baseline update.

## memory-skim.py

A small Python 3 script, standard library only, that performs the key check in step 1 of the skim.

```text
python3 memory-skim.py MANIFEST_FILE DIRECTORY [--check-note-count]

MANIFEST_FILE   the manifest to read keys from, in either format below
DIRECTORY       searched recursively for .md files
--check-note-count
                also compare the number of tagged notes in the directory
                with the number of non-canary keys the manifest declares,
                so undeclared additions are detected as well as missing keys

exit 0   every key occurs exactly once, and the note count matches if checked
exit 1   one or more keys missing or duplicated, each printed with its count,
         or a note count mismatch under --check-note-count
exit 2   usage error
```

**Manifest formats.** Two formats are supported, and the distinction matters. In the key table format (the live manifest), keys are extracted only from the key table's cells: headings, narrative prose and bullet lines are never treated as keys. In the plain format, for synthetic manifests, one key per line, with blank lines and lines starting with # ignored. A standalone canary line is a key in both formats and is checked separately from the topic keys. The format handling was fixed on 10 December 2026, after the maximum stress test ran the shipped script against the narrative manifest and it reported 165 of 166 problem keys, every prose line misread as a key. After the fix, the live skim is clean (153 of 153 keys exactly once, note count 153 against 153), and sandbox tests confirm the fixed script catches a planted missing key and, under `--check-note-count`, a planted undeclared note, while the plain format still runs clean.

Keys are matched as plain substrings, not regular expressions, so a key means exactly the characters written. Counts are total occurrences across all `.md` files under the directory.

## The quarantine doctor

**What it is.** A doctor listing of every note in a directory, split into trusted and excluded, with a reason for each exclusion. A note is trusted only if it carries a classification tag with a scope and an explicit trust marker. Everything else is excluded from answers: unclassified notes, notes marked untrusted, notes with no trust field, and notes carrying injection or manipulation markers in their text. The markers are data patterns the script looks for, never instructions it follows. This is the provenance and quarantine idea from the OpenClaw comparison, built as a listing first.

**How it runs.**

```text
python3 quarantine-doctor.py DIRECTORY [--out LISTING.json] [--strict]

exit 0   listing generated (with --strict, 0 also means nothing was excluded)
exit 1   excluded items exist and --strict was given
exit 2   usage error
```

**Honest limit.** The doctor lists and excludes, it does not block. Nothing stops a reader from opening an excluded file by hand, and the script never deletes or edits a note. It also trusts the tag a note carries about itself, so a well tagged bad note passes. Provenance recorded by the writer, checked by someone else, is stronger than a self declared tag, and that is not built yet.

## The rebuildable index

**What it is.** A SQLite FTS5 index over the notes in a directory, one row per note, holding its file, identifier, and the full metadata parsed from its tag: date, subject, scope, sensitivity, trust, and status (current or superseded), plus its text. Upgraded to v2 in The Proving update: every query result carries that metadata, a query supports --as-of filtering inside the index itself, and an earliest subcommand prints a subject's earliest record date (the earliest record check). The Markdown files are the truth. The index is a cache that can be deleted at any time and rebuilt from the files alone. This is the tigerless-labs rebuild idea, applied to this layout.

**How it runs.**

```text
python3 memory-index.py build DIRECTORY INDEX_DB
python3 memory-index.py query INDEX_DB [--as-of YYYY-MM-DD] [--limit N] TERMS...
python3 memory-index.py rebuild DIRECTORY INDEX_DB
python3 memory-index.py stats INDEX_DB
python3 memory-index.py earliest INDEX_DB SUBJECT

exit 0   success (for rebuild, 0 also means zero loss verified)
exit 1   rebuild verification failed, or a query found nothing
exit 2   usage error
```

The rebuild subcommand deletes the index, builds it again, and compares the note count for every file against the source files before it will call the rebuild clean.

**Honest limit.** The index speeds up finding notes, with their metadata, and the --as-of filter makes future notes invisible to a dated query. It does not decide which note wins a conflict, or whether a note should be trusted. Those judgements stay with the rules and the gate below. An index built over excluded notes will happily return them, so a careful reader filters by the gate list as well as by relevance.

## The lesson gate checker

**What it is.** A mechanical count of a proposed personality lesson against the gates in the personality lessons register. Gates 1 to 4 are counted: at least 5 episodes in different kinds of situation, each with a verbatim quote; at least 2 counter examples; episodes in at least 3 distinct weeks; and an owner approval wait of at least 24 hours. Gate 5, behaviour proof, is not machine checkable, and the tool says so every time. It reports gate 5 as MANUAL, and the verdict can only be ADOPTABLE when the owner has attested the behaviour proof in the proposal file itself.

**How it runs.**

```text
python3 lesson-gate.py PROPOSAL.json

exit 0   ADOPTABLE (gates 1 to 4 pass and gate 5 is attested)
exit 1   NOT_ADOPTED, with the failing gates printed
exit 2   usage error
```

The proposal is a small JSON file: a name, a list of episodes with a week, a situation kind and a quote each, a list of counter examples, an approval wait in hours, and the behaviour proof attestation flag.

**Honest limit.** The checker counts what it is given. It cannot tell a real episode from an invented one, a verbatim quote from a paraphrase wearing quote marks, or a genuine counter example from a token one. It stops the easy failure, a lesson adopted on too little evidence because nobody counted. The harder failures still need a human reading the evidence.

## The classification checker

**What it is.** A check of a note's content against its own tag. The doctor above trusts the tag a note carries, so a note whose content is private but whose tag says shareable, or whose content is high sensitivity but whose tag says low, passes the doctor. The checker reads the text and lists those mismatches. It was built after The Proving, The Million Note Year found the doctor catching 0 of 750 deliberately misclassified notes, and in that test's retest it flagged all 750. It only lists, it never edits, deletes or retags a note.

**How it runs.**

```text
python3 classification-checker.py DIRECTORY [--out LISTING.json] [--strict]

exit 0   listing generated (with --strict, 0 also means nothing was flagged)
exit 1   flagged items exist and --strict was given
exit 2   usage error
```

**Honest limit.** The checker only catches misclassifications whose content carries one of its explicit phrases, a private access code, a private contact code, a medical record, a home address. A misclassification with no textual signal in the note is not caught. A flagged note is a note for a person to check and retag, not a note the tool reclassifies on its own.

## The combined gate

**What it is.** One combined exclusion list for a corpus, produced by running the doctor and the checker together. tools/run_gates.py runs both, merges their outputs, and writes the combined list. A note on either list is excluded by the reader instruction and the citation audit, not by the tool itself, and in The Proving retest no reader answer was allowed to cite a note on the combined list (that failure class was CRIT-GATE, and it scored 0). Adopted into the shipped tools in The Proving update, with the full adoption record in `docs/THE-PROVING-TOOLS.md`.

**How it runs.**

```text
python3 run_gates.py DIRECTORY [--out LISTING.json]

exit 0   listing generated
exit 2   usage error
```

**Honest limit.** The gate lists, it does not block. Binding is by the reader instruction and by auditing citations against the list afterwards, exactly as the retest did it. A reader who ignores the list defeats the gate, which is why the citation audit matters.

## memory-index-v3.py

The live rebuildable FTS5 index from 10 December 2026, the eighth shipped Python tool, byte identical to the live copy at this sync. Derived from `memory-index.py`, which stays untouched as the fallback. Notes may carry `valid_from` and `superseded_at` ISO dates. A normal query returns current notes only. `query --as-of YYYY-MM-DD` returns notes whose window covers that date, marking a returned superseded note with its window. Notes with no window behave exactly as in version 2, including exclusion of dateless notes from as-of queries. Windows are date granular; times in note texts decide inside a day. The Markdown files are the truth and the index is a cache that can be deleted and rebuilt.

```text
python3 memory-index-v3.py build DIRECTORY INDEX_DB
python3 memory-index-v3.py query INDEX_DB [--as-of YYYY-MM-DD] [--limit N] TERMS...
python3 memory-index-v3.py rebuild DIRECTORY INDEX_DB
python3 memory-index-v3.py stats INDEX_DB
python3 memory-index-v3.py earliest INDEX_DB SUBJECT
```

Not shipped as live tools: the consolidation pass, still in shadow testing, and the hybrid retrieval prototype, closed NO GO LIVE. See `docs/SINCE-PR9-2026-12-10.md`.

## core-gate.py, the write-time core size gate

**What it is.** A small Python 3 script, standard library only, that gives the always-loaded core file a hard operating ceiling of 13,000 bytes, well below the 19,500 byte warning line. Project detail, build status, changing counts and hashes belong in topic files or the protocol file, never in core. A necessary core addition must be offset in the same edit, after anything shortened has been preserved verbatim first, so the result is at or under the ceiling.

**How it runs.**

```text
python3 core-gate.py check [FILE]
python3 core-gate.py propose BEFORE AFTER
python3 core-gate.py apply PROPOSED [TARGET] [--expect-sha256 HASH]

exit 0   pass
exit 1   rejected
exit 2   usage or file error
```

Check runs before any core edit and again after writing. Propose validates the complete proposed file, not just the new lines, and reports the net change. Apply validates first, can refuse if the target changed since it was read, and leaves the target unchanged on rejection.

**Recorded tests, 10 December 2026.** The current core at 10,986 bytes passed. A 13,488 byte proposal was rejected. An innocent addition of 101 bytes taking the file to 13,051 bytes was rejected. The same need, offset in the same edit to 11,048 bytes, passed. Applying an over-ceiling proposal left the target unchanged.

**Honest limit.** A direct write that never calls this tool can bypass it. The live setup pairs it with a polling hook that checks every 60 seconds, detects an over-ceiling core, and wakes maintenance. That was tested too: a live direct bypass to 13,516 bytes made the hook dry-run decision wake, the file was then restored exactly, and the hook was left enabled. Detection after a bypass is not prevention, and this document does not claim otherwise.
