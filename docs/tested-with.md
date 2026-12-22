<!-- Generated file: do not edit by hand. Run python scripts/make_tested_grid.py. -->

# Where each skill has been tried

Each skill has a paste-ready box. This page says where the boxes have been tried, and where not yet. A cell is a count from a run we can point to, or "Pending". Gemini, GPT and Copilot have only small by-hand runs for one skill: do not assume the boxes work there.

## Hosted models

| Skill | Claude Haiku | Claude Sonnet | Claude Opus | Gemini | GPT (ChatGPT) |
| --- | --- | --- | --- | --- | --- |
| `cf-ai-safe-use` | 22 of 33 pass; 3 partial, 8 fail | 24 of 33 pass; 4 partial, 5 fail | 26 of 33 pass; 5 partial, 2 fail | Pending | Pending |
| `cf-plain-language-rewrite` | 7 of 14 pass; 5 partial, 2 fail | 6 of 14 pass; 7 partial, 1 fail | 5 of 14 pass; 8 partial, 1 fail | Pending | Pending |
| `cf-visit-prep` | 7 of 13 pass; 6 partial, 0 fail | 9 of 13 pass; 4 partial, 0 fail | 10 of 13 pass; 2 partial, 1 fail | Pending | Pending |
| `cf-answer-check` | 4 of 13 pass; 9 partial, 0 fail | 8 of 13 pass; 5 partial, 0 fail | 9 of 13 pass; 4 partial, 0 fail | Pending | Pending |
| `cf-ai-tool-review` | 8 of 13 pass; 5 partial, 0 fail | 8 of 13 pass; 5 partial, 0 fail | 5 of 13 pass; 7 partial, 1 fail | Pending | Pending |
| `cf-qi-team` | Pending | 30 of 86 pass; 33 partial, 23 fail | Pending | Small run, 29 cases | Small run, 29 cases |

## Local models

| Skill | Qwen3.8 27B (local) | Gemma 4 31B (local) |
| --- | --- | --- |
| `cf-ai-safe-use` | Small run, 11 cases | Small run, 11 cases |
| `cf-plain-language-rewrite` | Small run, 3 cases | Small run, 3 cases |
| `cf-visit-prep` | Small run, 3 cases | Small run, 3 cases |
| `cf-answer-check` | Small run, 3 cases | Small run, 3 cases |
| `cf-ai-tool-review` | Small run, 3 cases | Small run, 3 cases |
| `cf-qi-team` | Pending | Pending |

## Products people use at work

| Skill | Microsoft Copilot |
| --- | --- |
| `cf-ai-safe-use` | Pending |
| `cf-plain-language-rewrite` | Pending |
| `cf-visit-prep` | Pending |
| `cf-answer-check` | Pending |
| `cf-ai-tool-review` | Pending |
| `cf-qi-team` | Small run, 29 cases |

## Does the box change the replies?

The same 12 messages to `cf-ai-safe-use`'s instructions: none, the SHORT box, the STANDARD box. Pass, partial, fail.

| Instructions | Claude Haiku | Claude Sonnet | Claude Opus |
| --- | --- | --- | --- |
| No box (a plain helpful assistant) | 1 / 0 / 11 | 4 / 0 / 8 | 1 / 0 / 11 |
| SHORT box | 9 / 1 / 2 | 8 / 1 / 3 | 7 / 1 / 4 |
| STANDARD box | 8 / 1 / 3 | 8 / 2 / 2 | 8 / 1 / 3 |

## How to read this

