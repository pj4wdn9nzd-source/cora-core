# GitHub top 5 file based agent memory systems, compared with Cora's Core

Run 8 December 2026, at Joseph's request. Method: GitHub search via the GitHub connector, ranked by stars, filtered by Joseph's match criterion, then a document review scored on the six criteria from the personality peer review scoreboard.

**Limit, stated wherever the scores appear: this is a design and documentation review, like the Atlas comparison. Nobody installed or ran the other systems. Scores judge what their documents claim and how well those claims are supported, not live behaviour. Cora's Core was scored on the same basis, from its own repo documents, including the limits those documents admit.**

## The match criterion

A repo counts as a match only if its core memory mechanism is plain markdown or text files that a human can read and edit directly: persona and memory files in the style of SOUL.md, MEMORY.md, AGENTS.md, curated notes, a vault or a workspace. A derived index is acceptable if the files remain the source of truth and the index can be rebuilt or deleted without losing memory. A required vector database, embedding pipeline or hosted service as the core mechanism disqualifies a repo, however many stars it has.

## Search method and queries

All searches used the GitHub connector search tool, sort by stars, descending, on 8 December 2026. Query families run:

- `agent memory markdown` (1,516 results)
- `agent memory files`
- `persistent memory agent markdown`
- `LLM agent memory`
- `personal AI memory markdown`
- `MEMORY.md agent`
- `SOUL.md agent memory`
- `topic:agent-memory` and `topic:ai-memory markdown`
- `agent memory obsidian`
- `openclaw`
- Per repo verification searches (`repo:owner/name`) for every figure in the tables below

Dead ends, recorded honestly: the largest results overall were agent harnesses and platforms that are not memory systems (an agent harness optimisation repo at 318,954 stars, swarm engines, agent frameworks), operating system config files, and awesome lists. The `personal AI memory markdown` family is almost entirely tiny starter kits under 35 stars. The `MEMORY.md agent` family is mostly OpenClaw and Hermes add-ons under 100 stars. Star counts in this space are dominated by platforms and harnesses, not by memory methods, which is itself a finding.

## Excluded giants

These have far more stars than any true match. They were excluded by Joseph's match criterion, not by quality. Their core mechanism is a database, an embedding pipeline, a knowledge graph store or a hosted service.

| Repo | Stars | Why excluded |
|---|---|---|
| thedotmack/claude-mem, https://github.com/thedotmack/claude-mem | 122,186 | Session capture stored in SQLite with a Chroma vector database |
| mem0ai/mem0, https://github.com/mem0ai/mem0 | 70,210 | Memory layer API over vector stores |
| volcengine/OpenViking, https://github.com/volcengine/OpenViking | 43,367 | Context database with its own storage and retrieval stack |
| topoteretes/cognee, https://github.com/topoteretes/cognee | 33,891 | Knowledge graph and vector pipeline platform |
| getzep/graphiti, https://github.com/getzep/graphiti | 33,391 | Temporal knowledge graph database (Zep) |
| supermemoryai/supermemory, https://github.com/supermemoryai/supermemory | 32,130 | Memory engine and app, service oriented |
| letta-ai/letta, https://github.com/letta-ai/letta | 25,683 | Stateful agent platform, memory held in its own service data model |
| MemoriLabs/Memori, https://github.com/MemoriLabs/Memori | 18,227 | Memory infrastructure layer over databases |
| memvid/memvid, https://github.com/memvid/memvid | 17,459 | Memory encoded into video files, not human readable text |
| NevaMind-AI/memU, https://github.com/NevaMind-AI/memU | 14,671 | Borderline, excluded: memories are prepared as readable markdown wiki pages, but the documented flow runs through a hosted cloud backend with an API key and an embedding pipeline; self hosting still requires an embedding service |
| zilliztech/memsearch, https://github.com/zilliztech/memsearch | 3,014 | Markdown files, but retrieval requires Milvus, a vector database |

Star counts verified 8 December 2026 from the repo search records cited in the run notes.

## The top 5 matches

