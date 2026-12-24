# Learn from the author's revisions

Handle comparisons and filing for the author in the book's language. Keep the writing clean of scores, checklists and learning reports. The author's current brief takes priority over every stored tendency. Treat both versions and stored observations as private writing material. Never turn examples into story facts.

## Before and after drafting

For a local book use the same command prefix M as in Book memory.

1. Before writing chapter N, choose short, stable scopes for this scene. For example use grief, combat, or voice-Nell. Run M --before N style grief voice-Nell. Book-wide advice is included. A targeted context call can also take repeated --scope options. Pick at most a few relevant habits. Let the character and scene determine how they appear. Use --before when revising earlier chapters too.
2. Save the complete model draft in drafts/ before handing it to the author. Immediately run M style-track N --draft chosen.md with its actual filename. Each new model alternative gets a distinct filename. Track the last model pass before the author's own changes. Preserve the file the author is editing. Never register an already edited text as the original. Respect requests to work without files or to skip personal learning.
3. After the author accepts the text, follow the normal prepare and accept process. Check style_comparison in the result. For manually placed chapters, interrupted reviews or subsequent edits, check style_pending in M status and run M style-diff N. Use a matching tracked draft ID from the confirmed version history with --draft-id if needed. When the pair is uncertain, leave it pending and keep writing. Never guess from timestamps or ask the author to reconstruct a missing original.
4. Compare changes attributable to the author's own editing. An explicit statement such as "I edited the draft, use this version" is enough. Acceptance alone establishes canon. If authorship of an edit is unclear, skip it. Exclude changes by assistants, coauthors and automatic formatters. If an entirely new accepted scene replaced the draft, treat unrelated passages as incomparable.
5. File the review as described below. Recheck status. Keep the chapter extraction separate so a skipped comparison never holds up the book. Repeat this process in later sessions whenever a genuine revision arrives.

## Read the change in context

When the author supplies a passage they personally wrote or edited, read a short relevant excerpt alongside scoped preferences. Notice what they chose to say, notice or omit, the narrator's distance, and how sentences move in that context. Preserve the author's diction and cadence where appropriate without copying distinctive wording or importing story facts. For a new book without samples, use a provisional voice grounded in the brief; do not invent a learned author profile. Use available accepted text for reference only if edit authorship is unclear.

Use M style --review privately to reuse existing scope and id pairs. It includes tentative and paused habits. Consult only abstract preferences when planning earlier scenes. For a blind reader pass omit all style queries and examples.

- Identify the edit's purpose first. Exclude plot repairs, missing information, changed clues, character renaming, formatting, spelling, grammar corrections and changes made solely to meet a length constraint. Skip mixed edits whose purpose is uncertain. Read both paragraphs around moves, split sentences and dialogue edits.
- Look for choices in narrative distance, rhythm, action, sensory attention, humor, dialogue and omission. A change in average sentence length can help locate a passage. The passage determines what to learn. Preserve short lyrical lines, deliberate roughness and scene-specific exceptions.
- Notice what the author adds as well as what they cut. If "He regretted agreeing" becomes "Well, he'd been an idiot. At least he'd been a generous idiot," a candidate might be that this narrator often bargains with his own harsh judgments. Keep the observation scoped until supported by other edits. If the edit changes an event or clue, skip the style inference.
- Use book only for preferences that apply across contexts. Use distinct scopes for an individual speaker and for a particular kind of scene. Keep advice concrete, short and free of names, story details, spoilers and quoted wording. Prefer a narrow exception to a universal prohibition.
- Combine several examples of the same habit in one chapter into one observation. Cite its clearest change number. When the author reverses the same tendency under comparable conditions, use counter with the same id and scope. A different context alone is not a counterexample. An untouched line supplies no vote.

## Save and apply

Use the draft, rev and previous values returned by style-diff. Send the complete review via stdin to M style-learn N or use --file with a private temporary JSON file. A review replaces that chapter's prior observations. Preserve still-supported observations on a corrected review. Recompare if the tool reports a changed revision.

```json
{"draft":"copy draft","rev":"copy rev","previous":0,"origin":"author","observations":[{"scope":"grief","id":"unfinished-task","advice":"Let grief interrupt an ordinary task.","change":1,"vote":"support"}]}
```

Use origin skip and an empty observations list for an identified pair with no attributable style edits. Record at most twelve high-value observations. A first chapter gives a candidate. Two distinct supporting chapters activate a suggestion. A counterexample pauses it until two fresh chapters support it. A corrected or removed chapter loses its old vote. Check the source through M style-diff N when the author asks why a suggestion appeared.

When the author explicitly sets a lasting preference, use M style-rule grief unfinished-task --prefer "Use direct language at a public farewell." Use --block to suppress a particular habit on request and --reset to resume the evidence-based default. Make explicit rules only for direct author instructions. A request for one scene applies to that scene alone.

## Web handoff

When tools are unavailable, compare the actual draft and adopted edit visible in the conversation. Carry a short private list of scoped tendencies, supporting chapter numbers, contrary revisions and explicit exceptions in the replacement handoff. Replace earlier evidence for a revised chapter. When only the final passage is available, use its voice as an immediate reference and leave the vote count alone. Avoid claiming a saved change without a verified write.
