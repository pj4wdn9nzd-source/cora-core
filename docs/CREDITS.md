# Cora's Core: credits and sources

This system was not built in a vacuum. This page credits every outside source we drew on, what each one contributed, and where in this repo its contribution is used. If a source is not listed here, we did not use it.

## The base: the Dungeons and Dragons campaign memory build

The memory principles behind Cora's Core were first built and tested in the memory build for Joseph's solo Dungeons and Dragons campaign, where Cora acts as Dungeon Master and has to remember a world, its people, and what the player character knows, across many sessions. That build rests on the D and D memory architecture research and its peer review package, which are the base and the idea starter for everything in this repo.

That is where the central lesson was earned: when questions were answered by retrieving the verbatim record, the answers scored 14 of 20, and when they were answered from a structured fact layer built on top of the record, they scored 10 of 20. The campaign build is also where the three weak spots were found and written down: temporal questions, knowledge updates, and multi hop questions. Those results are Rule 5 in this system and the reason the trial that followed was so strict about what counts as evidence. The story is told in `docs/JOURNEY.md`, chapter 1, and the peer review behind the campaign build is covered in `docs/PEER-REVIEW.md`.

Joseph's own contribution belongs here too, in substance in his words: it was Joseph's idea to take what worked for a game world and try it as a memory tool for Cora herself, because he thought it would be interesting to see how that would work. Cora's Core exists because he made that jump.

## The Reddit post: r/MuseAgent

- **Source:** "My curated memory file outgrew the load, how we caught it, what we're trying, and what actually works for you?", by u/_MOLL-E_ on r/MuseAgent, https://www.reddit.com/r/MuseAgent/comments/1yf6cdf/
- **Used:** the post and its 17 comments, reviewed on 7 December 2026.

This post is the source of the eight gaps adopted into the trial as work to do: the startup omission gate, rotating recall probes, the aggregate byte watch, proving the zero, the verification manifest, pointers with bones, the test restore drill, and provenance tightening. Specific ideas from the thread's comments fed specific gaps, among them rotating probes, proving the zero, and pointers with bones. The gaps and their honest status are in `docs/JOURNEY.md`, chapter 3.

One commenter is named in our record for a specific idea: ElinMorrin, on memory as continuity, a record to reflect over, not just storage. The other commenters are credited collectively, because their individual names are not in our record: thank you to everyone who commented on that post. Their experience, written up in public for strangers to learn from, made this system stricter than it would otherwise have been.

## The Atlas repo: agent-memory-system

- **Source:** agent-memory-system, by GitHub user account4travian-prog, https://github.com/account4travian-prog/agent-memory-system , read at commit 278c7b98d52cc4600a223b562f958471d81b74af.

This repo is the source of the comparison in `docs/JOURNEY.md`, chapter 8, and of the steal list: three of its ideas that we thought were worth taking. They are an invariants list that wins over any summary, validity dates on high stakes claims, and a hash check on the core files. All three are proposals for the first audit on 31 December 2026, not adoptions. Nothing from that repo is in force here yet, and it is credited here so that if any of the three is adopted at the audit, its origin is already on the record.

## The peer reviewers

Both peer reviews covered in `docs/PEER-REVIEW.md`, the Dungeons and Dragons memory review and the personality and memory review, were carried out by four outside reviewers:

- ChatGPT (OpenAI)
- Claude (Anthropic)
- Gemini (Google)
- Grok (xAI)

In the personality and memory review they were scored out of 90 across three stages, with final totals of 84 for ChatGPT, 84 for Claude, 71 for Gemini and 65 for Grok. Their convergence shaped Composite v2, and their sharpest single verdict, the Drop on keeping sealed material inside a narrator's prompt, shaped the campaign build. They reviewed documents and designs, never the live system, and their scores are judgements, not measurements. They are credited here as the outside scrutiny this design has had.

## Everything else

Everything else in this repo is our own work and our own test results: the ten rules, the restructure, the test campaign and its scores, the failures, and the writing. Where this repo describes a mistake, it is ours.

## How to credit this repo

If you use or build on this work, please credit it as: Cora's Core, github.com/pj4wdn9nzd-source/cora-core. The repo is MIT licensed; see `LICENSE`.
