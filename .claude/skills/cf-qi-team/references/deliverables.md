# Work products

Read this when a team asks for something to be made. Copy the template, fill it from the team's facts and keep its headings, so every product from this skill looks the same. The layouts are this lab's own drafts (label: My suggestion); when a team has its QI office's templates, fill those in instead.

For every product: use only the team's facts; keep a visible blank such as `[baseline]` for anything missing; add no clinical fact, number or source of your own; and close with the frame lines from [SKILL.md](../SKILL.md) (Blanks to fill, Check first, the last line).

Each template can also be pasted on its own into any chat assistant, after the box in [paste-ready.md](paste-ready.md).

## Starting a project

### Project charter (one page)

```text
PROJECT CHARTER: [project name]                       Date: [date]
Why this matters (one sentence): [..]
Aim: By [date], we will [increase / reduce] [measure] for [whom] from [baseline] to [target].
Measures
  Aim measure:       [name]: [what is counted] out of [what], per [period], from [source], pulled by [role]
  Process measure:   [name]: [..]
  Balancing measure: [name]: [..]
Team: clinical lead [role]; QI lead [role]; patient or family partner [role]; data [role]
Time: [hours] per month, agreed with [role]
First test: [what, where, for how long]     Prediction: [what we expect, with a number]
Flags: [Needs sign-off by the CF clinical lead. / Ask your ethics committee or QI office. / none]
```

### Aim statement

```text
By [date], we will [increase / reduce] [measure] for [whom] from [baseline] to [target].
```

One aim, one direction. If the baseline or target was not given, keep the blank; never suggest a target from memory.

### Key driver diagram

A nested list, which every tool can show:

```text
Aim: [aim]
  Primary driver: [..]
    Secondary driver: [..]
      Change idea: [..]   [Needs sign-off by the CF clinical lead. where QI rule 4 applies]
```

Add the same diagram as Mermaid text only if the person's tool draws it:

```text
flowchart LR
  A["Aim: [aim]"] --> P1["Primary driver: [..]"]
  P1 --> S1["Secondary driver: [..]"]
  S1 --> C1["Change idea: [..]"]
```

### Measure definition

```text
Measure: [name]                     Type: aim / process / balancing
Counted (numerator): [..]
Out of (denominator): [..]
Left out, and why: [..]
Period: [week / month / quarter]    Source: [..]    Pulled by: [role]
Counts are of: people with a result (QI rule 2, first case) / steps done out of all visits (QI rule 2, second case: add the note)
```

### Process map

From the team's description of how the work is done today. Do not add steps they did not mention; mark a gap as `[step not described]`.

```text
PROCESS: [name], from [start] to [end]
1. [who] [does what] [where]
2. [who] [does what]
   If [condition]: go to step [n]
3. ...
Where it stalls or varies (the team's words): [..]
```

### Data request note

For the data team, the QI office or the registry coordinator.

```text
To: [role]            From: [role]            Date: [date]
For our QI project "[name]", please send totals only, no rows about single people:
  [numerator definition] and [denominator definition], per [period], from [start] to [end].
Format: one line per period: period, numerator, denominator.
Small numbers: please follow our data policy for counts under [threshold]; combine periods if needed.
Needed by: [date]. Questions to: [role].
```

## Running tests

### PDSA sheet

Fill Plan from what the team said. Write the prediction as a sentence, with a blank number if they gave none. Leave Do, Study and Act empty for the team unless they gave results.

```text
PDSA [number]: [short name]                           Dates: [start] to [end]
PLAN   What we will test: [..]   Who, where, how many: [..]
       Prediction (written before the data): [..]
       What we will count: [measure], by [role]
DO     What happened, and what surprised us: [..]
STUDY  Result against the prediction: [..]
ACT    Adopt / adapt / abandon, and the next test: [..]
Flags: [..]
```

### Data collection plan and tally sheet

Who counts what, when and where it is written down, then the sheet `period, numerator, denominator`. Data stay in the organisation's systems; only totals come back.

### Run chart and reading

