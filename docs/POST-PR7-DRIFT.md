# Post PR #7 settled changes

Status: in main, added at the alignment sync of 10 Dec 2026. This document records four settled changes that were made live in the local memory system after pull request #7 merged into main on 8 Dec 2026 at 23:57 UTC, and that the repo did not yet describe. Each section states what changed, when it was recorded live, and its status at the time it was recorded. Later decisions on two of them are recorded in `docs/AUDIT-2026-12-10.md`: the state index was kept probationary as its settled status at the audit, and the derived alignment synthesis discussed in section 4 was retired as a source on 9 Dec 2026, confirmed at the audit. Wording is system description only, with no personal content.

## 1. State index, probationary keep verdict

Recorded live: 9 Dec 2026, 00:03.

What changed: A state index was created on 8 Dec 2026 as a routing file. It holds one row per changed entity, giving the current value, the file the verbatim note lives in, what the current value supersedes, and the date it is valid from. Its standing rule is that it routes and never answers on its own: an answer involving a changed fact checks the index first, then reads and answers from the pointed to verbatim note.

Adoption test: A paired test was run with the design frozen before the readers ran. Twenty changed fact questions were answered in two arms, one arm with no state index and one arm with the index checked first and the source verified after, with the same core, topic files and trial record in both arms. The arm with no index scored 19 of 20 adjudicated. The arm with the index scored 20 of 20, with a method flag on one question where the correct wording came from the index alone and was not corroborated in those words in the pointed to note. Two index rows were found to be wrong during the test, and both were corrected in the same turn, verified by read back.

Current status: Probationary. The index is kept, probationary, under the pre set rule that it is kept only if it improves answers. The gain was narrow, one question net on a single reader pair, and the defect rate on its own rows was 3 in 20 uses including the uncorroborated answer, so the verdict is not recorded as settled. Its size after correction was 2,027 bytes, under its 2,500 byte cap, with 11 entity rows.

Repo action at the sync: this section was added with the probationary wording intact. The state index is not described as settled.

## 2. Gap 6, pointers with bones

Recorded live: 9 Dec 2026, 00:14. Status: settled, Gap 6 closed on this design.

What changed: The core file topic pointers were upgraded from bare file names to pointers with bones. Each pointer now states what the topic file holds that the core does not, so a fresh session knows what it does not know if it does not re read the file. High consequence files are worded first in the pointer list. Values themselves stay in the topic files, and no identifier values were added to the core, verified by pattern checks after the edit with zero hits.

Supporting work: Six long core entries were shortened only where their full detail was first verified in a topic file or in the trial record and its test reports, and the full earlier text of every shortened entry was preserved verbatim in a backup taken before the edit. One candidate entry was not trimmed, because its detail was checked and was not present in its topic file, so shortening it would have lost information.

Result at completion: The core file measured 19,296 bytes after the change, under its 19,500 byte flag line and under its 20,000 byte budget. The design decision recorded is that the bones live in the core pointer list itself, not in a separate file that a fresh session might not load.

Repo action at the sync: the pointers with bones design is described in section 2 above.

## 3. Gap 8, provenance register plus procedure

Recorded live: 9 Dec 2026, 00:18. Status: settled, Gap 8 closed on this design.

What changed: Provenance tightening was completed as a register plus a procedure, rather than as a new numbered rule. The procedure is an operating procedure for memory handling, effective from its adoption: an exact number, date or price in an answer carries a pointer to the dated source note or live source behind it, and a compiled figure in the core, the state index or a derived summary, with no pointer to a source note, is treated as absent until it is re read at the source.

The register: A provenance register was built tying high stakes exact values used in the core to the dated source note behind each value, and to the evidence that note itself rests on where the note states it. Fourteen values were registered and each was verified by reading its source note, not by string match alone. No gaps were found on values, and that clean zero was logged. One structural finding was recorded: two registered values are phrased differently in their source notes than in the core, so a string match audit alone would have falsely flagged both as missing. Provenance checks must read the note.

Limits recorded: Tag dates in topic files remain a finding aid, not provenance. The register does not convert them into provenance; it bypasses them for the values that matter most. Lower stakes values are not in the register, and the procedure still applies to them at answer time.

Repo action at the sync: the procedure is also recorded in `docs/PROCEDURES.md`. No registered values are reproduced in either document.

## 4. Synthesis citation check

Recorded live: 9 Dec 2026, 00:21. Status: settled as a completed check, on a risk prioritised sample basis. Full line by line citation is not done and is not claimed.

What changed: A derived alignment summary file is registered in the verification manifest with its size and hash, measured and hashed at every skim, so growth is reported rather than left silent. At this check the manifest registration was found stale and was updated: the file measured 22,966 bytes, a growth of 5,808 bytes since its earlier registration, and over its 19,500 byte flag line.

The check: Four previously logged stale lines in the derived file were rechecked by reading and pattern search. Two were fixed in the current file, and two were still present, one describing a superseded decision about narration in a campaign space, and one giving a superseded audit date form and an older rule count. A sample of twelve exact or high consequence factual claims in the derived file was traced to the core, a topic file, the trial record or a daily note: twelve of twelve were supported. Two of the twelve traced to daily notes rather than topic files, recorded as a citation path weakness, not an accuracy failure. One extra flag was recorded: the derived file printed an identifier value that the core had been deliberately cleaned of, reintroducing it into the always loaded set. It was not hand fixed, because the file regenerates and a hand edit would not survive.

Verdict recorded: This check is the pre regeneration baseline. It closes the citation item as a risk prioritised sample, the same coverage basis used for audits in this system. The deciding follow on test for the derived file is its regeneration check, recorded separately in the trial record.

Repo action at the sync: the manifest registration practice and the risk prioritised citation check are described in section 4 above, with the limit that full line by line citation remains not done.

## Sync note

Added to the repo documentation at the alignment sync of 10 Dec 2026, with the probationary wording in section 1 and the limits in sections 3 and 4 kept as written. No personal content, registered values or identifiers are included.
