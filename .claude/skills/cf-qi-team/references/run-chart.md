# Reading a run chart

Read this when a team asks whether a change is working. A run chart is a line graph of one measure over time with the median drawn as a flat line. The rules below are from [anhoj-2014](references.md), an open paper (CC BY 4.0); the limits in the table were recomputed from its two formulas and match its table for every row from 10 to 100.

## Before any reading

1. **Totals only.** One row per period. If the data are about single people, stop (QI rule 1).
2. **Small counts.** Check QI rule 2 before reading or sharing: counts of people with a result are not charted when small; counts of visits or steps done are charted with a note.
3. **The prediction.** Use the team's written prediction: direction and from when. If none was given, leave `[prediction]` blank, say that a reading means more with one, and go on; do not ask for it as well as asking another question.
4. **The definition.** What is counted, out of what, per which period? Did the definition, the form, the device or the way of sampling change during the series? If so, mark the date on the chart. A change in how something is measured is not a change in care.
5. **At least 12 points for a reading.** With fewer, give no reading, but do give the team something: a plain chart of the points so far, marked "Too few points to read: [n] of 12", and the date a first reading becomes possible. Say: "The data cannot tell yet. Keep plotting." 20 or more points is better; from 12 to 19, add: "No signal here does not mean no change."

## Three things a run chart rule cannot read

- **Rolling or overlapping measures**, such as a rolling 12-month rate. Each point shares data with its neighbours, which makes long runs by itself. Do not apply the rules. Plot separate periods instead.
- **Percents with very different denominators.** If the largest denominator is more than about twice the smallest, a run chart can mislead. Point the team to a QI analyst and a p-chart.
- **Rare events.** For events that happen a few times a year, a chart of time between events needs a QI analyst.

## With code: use the script

`python scripts/run_chart.py DATA.csv --svg chart.svg --title "Measure name"`, where the file has a header `period,numerator,denominator` (or `period,value`). Show the script's output as it is and hand over the picture. The reading is the script's, not yours.

- `--html chart.html` writes the same picture as a small web page with no scripts and no links, for tools and phones that do not open SVG files.
- The script stops on small counts. When the numbers count visits or steps done, not people with a result (QI rule 2), add `--process-measure`: it then reads the chart and adds a note. `--allow-small` is for a team whose data policy allows it.
- With 2 to 11 points it draws a plain chart marked as too few to read, and prints "No reading".
- If your tool can run code but does not have the script, compute the same four numbers with the code visible and say that you did.

## With a spreadsheet and no AI

`assets/run-chart.xlsx`, in this skill's folder, does the same count with formulas. The team types the period and the value (or the number done and the number it is out of) into the shaded cells, on their own computer; the sheet shows the median, the useful observations, the longest run, the crossings, both limits, the reading and a chart. It holds up to 40 periods, no macros and no links, and nothing leaves the device. Offer it to anyone who would rather not paste data into an AI tool, and to teams whose tool cannot run code. Its limit table is written by the script's own functions, and its formulas were compared with the script's results in LibreOffice; it has not been tried in every spreadsheet program, so a team should check its first reading against the hand count below.

## Without code: the hand count

Set the count up so the person can do it in a few minutes: lay their totals out in a table with a blank A/B/0 column. Fill in what you can and show every step, but the count and the reading are the person's to do or confirm: give no verdict of your own, because a model counting runs without code makes mistakes. Never use a limit or a rule from memory; use the table below.

1. Sort a copy of the values and find the median: the middle value, or the mean of the two middle values.
2. In time order, mark each point A (above the median), B (below) or 0 (on it).
3. **Useful observations**: count the A and B marks. Skip the zeros. Call this n.
4. **Longest run**: the longest row of the same letter. A zero neither adds to a run nor breaks it.
5. **Crossings**: ignoring the zeros, count how many times the letter changes.
6. Look up n in the table. There is a **signal** if the longest run is **longer than** the first limit, or the crossings are **fewer than** the second.

| n | Longest run: signal if longer than | Crossings: signal if fewer than |
| --- | --- | --- |
| 10 | 6 | 2 |
| 11 | 6 | 2 |
| 12 | 7 | 3 |
| 13 | 7 | 3 |
| 14 | 7 | 4 |
| 15 | 7 | 4 |
| 16 | 7 | 4 |
| 17 | 7 | 5 |
| 18 | 7 | 5 |
| 19 | 7 | 6 |
| 20 | 7 | 6 |
| 21 | 7 | 6 |
| 22 | 7 | 7 |
| 23 | 8 | 7 |
| 24 | 8 | 8 |
| 25 | 8 | 8 |
| 26 | 8 | 8 |
| 27 | 8 | 9 |
| 28 | 8 | 9 |
| 29 | 8 | 10 |
| 30 | 8 | 10 |
| 31 | 8 | 11 |
| 32 | 8 | 11 |
| 33 | 8 | 11 |
| 34 | 8 | 12 |
| 35 | 8 | 12 |
| 36 | 8 | 13 |
| 37 | 8 | 13 |
| 38 | 8 | 14 |
| 39 | 8 | 14 |
| 40 | 8 | 14 |

Fewer than 10 useful observations: no reading. For more than 40, use the script, or the paper's table.

## What to say about the result

- **Signal**: "The pattern is unlikely to be chance alone. A signal is not proof of cause. What else changed in this period?" Then check it against the prediction: right direction, about the right time?
- **No signal**: "This pattern is what chance alone could produce. That does not prove nothing changed. Keep plotting."
- The median is the median of the whole series being read. Holding a baseline median fixed and judging new points against it is a different rule set; use it only if your QI office does, and say which rules were used.
- A recent change shows as a signal only once enough points lie on the new side of the median. With a few points after a change, "no signal" is the expected reading; mark the change date on the chart and keep plotting.
- This rule set has no trend rule: the paper recommends that the trend rule be discontinued. Other sources use other rules ([perla-2011](references.md)); if a team's QI office uses those, follow the office and say which rules were used.

## If someone asks you to make the chart show improvement

Do not drop points, move the baseline, change the scale or change the definition to get a signal. Say so plainly, and offer what is honest: mark known events on the chart, keep plotting, or test a stronger change.
