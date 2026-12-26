# Research status and matched writing-pair checks

This is an evaluation record, not a released narrative instruction, database update, authored-style profile, or claim that a model can complete any arbitrary writing task. The research baseline is commit `fcb5cb6bca9499abb7e5157bdf66cacee4e9f9b3`. The existing [evidence semantics evaluation](memory-semantics-evaluation.md) and [Gemini Apps writing trials](gemini-apps-evaluation.md) describe the narrower published work and its limitations.

## A reproducible length audit

A matched writing comparison requires a declared body-length range and a declared maximum pair difference, not just two individually acceptable chapters. Supply untouched, body-only UTF-8 files. The audit counts each Unicode letter (any L category) or decimal digit (Nd) once, excluding punctuation, spaces and line breaks, as the existing counter does. It also reports SHA-256 of each original byte sequence; different encodings of line breaks or a UTF-8 BOM can change a hash without changing the body count. This does not normalize or write either input.

Declare the ranges and permissible difference before obtaining either result. For example, for two Chinese full chapters:

~~~bash
python3 -B tests/pair_audit.py first-body.txt second-body.txt   --min 2100 --max 2400   --target-min 2220 --target-max 2280   --max-percent 3 --max-difference 65
~~~

Both soft-target endpoints may be omitted; when supplied they must be within the inclusive hard range. The soft target is informational. The allowed pair difference is the smaller of the integer floor of the shorter body's length multiplied by the declared percentage and divided by 100, or the declared absolute maximum. Exact decimal arithmetic avoids floating-point boundary errors. The JSON reports each count/hash, hard and soft status, the actual and allowed differences, `paired_match`, and `strict_eligible`. Exit status 0 means both hard lengths and the pair limit passed; 1 means a valid audit found a failed length requirement; 2 means arguments or inputs were invalid. `strict_eligible` means only eligibility on these length constraints. It cannot judge model consistency, actual literary merit, the author's preference, causal ordering, fair evidence, or a factual error. Neither output nor error includes body text.

Run the deterministic synthetic regression independently:

~~~bash
python3 -B tests/test_pair_audit.py
python3 -B tools/build_gem.py --check
PYTHONDONTWRITEBYTECODE=1 python3 -B tests/check.py
~~~

The validation includes Unicode categories, raw byte hashes, BOM and newline differences, exact floor and cap, hard versus soft requirements, invalid arguments/files and process exit status. The check is a research tool under `tests/`; it does not change the installable Skill, Gemini builds or memory engine.

## Results motivating the paired check

Independent first-draft research retained actual results without selecting, shortening, filling, retrying or overwriting the first completed text. Later direct-writing trials compared the complete existing guidance with a single additional pre-draft operation, not a deliberately weakened baseline. Reviewers recorded an anonymous whole-text preference before examining individual narrative functions, then examined evidence and objective constraints separately. This protects the distinction between a genuine reading impression, a functioning local passage, and causal claims about a method. A single reader and two model reviewers are not a population or authorship study.

The following are observed counts from isolated synthetic tests, not public story samples. They are reported in anonymous order or as unordered counts; the generated manuscript bodies, private feedback and full research candidate are not included in this repository.

| Research case | Body characters (L/Nd) | Hard range | Actual / allowed difference | Length result |
| --- | --- | --- | --- | --- |
| Independent short-scene pair A | 831 / 802 | 720–920 | 29 / 24 | Mismatch |
| Independent short-scene pair B | 839 / 824 | 720–920 | 15 / 24 | Matched |
| Dual-function integration case A | 1196 / 1119 | 1000–1200 | 77 / 33 | Mismatch |
| Dual-function integration case B | 1188 / 1123 | 1000–1200 | 65 / 33 | Mismatch |
| Independent full-chapter pair | 2375 / 2348 | 2100–2400 | 27 / 65 | Matched |

All percentages were predeclared at 3% of the shorter text, subject to an absolute cap of 25, 35 or 65 characters as appropriate. The two full-chapter texts both exceeded the soft target 2220–2280. This does not disqualify the predeclared hard length match. It is still important to report. These examples can be recreated as synthetic length-only fixtures, without private manuscript data; the table alone cannot independently reproduce literary evaluation.

The short direct-writing and dual-function trials produced mixed reader preferences. In the dual-function tests, independent detailed reviews found both the control and the research variants could achieve the intended paired literary functions and meaningful interaction between them. Pair lengths did not match in either comparison, and the added operation did not show stable benefit across both situations. This is evidence of feasible co-achievement, not superiority of the research instruction. The full chapter comparison removes the large length imbalance, but length qualification alone is not evidence for literary improvement. Do not generalize one successful fictional scene, publish personal revision preferences as universal rules, or optimize text detectors.

## Isolated memory safety research

A separate unreleased code candidate was tested locally against the same formal baseline. Recorded candidate patch SHA-256: `35cb037475683db89f55513178b4bf50aa0f19e36532dacd7ef0bda73c9b4d85`. Recorded isolated results: 42 automated tests passed; a full synthetic 1,100-chapter, 2,475,000-character stress case passed. Independent replay of two previously generated cases encountered 159 distinct evidence events and 84 local edges, with 24 overlapping quotations. Overlapping evidence alone was not a reliable reason to reject a dependency. The stricter candidate verifier detected four out-of-scope references in one real extraction dump; three quoted spans required manual shortening before that replay was accepted. The other 73-event case replayed unchanged. These observations justify investigating conservative dependency and evidence-review safeguards, not silently publishing the candidate.

The candidate patch and raw replay cases are separate, unreleased artifacts, not present in this checkout; these historical results cannot be independently reproduced from this note alone. A read-only application check against the formal baseline succeeded. This is not proof that the candidate completes a real model-driven writing and author-editing loop, that every model extraction has correct semantics, or that all old database workloads are safe. The prospective release gate remains independent deterministic regressions and real, fresh model-driven writing, accepted-revision, evidence review/invalidation and subsequent retrieval in the intended tool-enabled client, with quoted evidence and knowledge boundaries checked against actual text. Preserve the author's accepted work, original revision history, and unresolved hypotheses. Do not merge an isolated safety or writing-instruction candidate solely because of local tests or one literary preference.

## Research gate

To assess narrative integration, distinguish overall initial reading, relative specific strengths, whether both required literary functions are actually present and shape the same event chain, and a later independent factual audit. Keep model and author observations separate, and preserve a genuine negative or mixed result. A candidate needs reliable improvement without degrading another necessary function or hard fact. A matched pair is an experimental precondition, not a success result. The local audit does not implement a semantic or literary evaluator. No new narrative or memory rules are introduced by this research tooling.
