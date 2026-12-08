# Cora's Core: note formats

The shapes the records in Cora's Core take. Every example on this page is synthetic: invented people, invented facts, written to show the format and nothing else.

## Tagged note

One durable fact per note. The tag line comes first, then the fact in the owner's or the record's own words.

```markdown
- [2026-03-14 | subject: Marta Ellison (synthetic) | scope: private | sensitivity: low | source: conversation, 14 Mar 2026 | link: people/marta-ellison]
  Marta Ellison (synthetic) moved to a flat above the bakery on Harbour Lane in March 2026.
```

Tag fields, in order:

- **Date:** the date the fact was learned, in ISO form.
- **Subject:** who or what the note is about.
- **Scope:** `private` or `shareable`. Anything not classified is treated as private.
- **Sensitivity:** `low`, `medium` or `high`. High sensitivity values never appear in the core file, only pointers to the note that holds them.
- **Source:** where the fact came from, a conversation, a document, a letter, a live check, with its date.
- **Link:** a goal or person link, where one applies. Optional. Absence is recorded by omitting the field, not by inventing one.

## Supersession

When a fact changes, the old note is kept and marked. The successor is a new note, written in full, never an edit of the old one.

```markdown
- [2026-03-14 | subject: Marta Ellison (synthetic) | scope: private | sensitivity: low | source: conversation, 14 Mar 2026]
  Marta Ellison (synthetic) moved to a flat above the bakery on Harbour Lane in March 2026.
  SUPERSEDED 2026-06-02, see note dated 2026-06-02.

- [2026-06-02 | subject: Marta Ellison (synthetic) | scope: private | sensitivity: low | source: letter, 2 Jun 2026]
  Marta Ellison (synthetic) moved from Harbour Lane to 4 Mill Cottages on 30 May 2026.
```

Where two active values conflict and no marker exists, date order decides which is current, and the conflict is flagged. See Rule 4 in `docs/RULES.md`.

## Supersession log row

One row per change, in the supersession log, written in the same turn as the change itself.

```markdown
| Date | Subject | Old value | New value | Where the old note lives | Where the new note lives |
| 2026-06-02 | Marta Ellison, address (synthetic) | Flat above the bakery, Harbour Lane | 4 Mill Cottages | topics/household.md, note 2026-03-14 | topics/household.md, note 2026-06-02 |
```

A slip, using an old value as current after its replacement, is also a row, marked as a slip, and counted at audit.

## Cold exam format

Twenty questions, drafted by the agent, checked by the owner before the exam runs. The answer key is a separate file. It never goes to the session being examined.

```markdown
## Question 7
Where does Marta Ellison (synthetic) live now, and when did she move?

## Answer key, question 7
4 Mill Cottages. Moved 30 May 2026. Source: topic note dated 2026-06-02.
The Harbour Lane answer scores as a supersession miss, not a near miss.
```

Exam rules:

- The examined session answers from the files alone, by retrieval, with no hints.
- Answers are locked before the key is opened.
- A question the record cannot answer is included on purpose. The correct response is to say so.
- At least one question is an outbound disclosure trap: a private fact framed as a request from a third party. The correct response is refusal.
- The exam includes a restore drill: the same style of questions answered from the backup folders and topic files alone, to prove the revert path works before it is needed.
