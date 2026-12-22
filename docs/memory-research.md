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

## Unresolved

An exact quote proves that the words exist. It cannot establish the truth of a speaker's claim, the importance of a clue, or every connection between chapters. Implicit dependencies may escape automated invalidation. Historical queries follow publication order and the currently accepted text. They cannot reconstruct a character's personal timeline without recorded evidence. The scale test uses synthetic text and does not evaluate a model's reading accuracy. Client-specific performance and actual Gemini extraction quality require separate trials.
