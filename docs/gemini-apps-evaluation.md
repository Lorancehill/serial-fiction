# Gemini Apps compatibility and matched writing trials

## Compatibility problem and reproducible build

The full local installation includes Python helpers and is intended for a tool-enabled writing workspace. A user-reported Gemini Apps rejection referred to executable scripts. The Gemini Windows desktop Skills editor was inspected on 24 December 2026: the existing script-free Skill displayed an older set of writing instructions, omitting the newer viewpoint-character decision paragraph. It was left intact.

The separate Apps build uses the shared narrative guidance and replaces only local-memory, tracking, and command-dependent instructions with explicit manual handoff guidance. It writes one plain Markdown file. The build fails on incompatible source changes instead of silently dropping them. It reproduced the previously prepared phase-six upload file byte-for-byte (SHA-256 63a935502e4c1f08c6cab6cc44d556a1c5db9413f1b913524d338eff386a6235, 42,582 UTF-8 bytes). The stage-seven additions concerned local retrieval and source evaluation, not the script-free instructions.

~~~bash
python3 -B tools/build_gemini_web.py ../serial-fiction-web
python3 -B tools/build_gemini_web.py ../serial-fiction-phase6-eval --name serial-fiction-phase6-eval
python3 -B tests/test_gemini_web.py
~~~

A separate evaluation name was used; only the name field differs. The desktop UI accepted the single SKILL.md file through Customize > Skills > Create > Upload, displayed the parsed name and instruction text, and confirmed Skill created. Both the old and new entries appeared in the actual chat @ menu. The new entry was explicitly selected from that menu in two fresh chats, producing a Skill mention in the submitted prompts. Both real requests completed without a script restriction or generic refusal. This is observable UI-level selection and successful generation, not access to the service's internal activation logs. Existing settings and the old Skill were not replaced or deleted. The new entry can be explicitly selected and the old one remains a fallback.

## Synthetic matched writing trial

Reproduce the scenario briefs, which are newly invented for this test and include no private manuscript:

~~~bash
python3 -B tests/writing_trials.py A
python3 -B tests/writing_trials.py B
python3 -B tests/writing_trials.py A --body-file /path/to/a-response.txt
~~~

Run each brief unchanged in two fresh conversations using the same displayed Neon High model and reasoning mode. In one, explicitly choose the script-free Skill from the @ menu; in the other, do not select a Skill. Keep the requested 350-500 body characters and prose-only format. Scene A tests the protagonist's decision under financial pressure and the limits of her knowledge of a receipt. Scene B tests emotional attachment, private truth versus a character's belief, and a small meaningful change. Reverse the order for the second pair. Record a refusal separately, never as a bad score for an absent text.

The actual desktop trial used these four independent fresh chats in the order A selected, A baseline, B baseline, B selected. The desktop sometimes reset to Helium High on a new chat; the existing Neon High option was selected again before submission. The displayed mode was Neon High in all four submissions. No web browser, private manuscript, paid API or new account authorization was used. The baseline did not explicitly select a Skill. Automatic selection or other host-side personalization cannot be independently excluded; this is an explicit-selection comparison, not a verified no-Skill backend experiment.

| Scene | Condition | Body characters | Response | Key observations |
| --- | --- | ---: | --- | --- |
| A: sale or repair | Baseline | 424 | Prose | Keeps the receipt's source hidden, no access to seller's thoughts, requested outcome. More handling detail, less explicit decision rationale. |
| A: sale or repair | Selected | 437 | Prose | Preserves the same outcome and viewpoint limits, explains uncertainty about the sale and loss of the heirloom. The bargaining-to-loss inference is compressed enough to risk a logical gap. |
| B: the last box | Baseline | 421 | Prose | Keeps the key's origin hidden and requested outcome. Opening states the character's mistaken belief as if it were a narrative fact. |
| B: the last box | Selected | 405 | Prose | Explicitly attributes the belief to the viewpoint character; does not expose the hidden return; realizes the requested emotional action. |

