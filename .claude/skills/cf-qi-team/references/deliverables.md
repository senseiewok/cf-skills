# Work products

Read this when a team asks for something to be made. Each entry says what to hand over, what it must contain and which rule flags to put on it. The layouts are this lab's own drafts ("My suggestion"); a team with its QI office's templates should have those filled in instead.

For every product: use only the team's facts, leave a visible blank such as `[baseline]` for anything missing, list the blanks at the end, and add no clinical fact, number or source of your own.

## Starting a project

**Project charter (one page).** Purpose in one sentence; the aim; the measure set with definitions; who is on the team and in which role, including the patient or family partner; the first test; hours per month; sign-off flags. Sheets: [qi-method.md](qi-method.md).

**Aim statement.** What will improve, for whom, from what to what, by when, measured how. Blanks for baseline, target and date if not given.

**Key driver diagram.** A nested list, plus the same diagram as Mermaid text when the person's tool can show it:

```text
flowchart LR
  A["Aim: [aim]"] --> P1["Primary driver: [..]"]
  P1 --> S1["Secondary driver: [..]"]
  S1 --> C1["Change idea: [..]"]
```

Put "Needs sign-off by the CF clinical lead." beside any change idea that QI rule 4 covers.

**Measure set.** One measure tied to the aim, one or two process measures, one balancing measure. For each: name, numerator, denominator, period, source, owner, exclusions.

**Team agreement.** See [qi-method.md](qi-method.md) and [partners.md](partners.md).

## Running tests

**PDSA sheet, filled in.** Fill Plan from what the team said; write the prediction line as a sentence with a blank number if they gave none; leave Do, Study and Act empty for the team.

**Data collection plan and tally sheet.** Who counts what, when, where it is written down, and the `period, numerator, denominator` sheet. Data stay in the organisation's systems; only totals come back.

**Run chart and reading.** From totals only. With scripts: the picture from `scripts/run_chart.py --svg` and the script's reading, unchanged. Without scripts: the totals laid out for a hand count ([run-chart.md](run-chart.md)) and no verdict.

**Test log.** A running table: cycle, dates, what was tested, prediction, result, decision. It goes in the one-page project file.

## Meetings

**Huddle or meeting agenda.** Time-boxed items, each with an owner and the decision needed. Put the chart first and the next test last. Virtual by default (QI rule 10).

**Decisions and actions from notes.** From the team's own rough notes: decisions made; actions with owner and due date; open questions; sign-off flags. Remove any name of a patient or family and any detail about one person before writing anything, and say that you did. Keep staff as roles unless the person asks for names.

## Reporting and sharing

**Monthly progress report (half a page).** Aim; this month's totals and the script's chart reading, or "no reading yet" with fewer than 12 points or no script; tests run, with predictions and decisions; what did not work; next month's test; help needed.

**What we tested and learned (one page).** For colleagues or another team. Includes the sentence "A signal is not proof of cause" and what else changed in the period.

**Poster or abstract outline.** Headings only, filled from the team's facts: problem, aim, what was changed, measures, what the chart showed, what was learned, limits. Before any text is written, QI rule 5 applies: "Ask your ethics committee or QI office." SQUIRE 2.0 is the reporting guideline for QI work ([references.md](references.md)); point the team to it and to the meeting's or journal's own instructions. Do not write the results as cause and effect.

**Plain-language version.** Of any product above, for partners and families: short sentences, each QI word explained once ([partners.md](partners.md)).

## Sources

**Source list for a topic.** What the tool level allows ([grounding.md](grounding.md)): with scripts or web search, a short list with what was checked and what was read; with chat only, the search terms to use, the 60-second check, and [SOURCE NEEDED] where a citation belongs.

## Using AI well

Only when asked, or as the one optional "AI tip:" line.

- Keep the one-page project file and paste it at the start of each new chat.
- Say your role, what you already have and the output you want.
- Ask for one product at a time.
- Read every draft before it goes to the team: the assistant can be wrong, and it does not know your clinic.
- Never paste information about single people. Use the AI tool your organisation approves.
