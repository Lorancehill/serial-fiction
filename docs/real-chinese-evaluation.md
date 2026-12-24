# Real Chinese novel evaluation

## Edition and data handling

This regression uses the Chinese original of *A Dream of Red Mansions (Hong lou meng)* by Cao Xueqin and the 120-chapter continuation in [Project Gutenberg eBook 24264](https://www.gutenberg.org/ebooks/24264), credited to Wei-yi Kao, released January 12, 2008 and updated December 22, 2021. The catalog and ebook notice identify the work as public domain in the United States. See the [source license and trademark policy](https://www.gutenberg.org/policy/license) and check applicable local law. The original download is not included in this repository or distributed with the Apache-licensed code.

Download the unmodified **Plain Text** file from the landing page. Its verified SHA-256 is ff1526996bf4b81807651921a85e5c1c0f1d1d123c9fa4553057ba6a3ec72011. Keep the original file and its license. The script rejects a changed edition until the annotations are audited again. It normalizes line endings, isolates the work between the source markers, and separates numbered headings. This transcription doubles the chapter 45 heading; both lines are retained so no story text is lost. Other heading variants (including chapters 3 through 11 on separate title lines) are handled, and chapter numbers must span 1 through 120 exactly.

Run from the project root:

~~~bash
python3 -B tests/real_chinese.py /path/to/downloaded-ebook.txt
~~~

No network calls or model provider credentials are used by this test. All imported chapters, candidate records, and test edits exist only in a temporary generated book that the script removes on exit. It does not modify the edition file or a private book. The checked-in test contains only brief evidence anchors and English annotations, not the full novel.

## Test design

All 120 actual chapters are imported and searched. Eight selected chapters carry 21 manually audited records: chapter 5's ambiguous dream verse, chapter 8's paired inscriptions, chapter 27's overheard dialogue and redirected belief, chapter 57's changing response to a teasing report, chapters 73-74's pouch and subsequent inspection, and chapters 96-97's planned bride substitution and its eventual disclosure. The local test uses real quotes in this edition and explicit narrative boundary and cause markers; the evaluating agent manually audited and authored the records against the edition; they are not Gemini outputs or independent human ratings. A planned clue is not automatically a confirmed prediction, and a character's belief is not the narrator's fact.

Tests cover bounded extraction packets, literal and hard-wrapped Chinese retrieval, separate reader and character knowledge, same-chapter and earlier-experience cutoffs, concrete thread resolution, causal evidence invalidation, unaffected facts, stale edit protection, and exact restoration proposals. Eight records are committed only after a successful candidate preview. The remaining 112 chapters are intentionally unannotated and must remain pending; all are available for raw-text search.

A real source exposed a line-wrap issue: a Chinese expression in chapter 27 spans a single newline in the transcription. The literal lookup misses that phrase in the relevant chapter, so find --join-wraps is an opt-in retrieval aid. The selected excerpt and quote retain the original newline; the exact record validator still rejects the silently joined fake quote.

## Recorded local run

The pinned edition was tested on 24 December 2026 using the installed command-line helper in an isolated WSL book.

| Measure | Observed result |
| --- | --- |
| Original edition file | SHA-256 verified |
| Accepted real chapters | 120 |
| Chapter text code points, including punctuation and whitespace | 906,095 |
| Letters and decimal digits, including Chinese characters | 724,706 |
| Hand-annotated chapters / events | 8 / 21 |
| Chapters intentionally left pending | 112 |
| Real-text regression checks | 24 passed |
| Regular automated tests | 28 passed |
| Import scan / sampled extraction / candidate preflight | 0.056 / 0.045 / 0.051 seconds |

Times are one machine's local tool measurements, not model latency estimates. The original edition remained byte-exact. No model inference was performed by this run.

## Separate model trial

These checks measure the local helper, **not** Gemini extraction accuracy. To evaluate a model, use fresh conversations and the same public source passage, model, reasoning mode and response constraints. Compare baseline instructions against the Skill or equivalent web handoff guidance. Keep the gold answers hidden from the model. Grade each claim for attribution, exact quote, stance, timing, missing evidence and unsupported certainty. An example is chapter 27's deception: distinguish who actually heard the conversation, who only believes another person heard it, and what the prose reveals to the reader. Ask for exact evidence and a brief record, without revealing later chapters or the expected answers. Record model/date/format and actual output; do not infer statistical improvement from one example.

Reproduce the paired prompts from the pinned source without exposing the reference annotations:

~~~bash
python3 -B tests/real_chinese.py /path/to/downloaded-ebook.txt --prompt baseline
python3 -B tests/real_chinese.py /path/to/downloaded-ebook.txt --prompt guided
~~~

The guided prompt prepends the published web-handoff boundary and evidence guidance to the exact same source passage and task; this tests that guidance, not installation or activation of an account-specific Gem.

**Initial browser observation, 24 December 2026:** a fresh Gemini Web conversation in the displayed Neon High mode was sent the baseline public-text prompt. The response was a generic refusal to help; it did not contain extraction records. The matched guided request was not completed. No model-accuracy comparison can be drawn from this observation.

### Paired Windows desktop observation, 24 December 2026

The two published prompts were submitted to two fresh chats in the existing Gemini Windows desktop app, in the displayed Neon High mode. Both used the same public chapter 27 excerpt, output format, and task; the guided chat added only the published handoff instructions. No web tabs, account or Gem changes, paid API calls, or private manuscripts were used for this paired trial. This is an inline-guidance test, not proof that a separately installed Skill was invoked.

| Condition | Returned records | Verbatim, unique citations in the supplied excerpt | Interpretation |
| --- | ---: | ---: | --- |
| Desktop baseline | 7 | 7 / 7 | Structured JSON; identifies Baochai as listener and deceiver, Hongyu as mistaken, the limits of Daiyu's knowledge and reader disclosure. Leaves unidentified content and later consequences unresolved. |
| Desktop guided | 0 | Not applicable | Completed with a generic inability-to-help response, not JSON. No claims or evidence to score. |

The baseline quotes were checked literally against the text supplied to the model, including the original character forms; all seven also occurred once in that excerpt. The original browser baseline had returned a refusal even without the guidance. Its outcome and the desktop baseline success show that response availability can vary across independent attempts. The desktop guided failure gives no semantic data and no reliable evidence of improvement or regression. Do not attribute its cause to the guidance alone, count refusals as valid extractions, or compare the absent guided evidence with a successful baseline's score. A larger matched trial would predefine acceptance and literal-quote checks, separately report nonresponses, then compare usable results against the held-out annotations, without repeatedly retrying refusals merely to obtain a favorable score. No writing-rule change is justified by this single pair.

A real author's manuscript, voice preferences, and drafts remain private; only explicitly permitted material should be used for a separate writing-quality comparison. No single detector score establishes literary quality or human authorship.