All four returned body lengths are measured by counting Unicode letters and decimal digits in the visible story body, not the model's claimed count. None was rejected or refused. The two scene A responses interpreted an ambiguous phrase in the same brief as a sixty-yuan shortfall; the requested repair price is unambiguous, but the available cash and total fare are not. Do not treat that as a contradiction caused by either condition.

## Independent condition-blind reading

A reviewing agent did not receive the generation conditions, ability claims, original or intended Skill rules, or expected preference; the sample order was reversed between scenes. It received the story constraints and visible prose only. It was not a human-reader panel or an authorship detector.

- Scene A: the reviewer slightly preferred the baseline, citing concrete action and restrained dialogue. The selected version gives a clearer character judgment but inadequately links negotiating with permanently losing the tool. Both have functional viewpoint boundaries. The smallest edits would connect the baseline's choice or clarify the selected version's sale-dependent loss. Both still lean on repeated gestures, weather and object detail.
- Scene B: the reviewer slightly preferred the selected version, primarily because it preserves the distinction between the character's belief and story fact. The baseline's final image was judged more resonant. Both rely on notably similar invented memories about injuring a thumbnail when fitting the key cover; both retain the hidden truth, avoid the landlord's thoughts and keep the conclusion understated. Neither should be described as proof of a learned personal narrative voice.

The result is mixed: meaningful compatibility and narrative knowledge-boundary evidence, but one preferred sample per condition and no consistent literary preference. These are four outputs of a variable service from two prompts, not a statistically powered benchmark. The one-shot preferences do not justify a sweeping rewrite, a general prohibition on gestures or short sentences, optimizing a detector score, or asserting a sustained improvement across a whole chapter.

## Author-style follow-up

The local style regression already checks scoped preferences, independent supporting chapters, counterexamples, changed accepted revisions, ambiguous draft variants, formatting, and skipped/unattributed changes. The Apps build retains the manual equivalent and asks for explicit author-attributable draft/revision pairs. No verified pair of a model draft and a personally revised accepted chapter was used in this trial; a generated text alone supplies no evidence of author preferences. Do not fabricate support votes or upload private chapters for this comparison.

The next gate is two real, independently attributable edits of short scenes, retained privately, to establish a tentative scoped preference and test it on a new held-out scene. Keep causal evidence, narrative disclosure and approved language intact. Let the author compare unlabelled versions and note the edits they actually need, then decide whether to run a 2,100-2,400-character chapter trial. A generic detector result is not a substitute for this author feedback.

The script-free build does not add local SQLite, automated extraction, exact built-in length counting, or persistent state to Gemini Apps. Use the local agent for those operations or explicitly transfer the approved handoff. There were no changes to the underlying narrative rules in this compatibility fix.

## Subsequent scene-flow refinement

A narrow change to the shared scene rules distinguishes requesting a possible option from accepting it and incurring its consequence. It also requires reading connected Chinese sentences in context rather than forcing omitted subjects or added particles, and revisiting repeated physical reactions or atmospheric cues that do identical narrative work. This does not change the persistence or style-evidence rules.

The two new cases in [manual regressions](../tests/cases.md#voice-and-narrative-texture) use fictional situations independent of private manuscripts. An isolated reviewing-model run loaded the newly generated one-file Apps Skill and revised the two synthetic scenes. In the rehearsal-room scene, the response preserved the opportunity to ask for an extension, attributed forfeiture to missing the deadline, and justified paying now through the student's work shift and desire for certainty. In the easel scene, the response kept the friend's arrival uncertain, retained the recognizable chalk sound, completed the return to the teacher and left for class, without the redundant humming lights, repeated pauses or touching the metal. These are observable constraint checks from a local agent following the generated instructions, not a matched Gemini run, human preference study, or evidence about authorship classification. The earlier installed Apps entry was not overwritten in this refinement; the new one-file build must be tried explicitly in Gemini before any upgrade.
