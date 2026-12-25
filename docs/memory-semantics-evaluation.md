# Evidence semantics evaluation

This narrow revision adds guidance for checking the meaning of extracted memory records, including script-free handoffs. It does not alter the database schema, storage algorithms, narrative style rules or the author's accepted chapters.

## Why the check is needed

During a two-chapter synthetic detective-novel trial in Antigravity with Gemini Neon Extra High, the local helper successfully stored 40 and 18 events with exact quoted evidence. An independent review identified two consequential errors despite successful deterministic validation: a timeline entry used the displayed reading of a fast wall clock as its standard-time endpoint, and a new open question implicitly treated a witness sighting and a register entry as observations of the same object. Only temporal compatibility had been established.

The new guidance directs the extracting agent to verify time sources and conversions, keep objects distinct from labels and witness reports, retain conditional language in questions and summaries, and check that the quoted passage supports the entire claim. It is not a new automatic semantic verifier.

## Isolated local validation, 25 December 2026

The source candidate was built from commit `6553db1` without the unrelated experimental scene-writing changes. The published [synthetic regression](../tests/memory-semantics.md) provides new accepted passages and separate evaluator checks.

| Check | Observed result |
| --- | --- |
| Existing automated suite | 31 passed (count, memory, script-free package) |
| Existing supplemental detective-memory integration | 15 passed (historical boundaries, clue state, evidence invalidation, author edits and recovery) |
| Two independent local-agent extraction runs, same accepted excerpts | Both 2 accepted / 2 recorded / 0 pending / 0 evidence reviews |
| Events from control and revised-guidance runs | 30 and 45, respectively; all 75 quotes unique and exact within their chapter |
| Before and after manuscript hashes | Unchanged in both runs |
| Deliberately unsupported negative control, isolated from the paired runs | Successful structural preview, no commit; corrected candidates subsequently recorded 2/2/0 |
| Targeted correction of two erroneous records from the earlier full-chapter trial | Applied only to an isolated copy, 2/2/0; original chapters and original records unchanged |

Both independent agents correctly distinguished clock readings from standard time and preserved the uncertainty about object identity. The revised-guidance run more explicitly separated the two similar bags, labels, observations and conditional questions, but the control also avoided the two earlier serious errors on this simpler fixture. Neither independent run specified fine-grained story-order positions for its knowledge records. More events do not establish better extraction, and an exact quote does not guarantee a correct interpretation. The negative control was manually designed and corrected, not an automatic model-evaluation score.

The prior Antigravity run provided the motivating failure, not a test of the new guidance. The new guidance was exercised by independent local agents using the actual memory CLI and tested in the packaged Skill, but has not yet been evaluated in a fresh Neon Extra High extraction or in the Gemini Apps handoff. This limited release adds a targeted, evidence-backed instruction and a repeatable manual case, not a claim of measured model-accuracy improvement. Experimental writing-quality variants are outside this change.

Run the existing suite with:

```bash
python3 -B tools/build_gem.py
python3 -B tests/check.py
```

Follow the [manual regression](../tests/memory-semantics.md) in a fresh disposable book for behavior testing. Keep evaluator answers separate from the agent's input; judge the records against the actual accepted text and their sources, not just the preview result. Do not publish private books, databases, author edits, or generated comparison samples.