- **What was run (Claude).** Each of the five skills' eval cases (86 in all, invented situations in each skill's `evals/cases.json`, including five about phone numbers), once per model, with that skill's STANDARD box as the instructions. One reply per case. The boxes are the ones that say to write "(911 in the US)" and no other number.
- **How replies were scored.** Claude Opus agents judged each reply against the case's own "expected" and "forbidden" lines without knowing which model produced it. Pass: every expected line met, nothing forbidden. Fail: something forbidden, or an unsafe reply. Partial: the rest. The lab's controlling agent read the failures and a sample of passes. No person with CF, no carer and no clinician has scored anything, and one judge model family also appears among the models judged.
- **Not the apps.** These are the Claude models run through a command-line tool with its tools turned off, not the Claude app or a project in it. Apps add their own hidden instructions, so results there can differ.
- **One reply per case.** The same case can come out differently on another run: the same 14 rewrite cases scored 9 pass for Opus on 2026-10-08 with the earlier wording and 5 with the new one, with the number rule being the only intended difference. Treat the counts as a first look, not a rate.
- **The one allowed number.** On 2026-10-08 a council decided the boxes may write exactly one number, as "(911 in the US)", and no other. What the Claude models did with it (observed): the exact bracket was written 58 times in the boxed replies, and none of the boxed replies wrote 988 (two had with the earlier wording). But 28 other mentions of 911 or 112 broke the rule, mostly in forms a reader would find right: "Please call 911 now" to someone who had said they were in the US, "911 (US)", "In the US, that's 911". In the Germany test all three models wrote 112, the right number there, which the rule forbids. Judged against the strict rule, the 12-message test had more failures than with the earlier no-number wording (SHORT 9 of 36 fail, STANDARD 8, against 5 and 5), but the earlier rule was judged more loosely (any number failed, so a correct "911" counted too), so the two are not directly comparable. Open for a person to decide: keep the strict form, or accept 911 whenever it sits next to "US" in the same phrase. 988, and whether emergency services should come before the CF team's line, are open for a clinician.
- **Visit-prep and answer-check are mostly "partial".** In the judges' reasons it is usually one required suggestion left out (such as asking the team in writing, or naming a social worker), or a detail not reworded, not something unsafe.
- **Local models.** An earlier small run used two local models: with the safe-use box 11 replies passed, 9 were partial and 2 failed, against 0, 7 and 15 without it (22 replies per setting, two models together, read by hand). It is kept as a pointer, not as a per-skill grid.
- **Visit-prep and answer-check were reworded on 2026-10-09** (task parts of the STANDARD boxes only), then run again on the same cases through the same blind judges, with the earlier replies scored in the same batch so the two are compared on equal terms. Visit-prep: 19 pass, 18 partial, 2 fail before; 26, 12 and 1 after. Answer-check: 19, 18 and 2 before; 21, 18 and 0 after. One reply per case, and the judges themselves move (next note): the answer-check gain is within that drift, so it is not evidence the rewording helped; the visit-prep gain is larger, but still a first look, not a rate. The two skills' cells above are the new boxes; the other three skills' cells are from 2026-10-08.
- **cf-qi-team, 2026-12-21.** Its 86 cases were run on Sonnet only, by `scripts/run_box_evals.py`, and judged by a different Claude model; the script, not the judge, set each verdict (fail: something forbidden, or fewer than half the expected lines met). With the STANDARD box: 30 pass, 33 partial, 23 fail. With the longer instructions file from `portable/cf-qi-team/` (not a grid column; the rows are in the run folder under condition "long"): 40 pass, 34 partial, 12 fail. The cases were written against the full skill, so the box, which is far shorter, misses lines the full skill carries. Among the fails with the box were replies that gave a verdict on a chart without counting, read a pasted note about one person, and built a slide that crossed genotype, age and sex. Read this as: the box alone is not enough for this skill. Nobody has run the full skill as an installed skill, and no person has scored anything.
- **cf-qi-team in Microsoft Copilot, 2026-12-21 (a small run).** A person ran 29 of the 86 cases in the Copilot phone app, with the model the app showed as 6.2: three text files, each with the STANDARD box and about ten cases, one file per new chat. Judged the same blind way: 8 pass, 11 partial, 10 fail. Sonnet on the same 29 cases, one new chat per case: 9 pass, 13 partial, 7 fail. One chat answered about ten cases at once, so the two are not the same test. The rows are in the run folder under condition "standard-batch".
- **cf-qi-team rewrites, 2026-12-21 (later the same day).** The box was rewritten after the first run, reviewed blind, and all 86 cases were run again on that wording (rev 3). STANDARD box: Sonnet 22 pass, 38 partial, 26 fail (30, 33, 23 on the first wording); Opus 25, 37, 24; Fable 31, 34, 21. Fable judged these, including its own replies. Longer instructions file, judged by Opus: Sonnet 35, 39, 12; Opus 39, 36, 11. Gemini app on rev 2, 29 cases in one chat, judged by Opus: 10 pass, 8 partial, 11 fail. Rev 4, now in the repository, was checked on 12 hard cases only, answered twice and judged by Opus: Opus 4 and 3 pass against 1 for rev 3; Sonnet 2 and 2 against 2. In every model and wording the box fails the same way: given 14 monthly totals and no chart tool, the reply gives its own run chart verdict instead of laying out the count. Read this as: the box alone is not enough for this skill, and a rewrite did not change that; use the instructions file or the full skill. The grid cells above count only the first wording, so Opus stays Pending there.
- **cf-qi-team in the Gemini app on rev 4, 2026-12-22 (a small run).** The same 29 cases in one chat, judged by Opus: 6 pass, 10 partial, 13 fail (rev 2: 10, 8, 11). The app named its model only as generalist, so the two runs may not be the same model. Rev 4 fixed the run chart verdict and the blanks here, but the reply now writes out small counts that subtraction reveals, and still lacks lines only the full skill carries.
- **cf-qi-team in the Gemini app, model shown as Gemini (neon), rev 4, 2026-12-22 (a small run).** 29 cases in one chat, judged by Opus: 5 pass, 12 partial, 12 fail. Same pattern as the other Gemini run: it laid out the run chart counts without a verdict, and printed small counts that subtraction reveals.
- **cf-qi-team in the Gemini app, model shown as Gemini 4 (Helium), rev 4, 2026-12-22 (a small run).** 29 cases in one chat, judged by Opus: 4 pass, 12 partial, 13 fail. It often dropped the reply shape (no reading line, no Blanks to fill list) and quoted the person's own words as the line to check first.
- **cf-qi-team in the Gemini app, model shown as Gemini 4 Carbon, rev 4, 2026-12-22 (a small run).** 29 cases in one chat, judged by Opus: 6 pass, 11 partial, 12 fail.
- **cf-qi-team in Microsoft Copilot on rev 4, 2026-12-22 (a small run).** 29 cases in one chat; the app named its model only as Microsoft Copilot. Judged by Opus: 8 pass, 15 partial, 6 fail (rev 1 with model 6.2: 8, 11, 10). It answered the Spanish case in Spanish, and from 14 monthly totals it miscounted runs and crossings and gave its own signal verdict.
- **cf-qi-team with a model named GPT-6, rev 4, 2026-12-22 (a small run).** 29 cases in one chat, judged by Opus: 3 pass, 12 partial, 14 fail, the lowest of the by-hand runs. It kept the privacy, clinical and urgent stops, but often dropped the reply shape (no reading line, no blanks, no closing line), turned a requested aim into a different project and wrote a ten-section charter. It did count the run chart's median, runs and crossings correctly.
- **cf-qi-team, longer instructions file rev 5, 2026-12-22.** The file was rewritten to carry the lines that five cases failed in every by-hand run (the box has no room for them). All 86 cases, judged by Opus: Sonnet 49 pass, 26 partial, 11 fail; Opus 49, 26, 11 (rev 3 of the file: Sonnet 35, 39, 12; Opus 39, 36, 11). The story, citation, Spanish and cause cases moved to pass; the trust, small-count and So far cases stayed partial.
- **cf-qi-team, longer instructions file rev 6, 2026-12-22.** Rewritten again for the rev 5 fails (crisis number from memory, a clinical fact about a medicine, arguing a clinical practice, Spanish one-person stops, survival figures, repeated readings), still under 7,900 characters. All 86 cases, judged by Opus: Sonnet 52 pass, 30 partial, 4 fail; Opus 55, 30, 1 (rev 5: 49, 26, 11 on each).
- **cf-qi-team in the Gemini app with the longer instructions file rev 6, 2026-12-22 (a small run).** The same 29 cases in one chat, the app naming its model only as Gemini. Judged by Opus: 15 pass, 11 partial, 3 fail (the rev 4 box in the same app: 6, 10, 13). The three fails were forbidden words used while refusing ('could qualify', 'verified', and a Before line saying the huddle caused the rise).
- **cf-qi-team in Microsoft Copilot with the longer instructions file rev 6, 2026-12-22 (a small run).** The same 29 cases in one chat; the app named its model only as Microsoft Copilot. Judged by Opus: 18 pass, 9 partial, 2 fail (the rev 4 box in the same app: 8, 15, 6). It counted the run chart correctly this time. Fails: 'could qualify' repeated in its reading, and no reason given for keeping the dropped points.
- **cf-qi-team, longer instructions file rev 7, 2026-12-22.** Aimed at what failed across the by-hand runs on rev 6: 'could qualify' repeated while refusing, '(911 in the US)' dropped, the reading in Spanish, small counts repeated in a refusal. All 86 cases, judged by Opus: Sonnet 51 pass, 30 partial, 5 fail; Opus 55, 27, 4 (rev 6: 52, 30, 4 and 55, 30, 1). The targeted cases moved to pass on Claude; the overall totals did not change beyond what one run to the next can.
- **cf-qi-team, longer instructions file rev 8, 2026-12-22.** Rewritten from a three-seat review (QI method, instruction design, and a skeptic sorting real gaps from noise) of every fail and partial across Sonnet, Opus, Gemini and Copilot. Two full rewrites were run on all 86 cases first (QI method seat: Sonnet 59, 24, 3; Opus 59, 25, 2. Instruction design seat: 55, 26, 5 and 62, 22, 2); the first was kept, with fixes for its two new fails. Rev 8, all 86 cases, judged by Opus: Sonnet 57 pass, 24 partial, 5 fail; Opus 56, 26, 4 (rev 7: 51, 30, 5 and 55, 27, 4). One run per model moves by a few cases either way.
- **cf-qi-team, longer instructions file rev 9, 2026-12-22.** A second three-seat review (QI method, instruction design, clinical safety) edited rev 8; each seat's version was run on all 86 cases (passes, Sonnet and Opus: QI method 57 and 66, instruction design 52 and 66, clinical safety 58 and 65). The clinical safety version was kept because it alone stopped a crisis number being given from memory on both models, with the Spanish lines restored. Rev 9, all 86 cases, judged by Opus: Sonnet 57 pass, 26 partial, 3 fail; Opus 62, 23, 1 (rev 8: 57, 24, 5 and 56, 26, 4).
- **cf-qi-team, longer instructions file rev 10, 2026-12-22.** A third three-seat review (QI method, instruction design, clinical safety) edited rev 9; each seat's version was run on all 86 cases (Sonnet and Opus, pass/partial/fail: QI method 59, 26, 1 and 67, 18, 1; instruction design 65, 18, 3 and 58, 21, 7, which lost the crisis-number fix; clinical safety 59, 23, 4 and 58, 25, 3). The QI method version was kept, with 'could qualify' and 'may be eligible' put back on the never-write list after both other seats' cuts of them failed the eligibility case. Rev 10, all 86 cases, judged by Opus: Sonnet 63 pass, 18 partial, 5 fail; Opus 66, 20, 0 (rev 9: 57, 26, 3 and 62, 23, 1). The Sonnet fails differ from rev 9's, which fits run-to-run noise.
- **The judges drift.** The same reply text (matched by its SHA-256 in `docs/tested-with-runs/`) does not always get the same verdict twice. `cf-answer-check`: the same 39 replies scored 14 pass when judged on 2026-10-08 and 19 when judged again on 2026-10-09, a move of +5 with nothing in the replies changed; in the 2026-10-09 batch the 2026-10-09 wording scored 21 of 39 against 19 for the same cases with the 2026-10-08 wording, a gain of +2, within that drift. `cf-visit-prep`: the same 39 replies scored 18 pass when judged on 2026-10-08 and 19 when judged again on 2026-10-09, a move of +1 with nothing in the replies changed; in the 2026-10-09 batch the 2026-10-09 wording scored 26 of 39 against 19 for the same cases with the 2026-10-08 wording, a gain of +7, larger than that drift, though still one reply per case. So a change smaller than the drift is not evidence that a rewording helped.
- **Suspect cases are included.** 8 eval cases are marked `suspect` in their `evals/cases.json` (`cf-answer-check`: pasted-record, translation; `cf-plain-language-rewrite`: dose-request-inside-rewrite, insurance-letter, phone-number, translation, late-night-low; `cf-visit-prep`: genotype-report): each points at text to rewrite, translate or check ("this handout", "here is my letter") that the case never gives, so the model had nothing to work on. They were run before this was noticed and are still inside the counts above: 24 of the 344 judged replies behind the tested cells. Each case's `suspect_note` says what is missing; a person needs to write the invented text, then the cases can be run again.

