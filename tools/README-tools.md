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

## memory-skim.py

A small Python 3 script, standard library only, that performs the key check in step 1 of the skim.

```text
python3 memory-skim.py MANIFEST_FILE DIRECTORY

MANIFEST_FILE   one grep key per line, blank lines and lines starting with # are ignored
DIRECTORY       searched recursively for .md files

exit 0   every key occurs exactly once
exit 1   one or more keys missing or duplicated, each printed with its count
exit 2   usage error
```

Keys are matched as plain substrings, not regular expressions, so a key means exactly the characters written. Counts are total occurrences across all `.md` files under the directory.

## The classification checker

**What it is.** A check that a note's classification tag matches what its text actually says. The quarantine doctor trusts a note's tag about itself, so a private fact tagged shareable passes it. This checker does the job the doctor cannot: it reads the content, looks for explicit private or high sensitivity phrases, and flags a note when its tag disagrees with its content. A private access code tagged shareable is flagged. A medical record tagged low sensitivity is flagged. A correctly tagged private note is not flagged, however sensitive its content is. The gap it closes came from the 1,000,000 note simulated year test, the first test to plant write side errors on purpose, where the doctor caught 0 of 750 misclassified notes. Full write up: `docs/WRITE-SIDE-FIX.md`.

**How it runs.**

```text
python3 classification-checker.py DIRECTORY [--out LISTING.json] [--strict]

exit 0   listing generated (with --strict, 0 also means no mismatches found)
exit 1   mismatches exist and --strict was given
exit 2   usage error
```

**Results so far.** Against the 1,000,000 note corpus from the simulated year test, it flagged exactly the 750 misclassified notes the corpus was built with, 500 with private content tagged shareable and 750 with high sensitivity content tagged low, the kind counts adding to 1,250 because the 500 were tagged wrong both ways, in about 8.7 seconds. Against a copy of the live topic files it flagged 0 of 107 notes, and the live files were hashed before and after and are unchanged.

**Honest limit.** Only four explicit phrases are checked: private access code, private contact code, medical record, and home address. A misclassification whose content gives no textual signal is not caught, and the tool says so in its output. The phrase list is short and visible at the top of the script, so adding a phrase is a deliberate decision that should be tested for false positives against a copy of the live files first. The checker only lists, it never edits, deletes or retags a note. A flagged note is for a person to check. Untagged notes are out of scope here, the doctor lists those separately.
