# Long-term memory for a serial

Let the author decide which chapters count, then let the writing agent do the filing and retrieval. Keep each claim traceable to accepted text and withdraw stale records when that text changes.

## What other projects do

These observations come from source and documentation review. They are not benchmarks of third-party software.

| Project and primary source | Observed design | Decision for Serial Fiction |
| --- | --- | --- |
| [webnovel-writer chapter commit](https://github.com/lingfengQAQ/webnovel-writer/blob/master/webnovel-writer/scripts/data_modules/chapter_commit_service.py) and [retrieval](https://github.com/lingfengQAQ/webnovel-writer/blob/master/webnovel-writer/scripts/data_modules/rag_adapter.py) | Separates commit work from derived views and supports chapter-bounded retrieval. | Recompute the state at a chapter boundary, including summaries, rules, unresolved clues, and the previous ending. |
| [Novel Studio schema](https://github.com/bbaz123/novel-studio/blob/Experimental-Version-v1.0/db.js) | Stores chapter revisions and distinguishes characters, relationships, world entries, and story memory. | Use a small per-book SQLite archive and typed changes. Keep accepted prose editable as ordinary files. |
| [ink-skill observer](https://github.com/PapainTea/ink-skill/blob/main/reference/observer.md) | Instructs an agent to extract changes from the actual text in a separate pass. | The agent reads the final version. A local program verifies quoted spans, source versions, and recorded dependencies. |
| [SillyTavern World Info](https://docs.sillytavern.app/usage/core-concepts/worldinfo/) | Uses keyword activation with limits and warns about whole-word matching in languages without spaces. | Search Chinese substrings directly and expand aliases one step for related records. Return short excerpts with locations. |
| [AI NovelGenerator vector store](https://github.com/YILING0013/AI_NovelGenerator/blob/main/novel_generator/vectorstore_utils.py) | Splits text and retrieves similar passages through embeddings. | Keep the first version local and dependency-free. Exact lookup is easy to verify but may miss paraphrases. Supply aliases, multiple short terms, and evidence-linked entries. |

## Where the memory runs

[Antigravity skills](https://antigravity.google/docs/skills/) support bundled tools under the client's [permissions](https://antigravity.google/docs/permissions/). [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) also use on-demand activation. A working local agent still needs the book folder, Python, and permission to run the tool.

[Google's Gem documentation](https://support.google.com/gemini/answer/15146780?hl=en) explains how a linked Drive file can supply updated knowledge. This does not establish automatic writes to a local book. A plain web session receives a handoff from the author. A local session can produce a current context snapshot for that handoff.

## Evidence and scene order

The local helper keeps a thread tied to one question, records individual evidence links and reconstructs a holder's state from a bounded history. The following sources informed the design.

- [InkOS](https://github.com/Narcooo/inkos/blob/9a46f831a14d9b1e18dfa88ad578b26a6f395241/packages/core/src/utils/hook-arbiter.ts) distinguishes a proposed question from an update to an existing ID. [NovelAgent](https://github.com/shjkea/NovelAgent/blob/8454a876c0e1b73b9831317051eff95ff2475b00/tests/test_repair_rollback_scope.py) tests preservation of later edits.
- [PercepToM](https://aclanthology.org/2024.emnlp-main.1105/) motivates recording access to a statement and belief in it separately. [Flashback generation](https://aclanthology.org/2022.naacl-main.104/) motivates explicit relative event order.
- [Provenance Semirings](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf) describes alternative and joint support. Our implementation restricts source references to earlier chapters and separately tracks stated motives.
- [SQLite transactions](https://sqlite.org/lang_transaction.html) coordinate database writers. [File linking](https://man7.org/linux/man-pages/man2/link.2.html) protects an occupied pathname when publishing a new file. The helper recovers unfinished indexing from the accepted files.

## Extraction as a bounded two-part workflow

The [Antigravity Skill guide](https://antigravity.google/docs/skills/) and [Gemini CLI Skill practices](https://geminicli.com/docs/cli/skills-best-practices/) support keeping task-specific instructions separate from repeatable deterministic helper operations. For this project the client still interprets the chapter: no Gemini API key or separate billing is required by the helper. The [Gemini structured output guide](https://ai.google.dev/gemini-api/docs/structured-output) distinguishes structural validity from meaning. We therefore package the accepted chapter with earlier context and validate proposed records against exact source versions, quoted evidence and dependency rules. The [SQLite transaction interface](https://sqlite.org/lang_transaction.html) permits a preview to exercise the same live implementation, including links across records in one batch, then discard the transaction. It is not a substitute for interpreting each claim in context. Later changes between preview and record are revalidated.

## Unresolved

An exact quote proves that the words exist. It cannot establish the truth of a speaker's claim, the importance of a clue, or every connection between chapters. Implicit dependencies may escape automated invalidation. Historical queries follow publication order and the currently accepted text. They cannot reconstruct a character's personal timeline without recorded evidence. The scale test uses synthetic text and does not evaluate a model's reading accuracy. The optional [real Chinese novel protocol](real-chinese-evaluation.md) tests local retrieval and evidence against manually audited passages from a public-domain edition. Client-specific performance and actual Gemini extraction quality require separate trials.