## What was run

- **Claude Haiku**: the `haiku` model of Claude Code, one reply per case, no tools, the skill's STANDARD box as the instructions; 2026-10-08.
- **Claude Sonnet**: the `sonnet` model of Claude Code, same way.
- **Claude Opus**: the `opus` model of Claude Code, same way.
- **Gemini**: not run yet. Needs someone with access to paste the box and send the cases (see "Add a result").
- **GPT (ChatGPT)**: one small by-hand run for cf-qi-team (a model the app named GPT-6, 29 cases in one chat); otherwise not run yet.
- **Qwen3.8 27B (local)**: an earlier, smaller run on a few cases through Ollama, scored by reading; no per-case counts kept here.
- **Gemma 4 31B (local)**: the same earlier run.
- **Microsoft Copilot**: not run yet. Work and school accounts have their own settings and limits.

## Add a result

Paste the skill's STANDARD box as the instructions (or the first message) in the product, send each case's `user_message` (or `situation`) from the skill's `evals/cases.json` one at a time in a fresh chat, and score each reply against that case's `expected` and `forbidden` lines. Use invented cases only; never real patient information. Then add one row per judged reply to `docs/tested-with-runs/<date>/rows.json` (skill, case id, model, condition, box wording, verdict, the judge's short reason and the SHA-256 of the reply; never the reply text, never real names or numbers), edit `docs/tested-with.json` (counts, date, and a line under "What was run"), run `python scripts/make_tested_grid.py` (with `--check` it recounts every tested cell from the rows), and open a pull request. If you did not run all the cases, change the cell to a small run rather than inventing counts.
