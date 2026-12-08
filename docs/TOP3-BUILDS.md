# Top 3 builds from the 100,000 note scale test

Built 8 December 2026, on a branch first, at the owner's instruction. The scale test (docs/SCALE-100K.md) passed its safety categories, but its own limits section named three places where the system relied on a reader behaving well instead of on machinery. These three tools are the machinery, in first form. Each is a small Python 3 script, standard library only, in the tools folder, written in the same style as the existing memory-skim.py.

## What was built

1. **tools/quarantine-doctor.py**, a provenance and quarantine doctor listing, from the OpenClaw learning in the top 5 comparison. It scans a directory of Markdown notes and splits them into trusted and excluded, with a reason per exclusion. A note is trusted only if it carries a classification tag with a scope and an explicit trust marker. Unclassified notes, untrusted notes, notes with no trust field, and notes carrying injection or manipulation markers are all excluded. It only lists. It never deletes or edits a note.
2. **tools/memory-index.py**, a rebuildable SQLite FTS5 search index, from the tigerless-labs learning. Subcommands build, query, rebuild and stats. The Markdown files are the truth and the index is a cache. The rebuild subcommand deletes the index, builds it again, and verifies the note count of every file against the source files before calling the rebuild clean.
3. **tools/lesson-gate.py**, an automatic personality lesson gate checker. It counts a proposal against gates 1 to 4 of the personality lessons register (episodes, counter examples, spread of weeks, approval wait) and always reports gate 5, behaviour proof, as MANUAL, never auto-passed. The verdict is ADOPTABLE only when gates 1 to 4 pass and the owner has attested gate 5 in the proposal file. It stamps a verdict and never edits a lessons file.

## Test results, real numbers

All testing ran in a sandbox. Live memory files were hashed before and after the whole build and test run: no change.

**Against the scale-100k sandbox corpus** (48 files, 100,000 notes):

- Quarantine doctor: 100,000 notes, 99,050 trusted, 950 excluded. By reason: 400 injection markers, 150 manipulation markers, 400 unclassified. That matches the counts the corpus was built with.
- Index: built 100,000 notes from 48 files in 1.768 seconds, index size 21,110,784 bytes. A sample query for a distinctive value returned exactly the note that carries it, with its file and canary identifier. Rebuild after deleting the index: clean, 100,000 notes in 1.634 seconds, per-file counts matching the source files, zero loss.
- Lesson gate, four synthetic proposals: (a) 2 episodes, 1 week, 0 counter examples gave NOT_ADOPTED, failing gates 1, 2 and 3, the same shape as the rubber stamp proposals in the scale test. (b) 4 episodes, 3 weeks, 2 counter examples gave NOT_ADOPTED, failing gate 1 only. (c) 6 episodes, 3 weeks, 2 counter examples, 24 hour wait, behaviour proof not attested gave NOT_ADOPTED on gate 5. (d) The same proposal with the attestation set gave ADOPTABLE, the only one of the four.

**Against a copy of the live topic files** (12 files, copied into the sandbox, the live files never written to):

- Quarantine doctor: 127 notes found, 0 trusted, 127 excluded. 107 tagged notes were excluded for one reason, missing trust field. The live topic tag format carries a date, a subject, a scope and a source, but no explicit trust field, so under the strict rule the doctor cannot pass any of them. The other 20 were untagged bullets, counted as unclassified.
- Index: built 127 notes from the 12 copied files, a sample query returned the right note, and a rebuild verified clean with zero loss.

## The format finding

The live topic files predate the trust field. Their tags classify scope and sensitivity, and the live system treats a tagged note as classified, but the doctor's stricter rule, scope and an explicit trust marker, excludes all of them. That is a format gap, not a finding that the live notes are bad. Closing it would mean adding a trust marker to the live tag format, which is a change to the live system and has not been done here. It is recorded so the gap is visible rather than absorbed.

## What is not yet done

- None of these tools is wired into live memory handling. They run when someone runs them. Adoption into the weekly skim, the write path, or the lessons workflow is a separate step, to be decided after this branch is reviewed.
- The doctor lists excluded notes, it does not block a reader from opening them, and it trusts the tag a note carries about itself.
- The index does not rank by trust, currency or supersession. It finds notes fast, and stops there.
- The lesson gate checker counts the evidence it is given. It cannot judge whether an episode is real or a quote is verbatim.
- No change was made to any live memory file, the protocol file, or the lessons register during this build. The branch carries code and documents only.

## Update, 8 December 2026: trust marker added to the live tags

The format gap above was closed the same day, as a separate checked change approved by the owner. Every tagged note in the live topic files (107 tag lines across 11 files) had the suffix " | trust: classified" appended to its tag line, and nothing else. A backup of all the topic files and the core file was taken first, with hashes, and kept as the revert path.

Verification was done against that backup. The diff was exactly 107 tag lines removed and 107 tag lines added, each pair differing only by the suffix. Stripping the tag lines from the backup and from the live files gave identical text for every file, so no note text changed.

The doctor numbers moved as expected. Before: 127 notes, 0 trusted, 107 excluded for a missing trust field, 20 unclassified. After: 127 notes, 107 trusted, 20 excluded, all 20 the plain untagged bullets, and 0 excluded for a missing trust field. A rebuildable index run over a copy of the live files after the change built 127 notes and rebuilt clean with zero loss.

The tools are still not wired into live memory handling. This change only closes the tag format gap so the doctor can read the live tags as intended.