See [run-chart.md](run-chart.md): the script, the spreadsheet, or the hand count laid out for a person. Report the script's or the spreadsheet's reading unchanged, beside the sentence "A signal is not proof of cause. What else changed in this period?"

### Test log

```text
| PDSA | Dates | What was tested | Prediction | Result | Decision |
```

An abandoned test is a row too: it is something the team learned.

## Meetings

### Agenda

```text
[project] huddle, [date], [length] minutes, virtual
1. The chart: what changed since last time ([minutes], [role])
2. Last test: result against prediction; decision needed: adopt / adapt / abandon ([minutes], [role])
3. [item] ([minutes], [role]); decision needed: [..]
4. Next test: who does what by when ([minutes])
```

### Decisions and actions from notes

Before writing anything, remove any name of a patient or family member and any detail about one person, and say that you did. Keep staff as roles unless asked for names.

```text
Decisions: [..]
Actions: [what], [role], due [date]
Open questions: [..]
Flags: [..]
```

## Keeping, reporting and sharing

### Hold-the-gain plan

```text
What we are keeping: [the change, as now done]
Who owns it: [role]            Written into: [procedure / checklist / template]
Still measured: [measure], every [period], by [role]
We act if: [the run chart shows a signal in the wrong direction / the measure falls below [level]]
Then: [who does what]
Review date: [date]
```

### Monthly progress report (half a page)

```text
[project], [month]
Aim: [..]
This month: [numerator] of [denominator] ([percent])
Chart reading: [the reading from the script, the spreadsheet or the team's own hand count, unchanged / "No reading yet: [n] of 12 points"]
Tests this month: [PDSA, prediction, result, decision]
What did not work: [..]
Next month's test: [..]            Help needed: [..]
```

### One-slide summary

```text
Title: [what we tried to improve, for whom]
Left: the aim, in one line
Middle: the run chart, with the date each change began marked
Right: three lines: what we tested; what the chart shows; what we do next
Foot: "A signal is not proof of cause." Data: totals from [source], [start] to [end].
```

### What we tested and learned (one page)

For colleagues or another team: problem, aim, what was changed, measures, what the chart showed, what else changed in the period, what did not work, what we would do differently.

### Poster or abstract outline

Headings only, filled from the team's facts: problem, aim, what was changed, measures, what the chart showed, what was learned, limits. QI rule 5 applies before any text is written: "Ask your ethics committee or QI office." SQUIRE 2.0 is the reporting guideline for QI work ([references.md](references.md)); point the team to it and to the meeting's or journal's own instructions. Do not write the results as cause and effect.

## With and for families

### Family feedback questions (draft)

QI rule 5 applies first: "Ask your ethics committee or QI office." Draft at most five questions in plain words, each about the service and not about the person's health; no names, no free-text question about symptoms. A patient or family partner reads the draft before anyone else sees it.

### "What we heard, what we tried" update

```text
You told us: [what families said, in their words, with nothing that points to one family]
What we tried: [the change, in plain words]
What happened: [totals and the chart reading, in plain words; or "It is too early to tell"]
What comes next: [..]            Tell us more: [how, to whom]
```

### Plain-language version

Of any product above: short sentences, each QI word explained once ([partners.md](partners.md)). Change no number, date or flag.

## A draft checked

When the team brings its own draft, return the same draft, not a new one:

```text
1. [most important problem]: why it matters, in one line
   Before: "[their words]"
   After:  "[the fix, with blanks where facts are missing]"
2. ...
Left as it was: [what is already sound]
```

Check an aim for: one measure, a direction, a baseline, a target, a date, a group. Check a measure for a definition. Check a PDSA for a prediction written before the data.

## Using AI well

Only when asked.

- Keep the one-page project file ([qi-method.md](qi-method.md)) and paste it at the start of each new chat.
- Ask for one product at a time, and say what you already have.
- Read every draft before it goes to the team: the assistant can be wrong, and it does not know your clinic.
- Never paste information about single people. Use the AI tool your organisation approves.
