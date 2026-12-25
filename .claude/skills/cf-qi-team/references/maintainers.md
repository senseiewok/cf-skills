# Notes for maintainers

Not part of the uploaded skill: `scripts/make_portable.py` leaves this file out of the zips. An assistant using the skill does not need it.

## What is generated, and from what

| File | Built by | From |
| --- | --- | --- |
| The box rules in `SKILL.md` (between the two markers) and the boxes in `references/paste-ready.md` | `python scripts/make_paste_ready.py`, at the repository root | `shared/paste-core/` and `references/paste-parts.md` |
| `assets/run-chart.xlsx` | `python scripts/make_run_chart_sheet.py`, in this folder | the limits in `scripts/run_chart.py` |
| `portable/cf-qi-team/` at the repository root: two zips, the instructions file, the one-file reference | `python scripts/make_portable.py`, at the repository root | this folder, and the "LONG task" part of `references/paste-parts.md` |

Each script has a `--check` mode that fails when its output is out of date. Order after an edit: the sheet, then the boxes, then the portable files.

## Limits to keep

- SHORT box 1,200 characters, STANDARD box 3,300, instructions file 7,900. When a box size changes, the size line in `docs/paste-ready.md` changes too.
- `SKILL.md` under 20,000 characters and 500 lines (the strictest host we read about).
- No link from this folder to a file outside it, except from `paste-ready.md` and this page; the zip builder rewrites those.
- A sentence the assistant must say word for word lives in `SKILL.md` and in the "LONG task" part; `tests/test_make_portable.py` at the repository root compares them.

## Tests

Run `python -m pytest -q tests` in this folder. `tests/test_run_chart_sheet.py` works the spreadsheet's formulas out in LibreOffice and compares them with the script; it is skipped where LibreOffice is not installed, as in this repository's CI. The test holds 5 data sets and 3 bad-entry cases. On 2026-12-21 the formulas also matched the script on 30 generated data sets in LibreOffice; those sets were not kept. The sheet has not been opened in Excel, Google Sheets or Numbers, and it does not check small counts.

## Known gaps

- No clinician and no patient or family partner has reviewed the skill.
- The eval cases have not been run for the tested-with grid, and no upload has been tried in a chat app.
- In LibreOffice the chart draws unused rows as zero; the sheet says how to clear them. Excel and Google Sheets are expected to leave a gap, not checked.