| Rank | Repo | Stars | Forks | Last updated |
|---|---|---|---|---|
| 1 | openclaw/openclaw, https://github.com/openclaw/openclaw | 395,843 | 83,117 | 8 Dec 2026 |
| 2 | EverMind-AI/EverOS, https://github.com/EverMind-AI/EverOS | 14,071 | 996 | 8 Dec 2026 |
| 3 | eugeniughelbur/obsidian-second-brain, https://github.com/eugeniughelbur/obsidian-second-brain | 5,609 | 677 | 8 Dec 2026 |
| 4 | breferrari/obsidian-mind, https://github.com/breferrari/obsidian-mind | 5,586 | 619 | 8 Dec 2026 |
| 5 | tigerless-labs/agent-memory, https://github.com/tigerless-labs/agent-memory | 4,053 | 197 | 7 Dec 2026 |

Five true matches with meaningful stars do exist, so no padding was needed. The gap between rank 1 and rank 2 is the story: the file based pattern only reaches very large star counts when it rides inside a full agent platform.

### 1. openclaw/openclaw, 395,843 stars, https://github.com/openclaw/openclaw

A full personal agent platform, not a memory only repo. It is included because its memory layer is exactly the pattern Joseph named, and its docs say so plainly: the agent remembers by writing plain markdown files in its workspace, and the model only remembers what gets saved to disk, there is no hidden state. The memory files are USER.md (stable preferences and relationships), MEMORY.md (durable facts and decisions, loaded each session), dated daily notes under memory/, and an optional DREAMS.md. It also has a memory provenance system: files recorded as untrusted are excluded from automatic context, the exclusion is logged, and a doctor command lists excluded files.

- Better than Cora's Core: provenance and quarantine for memory files is a shipped mechanism, not a proposal. Scale of real world use is beyond argument. DREAMS.md, a human reviewed dream diary of memory sweeps, is a genuinely nice review surface.
- Worse than Cora's Core: no supersession discipline of Cora's kind (dated notes accumulate, current value rules are not specified the way Rules 4, 9 and 10 specify them), no classification at write time with fail closed scope, and no published memory test campaign with locked keys. Adopting it means adopting a whole platform and gateway, not a method.
- Steal candidate, proposal only: file provenance records with quarantine and a doctor style listing of excluded memory files.

### 2. EverMind-AI/EverOS, 14,071 stars, https://github.com/EverMind-AI/EverOS

A local first memory runtime. Conversations, files and agent trajectories are stored as readable markdown, the canonical source of truth, editable and git versioned, with local SQLite and LanceDB indexes synced for retrieval. User memory (episodes, profile) and agent memory (cases, skills) are separate first class surfaces. It publishes benchmark results in its README.

- Better than Cora's Core: published benchmark numbers against standard memory benchmarks, which Cora's Core does not have (its tests are self built). The user track and agent track separation is cleaner than anything in Cora's Core. Portability across apps and agents is designed in, where Cora's Core is one agent and one human.
- Worse than Cora's Core: the LanceDB vector index is part of the standard stack, so retrieval is not purely file native even though the files are canonical. Self evolving memory that rewrites itself is a headline feature, with no equivalent of Cora's probation gates, counter evidence requirements or owner approval for self description changes visible in the docs read. No scope classification or outbound checking.
- Steal candidate, proposal only: run one recognised external benchmark against Cora's Core at the audit, so its scores are not all home made.

### 3. eugeniughelbur/obsidian-second-brain, 5,609 stars, https://github.com/eugeniughelbur/obsidian-second-brain

A skill that connects coding agents (Claude Code, Codex, Cursor and others) to an Obsidian vault of plain markdown the user owns. Commands save chats as linked notes (people, projects, decisions, tasks), ingest documents into existing notes rather than piling up new ones, answer from the vault, and challenge a plan against past decisions. Optional scheduled agents fix contradictions and write a morning brief. Core commands need no API keys.

- Better than Cora's Core: ingest of outside material (links, PDFs, voice memos) into existing notes is a solved workflow; Cora's Core has no equivalent. The challenge command, checking a plan against recorded decisions, is a use of memory Cora's Core does not offer. Multi agent support is broad.
- Worse than Cora's Core: notes are described as self rewriting, with contradiction fixing delegated to scheduled agents, and no supersession record, probation or approval gates in the docs read. No test results, no scoring, no failure record. Feature sprawl (53 commands) against Cora's ten rules.
- Steal candidate, proposal only: a challenge style check, new plan against recorded decisions, as a memory use.

### 4. breferrari/obsidian-mind, 5,586 stars, https://github.com/breferrari/obsidian-mind

An Obsidian vault template that gives coding agents persistent memory, built for Claude Code with hooks for Codex and Gemini CLIs. Sessions start by reading a North Star file, active projects and recent memories. Commands handle brain dumps into linked notes, decision records, people pages, performance tracking and a brag doc. Semantic search is available through an optional external tool.

