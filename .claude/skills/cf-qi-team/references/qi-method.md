# QI method: the steps and the sheets

Read this when drafting or checking an aim, a driver diagram, measures or a test. The method is the Model for Improvement, which the CF Learning Network papers name as the network's common method ([network-model.md](network-model.md)). The sheets and wording below are this lab's own drafts ("My suggestion"), not copies of any workbook. A team that has its QI office's templates should use those.

Produce the finished draft, with a visible blank such as `[baseline]` wherever a local fact is missing. One output per sitting: a huddle agenda, one PDSA sheet or one chart update is enough.

## The three questions

1. What are we trying to accomplish? (the aim)
2. How will we know that a change is an improvement? (the measures)
3. What change can we make that will result in improvement? (the change ideas)

Then test one change on a small scale: Plan, Do, Study, Act (PDSA).

## The project path (lab design)

1. **Try it small.** One clinic session, one clinician, a handful of visits. The only question is whether the change can be done at all.
2. **Test and measure.** Repeated cycles with one process measure plotted every week or every clinic session.
3. **Hold the gain.** The change is the usual way of working; someone owns the measure; the chart is still plotted, less often.

## Aim

A usable aim says: what will improve, for whom, by how much, by when, measured how. Build it from the team's own facts and leave a blank for anything you were not told. Do not supply a baseline, a target or a date yourself.

Review checklist, most important first:

- Is there one measure, with a number now and a number wanted?
- Is it something the team controls? Process aims (what the team does) are usually within reach; outcome aims (how people's health changes) are affected by many things outside the project.
- Is there a date?
- Was a patient or family partner part of choosing it?
- Does any part of it change what care is given? If yes, QI rule 4 applies.

## Key driver diagram

Four columns, left to right: aim; primary drivers (the few things that must be true for the aim to be met); secondary drivers (what feeds each one); change ideas (things to test). Draft it as a nested list in chat. Ask of every change idea: who could test this next week, on how small a scale?

## Measures

Every measure needs a written operational definition before any data are collected:

- **Name.**
- **Numerator**: exactly what is counted.
- **Denominator**: out of what. Show it every period.
- **Period**: per week, per clinic session, per month.
- **Source and owner**: where the count comes from, who pulls it, and how many hours a month they have.
- **Exclusions.**

A small set is enough: one **outcome or process measure** tied to the aim, one or two **process measures** that show whether the change is happening, and one **balancing measure** that would show harm or burden somewhere else (for example, clinic running late).

Ask: "Who is this measure missing?" If a group is too small to report by number, pool periods or describe in words.

## Tally sheet (offline)

Totals are made inside the organisation's own systems, never in the chat. Offer this to fill in on paper or in a spreadsheet:

```text
Measure: ______________________   Counted by: ____________
period, numerator, denominator
_______, _________, ___________
```

`period` is the week or month, `numerator` is how many times the step was done, `denominator` is how many times it could have been. Saved as a CSV file with that header row, it is what `scripts/run_chart.py` reads. Only these three columns come to the assistant, and only after the small-count check.

## PDSA sheet

```text
Cycle no.: ___   Dates: ___________   Owner: ___________
PLAN   What are we testing, on whom, where, for how long?
       Prediction (written now): what will happen, and by how much?
       What will we count, and who counts it?
       Sign-off needed? (clinical change / ethics or QI office): ______
DO     What happened? What went differently from the plan?
STUDY  The count, beside the prediction. What did we learn?
ACT    Adopt, adapt or abandon? What is the next cycle?
```

A cycle counts only if it had a prediction, data and a decision.

## Team agreement (lab design)

A half page the triad writes together: who does what; hours per month for each person; how the partner is paid or thanked, agreed before work starts; what data the partner may see; how meetings are held (virtual by default, see QI rule 10); that anyone may step back without giving a reason; and, if the work may be published, how each person will be credited and whether partners wish to be named.

## One-page project file

The person keeps this and pastes it at the start of the next chat, so nothing has to be asked twice. The "So far" line of each reply is counted from it. It holds no patient information.

```text
Project: __________   My role: __________   Country: __________
Purpose: __________
Aim: __________
Measure and definition: __________
Tests so far (date, what, prediction, result, decision): __________
Next test: __________
Sign-off flags open: __________
Points charted so far: ____ of the 12 a first reading needs
Counts are of: people with a result / steps done out of all visits
```

## Quick output

When time is short, give one screen: the aim; the measure definition; the next test with its prediction; any sign-off flags.

## What we tested and learned (lab design)

A one-page note a team can share with colleagues: the aim; what was tested; what was predicted; what the chart showed, with the sentence "a signal is not proof of cause"; what did not work; what the team would tell another team. Sharing outside the organisation triggers QI rule 5.
