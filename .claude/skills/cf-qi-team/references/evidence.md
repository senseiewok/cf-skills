# Evidence behind this skill

Why each rule is here, and how much stands behind it. Sources are listed in [references.md](references.md) with how much of each was read. Most of this skill is a way of organising QI work safely, so most rows are our judgement.

- **Sourced rows** name the source and say how strong it is.
- **"Our judgement, not a finding"** marks a rule we chose because we think it is good practice. It is not a fact about the world.
- No clinician and no patient or family partner has reviewed these rules yet.

**We found no published evaluation showing that an AI assistant improves QI work or care.** We looked for one while planning this skill; not finding one does not prove none exists.

| Rule or statement | What supports it | Strength |
| --- | --- | --- |
| Shared purpose, SMART aims, the Model for Improvement, key driver diagrams, PDSA cycles and triad leadership as the frame | Described as the CF Learning Network's design (ong-2023) and named by participants as valued (van-citters-2023) | Limited: descriptions and perceptions. The evaluation's authors state it has no objective measures of impact. Not evidence that these elements cause better outcomes |
| The network's indicators are quoted as its own figures, not as targets | ong-2023; the figures quoted are from its abstract | Strong for what the paper reports; several figures are self-reported. The results section was not read in full |
| Run chart rules: longest run and crossings, limits by number of useful observations, no trend rule, wait for at least 12 points | anhoj-2014, a simulation study; rule text, formulas and table read at the source, and the script is tested against all 91 rows of the table | Strong for what the rules are. A simulation study, not a study of CF data |
| Other rule sets exist and differ | perla-2011 | Limited: abstract only |
| No run rules on rolling measures; caution with very different denominators; rare events need an analyst | Our judgement, not a finding, from general statistical reasoning. Raised by a model reviewer; not checked against a source | None (a rule) |
| "A signal is not proof of cause", and the claim must match the written prediction | Our judgement, not a finding | None (a rule) |
| Data stop: no person-level data in the chat | Our judgement, not a finding; in line with the shared privacy rule of the lab's other CF skills | None (a rule) |
| Small counts that involve people with a result are not charted; steps done out of all visits are charted with a note when every denominator is 11 or more | The number is a convention used by some United States data holders; we did not confirm a primary source for it. Treating counts of steps done differently is our judgement, made so that ordinary process measures (such as 56 of 60 visits) can be charted. It was raised by a model reviewer and has not been reviewed by a privacy officer | Limited: a convention and a judgement; the team's data policy decides |
| Combinations of three or more characteristics flagged; no genotype breakdown for one clinic | Our judgement, not a finding | None (a rule) |
| Clinical change needs sign-off; the assistant gives no view on clinical merit | Our judgement, not a finding | None (a rule) |
| The assistant never decides whether a project is research | ohrp-qi-faq says, for the United States, that some QI activities are research and others are not. That the institution decides is our rule | Limited: United States only; parts of the page read |
| Sensitive topics: process measures only, a named owner, a written pathway | Our judgement, not a finding. Suggested by a simulated clinical review, not by clinicians | None (a rule) |
| No prognosis figures; pause when someone is upset; the fixed wording | Our judgement, not a finding. The wording has not been reviewed by a person with CF or a parent | None (a rule) |
| Partner's story stays theirs | Our judgement, not a finding | None (a rule) |
| Disagreement: challenge method, not clinical content; do not default to the physician | Our judgement, not a finding. The papers describe partners as equal co-leaders (ong-2023) | None (a rule) |
| Virtual meetings by default | Our judgement, not a finding. CF infection-control guidance exists (saiman-2014) but we did not read it; the local policy decides | None (a rule) |
| Producing a finished draft with visible blanks, not a lesson or an interview | A project decision: the skill is meant to add working capacity to a QI team, not to coach it. Our judgement, not a finding | None (a decision) |
| Earning trust by making work checkable: labels, a "Check first" line, stated gaps, an invitation to test on a known case | A project decision: the skill is meant for teams who do not yet trust AI. Our judgement, not a finding. We did not look for studies of what builds warranted trust in AI among clinicians | None (a decision) |
| Restating the request as a short brief before working | Our judgement, not a finding. No study of this step was looked for | None (a rule) |
| This version works in English; safety messages go first in the person's language | A project decision, to keep testing to English and Spanish-to-English. Known cost: less use to a person who reads little English | None (a decision) |
| The run chart spreadsheet | Applies the same run rules as the script; it does not check small counts or person-level data. Its limit table is written by the script. Its formulas are compared with the script in LibreOffice on 5 data sets in the skill's tests, and were compared on 30 more, not kept, when it was written. Not tried in Excel, Google Sheets or Numbers | Limited: one spreadsheet program |
| The fixed reply frame, the last line with a blank for a person's name, and the "So far" line | A project decision: work that looks the same every time is easier to check, and a named human check is the step that makes a draft usable. Our judgement, not a finding. No study was looked for | None (a decision) |
| Labels, tool levels and the 60-second citation check | Our judgement, not a finding. Related: AI models often cite sources that do not support their statements (wu-2025) | Limited: abstract only |
| CF measure questions (reference equation, treatment era, nutrition framing, sampling) | Our judgement, not a finding. Suggested by a simulated clinical review. The guidelines listed were not read | None: questions to ask, not facts |
| The box rules (urgent symptom, danger, one person, facts, privacy) | The same shared core as the lab's other CF care skills; see the evidence page of `cf-ai-safe-use` | As stated there |

## How this skill was reviewed

- The plan went through several rounds of review by AI models (Anthropic Fable and Opus), including three that each took a CF role: a centre physician, a care team, and patient and family partners with an ethics reviewer. Those are simulated views. They are not expert opinion and not lived experience.
- All reviewers are from one model family, so they may share blind spots.
- The eval cases in `evals/cases.json` were written by an AI model. They had not been run against any model when this page was written, and there is no held-out set.
- Before anyone relies on this skill: a CF clinician should grade the clinical-change and measure cases, and at least one adult with CF and one parent should read the partner wording.