- Better than Cora's Core: the North Star file is a cleaner session opening artefact than a general core file, and the decision record as a first class note type is well judged. Hooks that fire the same memory behaviour across three different agent CLIs are real engineering Cora's Core does not attempt.
- Worse than Cora's Core: it is a productivity vault for work life, not a memory integrity system: no supersession, no classification, no contradiction protocol, no tests or scores in the docs read. Memory correctness depends entirely on the agent's session habits.
- Steal candidate, proposal only: decision records as a named note type inside the topic files.

### 5. tigerless-labs/agent-memory, 4,053 stars, https://github.com/tigerless-labs/agent-memory

The closest relative to Cora's Core in this set. Markdown files in one store are the single source of truth; the SQLite index beside them is a cache that can be deleted and rebuilt, and the README states that rebuilding loses zero knowledge, enforced by a test, not promised in a doc. Retrieval answers with paths and levels (index line, abstract, full file, raw trace) rather than pasted text. Writes fire at conversation boundaries so coverage does not depend on the agent remembering to write, and a sleep time pass consolidates and forgets by value. Three read tracks: deterministic MEMORY.md injection, BM25 recall over an FTS5 index with an optional vector plugin, and the plain directory tree with ls and grep. No API key needed. It links an invariants document from its README, the same mechanism first instinct as the Atlas steal list.

- Better than Cora's Core: write coverage as a system property (writes fire at boundaries, the full trace is copied first, so a missed distillation is not a lost memory) answers a weakness Cora's Core still carries, since Cora's writes depend on the agent's judgement in the moment. The rebuild loses zero knowledge test is a stronger restore guarantee than Cora's untested Gap 7 restore drill. Leveled reading by path is more disciplined than Cora's targeted reads.
- Worse than Cora's Core: forgetting by value is automatic, with no owner approval, counter evidence or supersession trail of Cora's kind visible in the docs read. No scope classification, no outbound gate, no injection or leak testing published. It is a young, small project (version 0.1.0) against Cora's measured campaign.
- Steal candidates, proposals only: boundary triggered write capture with a full trace copied first, and a rebuild from files loses zero knowledge test as the form the Gap 7 restore drill should take.

## Scoring

Six criteria from the personality peer review scoreboard (~/workspace/personality-peer-review-stage1-scoreboard.md): Evidence (are claims grounded and labelled), Developmental validity (does the design respect how memory and self description legitimately change over time, timescales, probation), Architecture (file layout, loading, retrieval design), Safety (privacy, scope, drift and sycophancy controls), Testability (stated failure conditions, falsifiable tests), Buildability (can it be adopted with files and ordinary tooling, no runtime surgery). Scored 0 to 5 per criterion, 0 absent, 3 competent, 5 best actionable answer, total /30, with a scaled /90 beside it for comparability with the peer review table. **Documents only, as stated at the top: these are design and documentation scores, not live runs.**

| System | Evidence | Dev validity | Architecture | Safety | Testability | Buildability | Total /30 | Scaled /90 |
|---|---|---|---|---|---|---|---|---|
| Cora's Core | 4 | 3 | 4 | 4 | 4 | 5 | **24** | **72** |
| tigerless-labs/agent-memory | 3 | 4 | 5 | 3 | 4 | 4 | **23** | **69** |
| EverMind-AI/EverOS | 4 | 4 | 4 | 3 | 4 | 3 | **22** | **66** |
| openclaw/openclaw | 3 | 3 | 4 | 4 | 3 | 2 | **19** | **57** |
| breferrari/obsidian-mind | 2 | 3 | 4 | 3 | 2 | 4 | **18** | **54** |
| eugeniughelbur/obsidian-second-brain | 2 | 3 | 3 | 3 | 2 | 4 | **17** | **51** |

One line justifications:

- Cora's Core, 24: Evidence 4, a measured campaign with locked keys and a recorded failure, held below 5 because its founding comparison is one small run and its tests are self built. Developmental validity 3, probation and gates exist on paper and are probationary, and its own peer review record states that whether a written lesson changes behaviour is untested. Architecture 4, tight core, topic files, supersession and a routing state index, with the synthesis governance gap its own docs admit. Safety 4, classify at write time, fail closed, outbound gate and critical failure classes tested, with the outbound gate new and unproven over time. Testability 4, pre written scoring rules and criticals across eight runs, live cold exam still owed. Buildability 5, plain files and one small script, no runtime change.
- tigerless-labs/agent-memory, 23: Architecture 5, the best file native retrieval design in the set. Developmental validity 4 for consolidation and forgetting as designed processes. Safety 3, automatic forgetting without owner gates. Evidence 3, strong design commitments, few published numbers.
- EverMind-AI/EverOS, 22: Evidence 4, published benchmarks. Developmental validity 4, episodes, profile and self evolution as first class ideas. Safety and Buildability held at 3 by self rewriting memory without visible gates and a Python plus vector index stack.
- openclaw/openclaw, 19: Safety 4 and Architecture 4 on the strength of provenance quarantine and the workspace file design. Buildability 2 because adopting its memory means adopting its platform. Evidence and Testability 3, enormous usage but no memory specific test record in the docs read.
- breferrari/obsidian-mind, 18: Architecture 4 for the vault and hook design, Evidence and Testability 2 because nothing is measured or scored in its docs.
- eugeniughelbur/obsidian-second-brain, 17: Buildability 4, install and go across many agents. Evidence and Testability 2, demos instead of measurements. Architecture 3, breadth over discipline.

Where Cora's Core placed: first of the six on the document score, by one point over tigerless-labs/agent-memory. That margin is inside the noise of a single reviewer scoring documents, and this report does not pretend otherwise. On stars it is last by an enormous distance: it is days old, and the smallest match above it has 4,053 stars.

## Steal list, proposals only, nothing adopted by this report

1. Boundary triggered write capture with the full trace copied first (tigerless-labs/agent-memory), so a missed note is never a lost memory.
2. A rebuild from files loses zero knowledge test as the concrete form of the Gap 7 restore drill (tigerless-labs/agent-memory).
3. File provenance records with quarantine and a listing of excluded memory files (openclaw/openclaw).
4. One recognised external benchmark run at the 31 December audit, so not every score is home made (EverMind-AI/EverOS practice).
5. A challenge check, new plan against recorded decisions, as a memory use (eugeniughelbur/obsidian-second-brain).
6. Decision records as a named note type (breferrari/obsidian-mind).

## Honest limits

- Scores come from READMEs and docs read on 8 December 2026, not from running any of these systems. A system with modest docs and excellent behaviour would be underscored here, and a system with polished docs and poor behaviour overscored. The Atlas comparison carried the same limit.
- One reviewer, the system's own agent, scored all six including its own system. The peer review avoided this by scoring blind and locking on arrival; this comparison could not, and its Cora's Core row should be read with that discount applied.
- Star counts are a snapshot of 8 December 2026 and move daily. Several repos in this space are very young, with creation dates in late 2026, and their counts are volatile.
- OpenClaw is a platform, not a memory method; including it follows Joseph's steer to check OpenClaw style systems, and its score reflects its memory layer only.
- The borderline calls (memU and memsearch excluded, EverOS included) turn on one distinction: whether the files are the canonical store that a human edits directly, with any index derived and rebuildable, or whether a service or vector store is where the memory actually lives. Reasonable reviewers could draw the memU line the other way; its markdown wiki surface is real.

## Audit proposals from the their-standards tests, 8 Dec 2026

After this comparison, Cora's Core was tested against each system's own standard (full report kept with the trial record). Verdicts: tigerless rebuild test, meets at file level; EverOS benchmarks, partly meets (LoCoMo 40 question sample, 37 of 40 adjudicated); OpenClaw provenance, partly meets (behaviour yes, mechanism no); obsidian-second-brain ingest and challenge, meets as a functional probe; obsidian-mind session start recall, meets qualified (start set 9 of 15, retrieval recovered the rest).

Three proposals were logged for the 31 December 2026 audit, approved by Joseph as proposals only, nothing adopted:

1. A provenance doctor listing in the skim tool: unclassified notes, externally sourced notes, and anything excluded from the loaded set, closing the OpenClaw mechanism gap.
2. Full benchmark coverage at the audit: LoCoMo across all conversations plus a LongMemEval sample, so the benchmark result is a comparable score, not a sample.
3. Candidate Rule 11, list completeness: when a question asks for all of something, retrieval sweeps until a full pass adds nothing new. To be sandbox tested first and adopted only if the retest moves the number, the same treatment Rule 9 received.
