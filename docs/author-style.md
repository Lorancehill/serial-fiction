# How the agent learns from your edits

Ask for a chapter in your local book workspace. Edit the draft in your usual editor, then tell the agent you edited it and which file to accept. The agent handles the comparison and the bookkeeping. A new chapter can go straight into chapters/. An alternative to an existing chapter remains a proposal until the author merges it.

> Draft chapter 12 in the clerk's viewpoint. Save it so I can edit it.

> I edited the file you gave me. Accept it as chapter 12.

> Draft chapter 13. Keep the clerk's dry humor.

The local tool saves the agent's first version before you edit it, aligns paragraphs in the accepted version and returns changes with nearby text. Gemini interprets the purpose of an edit and records only attributable stylistic choices. The tool stores those observations per book and retrieves a short list for later writing. This changes the context supplied to the agent. The model weights stay fixed.

## What counts as a habit?

Imagine you cut an explanation of grief and leave a character counting clean plates for an absent guest. Later you replace a different character's speech about loss with a stalled routine. Those edits could support the same preference for expressing loss through an interrupted task.

| Situation | Result |
| --- | --- |
| The first edited chapter contains six examples | One tentative observation for this preference |
| Another chapter independently supports the preference | A gentle suggestion for grief scenes |
| The next chapter is a chase | Only book-wide and requested chase or character scopes apply |
| A later comparable edit reverses the preference | Pause until two later chapters support it again |
| An accepted file changes or disappears | Exclude the old review until it matches current text again |
| You give an explicit lasting preference | Use it immediately. You can block it or return to inferred behavior. |

The two-chapter threshold is a project default. Evidence is ordered by chapter number. Each scope and preference ID gets one vote per chapter. A duplicate pair of complete texts counts once. The agent can miss an edit's intent or choose inconsistent IDs. Ask “Why do you keep cutting the last line?” to inspect the actual revisions. Say “Keep that ending here” for one scene or “Stop applying that preference to this book” for a continuing correction.

## How the local workflow works

The [agent instructions](../references/style.md) contain the full protocol. These commands illustrate the ordinary path. The writing agent runs them at the book root.

```bash
M=.agents/skills/serial-fiction/tools/memory.py
python3 "$M" --before 12 context Nell --scope grief --scope voice-Nell
python3 "$M" style-track 12 --draft clerk.md
# After the author's edit and acceptance
python3 "$M" prepare 12 --draft clerk.md
# Supply both values returned by prepare
python3 "$M" accept 12 --draft clerk.md --base BASE --candidate HASH
python3 "$M" style-diff 12
python3 "$M" style-learn 12 --file .serial-fiction/review.json
python3 "$M" --before 13 style grief voice-Nell
```

- The draft snapshot survives edits to the same file. If several variants exist, the accepted filename can identify a unique source. An uncertain match returns choices. The agent can select an established original using --draft-id. Directly placed accepted chapters appear in the style_pending queue when a tracked draft differs.
- An identical draft contributes nothing. The agent excludes corrections of facts, typos, names, new plot material, model self-edits and ambiguous changes. It submits a skip review for a known pair with no eligible edits. A current review replaces earlier observations for that chapter. Repeated submissions are idempotent. Stale comparisons are rejected.
- Each saved observation points to a numbered change. The comparison uses Python's [SequenceMatcher](https://docs.python.org/3/library/difflib.html#difflib.SequenceMatcher) on lines. Nearby paragraphs help interpret splits and moves. A change can cover a whole paragraph or several lines. Simple sentence and paragraph counts are descriptive. Abbreviations, punctuation and mixed languages can affect them.
- Use style --review to inspect candidate, paused and blocked preferences. With --before N, observations come from earlier chapters only. Explicit author decisions are book settings across chapter boundaries. Keep any named secrets out of guidance. Repeated --scope options select relevant scopes for context. The default includes book-wide preferences.
- The unencrypted per-book SQLite file retains tracked drafts, accepted versions, links, observations and explicit decisions. Style examples stay outside canon and ordinary chapter search. Use a fresh raw-prose session for blind review. A local helper has no background watcher. It reads and writes on agent calls. The agent session can send selected excerpts to its model provider.
- A web Gem can compare the two versions available in chat. Carry the latest short preference summary and its supporting chapter numbers to the next session with the handoff. If the original is missing, start tracking with the next new draft.

## Research and evaluation

[Whose story is it?](https://aclanthology.org/2025.ijcnlp-long.82/) studied author writing sheets for story generation. [CIPHER](https://papers.nips.cc/paper_files/paper/2024/file/f75744612447126da06767daecce1a84-Paper-Conference.pdf) studies the use of edits to infer preferences for similar contexts. We use short scoped instructions and retrieve them only where relevant.

[arXivEdits](https://aclanthology.org/2022.emnlp-main.641/) and [work on revision intent](https://aclanthology.org/2022.lrec-1.591/) motivate comparing aligned text before inferring intent. [Renwei](https://github.com/MAXCUK/renwei/blob/476dc23138bee549df2fac3f76484552b59a8e57/skills/renwei-style/references/contrast-learning.md) records tentative changes and exceptions. [lit-critic](https://github.com/lit-pack/lit-critic/blob/29adcb8a06bbb43aa9ff22d5eae37b89440ed9ec/orchestrator/services/learning_service.py#L101-L159) consolidates recurring preferences. The thresholds here are engineering choices.

For an evaluation, hold out a later chapter, use its brief in two fresh sessions and give only one session the earlier scoped guidance. Randomize the two outputs. Compare the author's preference, time spent revising, continuity errors and unintended reuse of earlier phrases. Change the setting from a pawnshop to a hospital and check that old props and names stay behind. Repeat with a fight scene to check scope. [StoryTrans](https://aclanthology.org/2023.acl-long.827/) provides context for separating story content from style.

## Unresolved

Local tests cover provenance, retrieval and invalidation. How reliably a particular Gemini version separates a stylistic change from a plot repair, and how much editing time it saves, require trials with real author revisions.
