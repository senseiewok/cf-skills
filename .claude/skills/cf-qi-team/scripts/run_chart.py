#!/usr/bin/env python3
"""Read a run chart of aggregate quality improvement data and say whether it shows non-random variation.

Usage:
    python scripts/run_chart.py DATA.csv [--json] [--svg CHART.svg] [--title TEXT] [--min-count 11] [--allow-small]
        [--process-measure] [--html CHART.html]
    python scripts/run_chart.py --values 12,15,11,...  [--json] [--svg CHART.svg]

DATA.csv has a header row and one row per time period, in time order. Two shapes are read:

    period,value                      one number per period (a count, a rate, a percent)
    period,numerator,denominator      the value is numerator / denominator, as a percent

Rules, from Anhoej and Olesen, "Run charts revisited", PLoS One 2014, doi:10.1371/journal.pone.0113825 (CC BY 4.0):

- useful observations are the points that are not on the median; n is their number;
- the longest run is the longest row of consecutive points on one side of the median; a point on the median
  neither adds to a run nor breaks it;
- a crossing is counted each time two useful observations in a row lie on different sides of the median;
- non-random variation is signalled when the longest run is longer than round(log2(n) + 3), or the number of
  crossings is lower than the lower 5th percentile of a binomial(n - 1, 0.5) distribution.

The paper tabulates the limits for n = 10 to 100; tests/test_run_chart.py checks this script against every row.
The trend rule is not used: the paper recommends that it be discontinued.

What this script refuses to do:

- it gives no reading with fewer than 12 data points or fewer than 10 useful observations (the paper says to add
  the median "after at least 12, preferably 20 or more, data points", and its table starts at n = 10);
- it stops when the file looks like one row per person (a header such as name, mrn, dob, patient) instead of
  totals per period, and prints none of the file's content;
- it stops when a numerator, a denominator, the gap between them, or a value in a column named count or n is from
  1 to 10, because a small count of people with a characteristic or a result can point to one person. Two ways on:
  --process-measure, when the numbers count visits or steps done (for example 56 of 60 visits had an agenda), which
  reads them with a note; and --allow-small, when the organisation's data lead has agreed. 11 is a convention used in the United States; --min-count sets another floor.

A signal means the pattern is unlikely to be chance alone. It does not say what caused it, and it is not proof that a
change worked. No signal does not prove that nothing changed.

Exit codes: 0 a reading was given; 1 no reading (too few points, refused, or the file is not in the expected shape);
2 a usage error, or the file could not be opened.
With --svg CHART.svg it also draws the run chart (the points, the median line and the reading) as an SVG picture the
team can open in a browser or drop into a slide. With too few points for a reading it still draws the plain line,
marked "too few points to read", so a team can see its data from the first months. It draws nothing when the data
were refused. The picture holds the
totals that were read, the script's notes, the title you give, and period labels only when they look like a date or
a period number (anything else is shown as 1, 2, 3...). It is not written over an existing file unless --force is
given.

Standard library only. No network. It reads the one file named and writes nothing, except the picture asked for
with --svg and the web page asked for with --html (the same picture in a page with no scripts and no links, for tools
and phones that do not open SVG files).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path
from statistics import median
from xml.sax.saxutils import escape

MIN_POINTS = 12
MIN_USEFUL = 10
MAX_USEFUL_TABULATED = 100
DEFAULT_MIN_COUNT = 11

# Header words that suggest one row per person, not totals per period.
# Found anywhere in a header, so "PatientID", "firstname" and "dateofbirth" are caught too.
PERSON_PARTS = ("name", "mrn", "patient", "person", "subject", "participant", "dob", "birth", "genotype", "mutation",
                "variant", "address", "postcode", "postal", "phone", "email", "ssn", "nhs", "hospital", "gender",
                "ethnic", "race")
# Matched only as a whole word of a header, because they sit inside harmless words.
PERSON_WORDS = {"id", "ids", "age", "ages", "sex", "zip", "first", "last", "record", "records", "initials"}
NOT_AN_ID = {"period", "mid", "paid", "valid", "covid"}
COUNT_NAMES = {"count", "n"}
VALUE_NAMES = {"value", "count", "rate", "percent", "pct", "n", "measure"}
NUM_NAMES = {"numerator", "num", "events", "yes", "met"}
DEN_NAMES = {"denominator", "den", "denom", "total", "eligible", "visits"}


def looks_like_person_header(header: str) -> bool:
    """True when a column name suggests one row per person."""
    low = header.lower()
    if any(part in low for part in PERSON_PARTS):
        return True
    words = [w for w in re.split(r"[^a-z]+", low) if w]
    return any(w in PERSON_WORDS or (w.endswith("id") and w not in NOT_AN_ID) for w in words)


class Refusal(Exception):
    """The data must not be read, or cannot be read yet. The message says why, without echoing the data."""


class TooFew(Refusal):
    """The data are fine to plot, but there are too few points for the rules. A plain picture may still be drawn."""


def longest_run_limit(n: int) -> int:
    """Upper prediction limit for the longest run: round(log2(n) + 3), halves rounded up as in the paper's table."""
    return int(math.floor(math.log2(n) + 3 + 0.5))


def crossings_limit(n: int) -> int:
    """Lower prediction limit for crossings: the smallest k with P(X <= k) >= 0.05 for X ~ Binomial(n - 1, 0.5)."""
    trials = n - 1
    total = 2 ** trials
    cumulative = 0
    for k in range(trials + 1):
        cumulative += math.comb(trials, k)
        if cumulative * 20 >= total:  # cumulative / total >= 0.05, in whole numbers
            return k
    return trials


def analyse(values: list) -> dict:
    """Return the run chart reading for a list of numbers in time order. Raises Refusal when there are too few."""
    points = len(values)
    if points < MIN_POINTS:
        raise TooFew(f"{points} data points. A run chart needs at least {MIN_POINTS} before the median means much; "
                      "20 or more is better. Keep plotting. The data cannot tell yet.")
    centre = median(values)
    sides = [1 if v > centre else -1 if v < centre else 0 for v in values]
    useful = [s for s in sides if s != 0]
    n = len(useful)
    if n < MIN_USEFUL:
        raise TooFew(f"Only {n} of {points} points are off the median. The rules need at least {MIN_USEFUL} such "
                      "points. Keep plotting, or use a measure with more spread. The data cannot tell yet.")
    longest = run = 0
    last = 0
    crossings = 0
    for s in useful:
        if s == last:
            run += 1
        else:
            if last != 0:
                crossings += 1
            run = 1
            last = s
        longest = max(longest, run)
    run_limit = longest_run_limit(n)
    cross_limit = crossings_limit(n)
    long_run = longest > run_limit
    few_crossings = crossings < cross_limit
    return {
        "points": points,
        "median": centre,
        "useful_observations": n,
        "longest_run": longest,
        "longest_run_limit": run_limit,
        "crossings": crossings,
        "crossings_limit": cross_limit,
        "signal_long_run": long_run,
        "signal_few_crossings": few_crossings,
        "signal": long_run or few_crossings,
        "beyond_published_table": n > MAX_USEFUL_TABULATED,
    }


def _number(text: str, where: str, whole: bool = False) -> float:
    cleaned = text.strip()
    if "," in cleaned:
        raise Refusal(f"{where}: has a comma. Write 1250 or 7.5, with no thousands comma and a point for decimals.")
    if whole and not cleaned.isdigit():
        raise Refusal(f"{where}: a numerator or denominator must be a whole number, with no percent sign.")
    cleaned = cleaned.rstrip("%")
    try:
        value = float(cleaned)
    except ValueError:
        raise Refusal(f"{where}: not a number. Each row needs a period and numbers only.") from None
    if math.isnan(value) or math.isinf(value):
        raise Refusal(f"{where}: not a finite number.")
    return value


def read_csv(path: str, min_count: int = DEFAULT_MIN_COUNT, allow_small: bool = False,
             process_measure: bool = False) -> dict:
    """Read DATA.csv. Returns {'values': [...], 'warnings': [...], 'shape': 'value' | 'proportion'}."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = [r for r in csv.reader(handle) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise Refusal("The file needs a header row and at least one row of totals.")
    header = [h.strip().lower() for h in rows[0]]
    body = rows[1:]
    if any(looks_like_person_header(h) for h in header):
        raise Refusal("This file looks like one row per person, not totals per period. I have not read or repeated it. "
                      "Make a tally first: one row per month or week, with a numerator and a denominator. "
                      "Keep the person-level file inside your organisation's own systems.")
    if len(header) == 2 and header[1] in VALUE_NAMES:
        shape = "value"
    elif len(header) == 3 and header[1] in NUM_NAMES and header[2] in DEN_NAMES:
        shape = "proportion"
    else:
        raise Refusal("Unknown columns. Use 'period,value' or 'period,numerator,denominator' as the header row.")
    values, warnings, denominators, small, small_den = [], [], [], 0, 0
    for index, row in enumerate(body, start=2):
        if len(row) != len(header):
            raise Refusal(f"Row {index}: expected {len(header)} columns.")
        if shape == "value":
            value = _number(row[1], f"Row {index}")
            if header[1] in COUNT_NAMES and 0 < value < min_count:
                small += 1
            values.append(value)
            continue
        num = _number(row[1], f"Row {index} numerator", whole=True)
        den = _number(row[2], f"Row {index} denominator", whole=True)
        if den <= 0 or num < 0 or num > den:
            raise Refusal(f"Row {index}: the numerator must be from 0 to the denominator, and the denominator above 0.")
        if 0 < num < min_count or den < min_count or 0 < den - num < min_count:
            small += 1
        if den < min_count:
            small_den += 1
        denominators.append(den)
        values.append(100.0 * num / den)
    if small_den and process_measure and not allow_small:
        raise Refusal(f"{small_den} period(s) have a denominator under {min_count}. --process-measure does not cover "
                      "that: so few visits or people in a period can point to one person whatever is counted. Pool "
                      "periods (for example quarters), or ask your data or privacy lead what your organisation allows.")
    if small and process_measure:
        warnings.append("Check your data policy before sharing outside the team: "
                        f"{small} period(s) have small counts, read as counts of visits or steps done.")
    elif small and not allow_small:
        raise Refusal(f"{small} period(s) have a count from 1 to {min_count - 1}, or a gap that small between numerator and "
                      "denominator. A small count of people with a characteristic or a result can point to one person. "
                      "Pool periods (for example quarters), or ask your data or privacy lead what your organisation "
                      "allows. Only if a person on the team confirms that the numbers count visits or steps done out of "
                      "all visits, and not people with a result, may --process-measure be used.")
    elif small:
        warnings.append(f"{small} period(s) have small counts. You chose to read them; do not share them outside the team "
                        "without your organisation's approval.")
    if denominators and max(denominators) > 2 * min(denominators):
        warnings.append("The denominators differ a lot between periods (the largest is more than twice the smallest). "
                        "A run chart of percents can mislead here. Ask a QI analyst about a p-chart.")
    if shape == "value" and header[1] not in COUNT_NAMES:
        warnings.append("Only one number per period was given, so small counts could not be checked. If these are "
                        "percents, check the counts behind them yourself.")
    return {"values": values, "warnings": warnings, "shape": shape, "periods": [row[0].strip() for row in body],
            "unit": "percent" if shape == "proportion" else header[1]}


def render(result: dict, warnings: list) -> str:
    lines = [
        "Run chart reading (Anhoej and Olesen 2014 rules; computed by run_chart.py)",
        f"- Data points: {result['points']}; median: {result['median']:g}; "
        f"useful observations (not on the median): {result['useful_observations']}",
        f"- Longest run: {result['longest_run']} (signal if longer than {result['longest_run_limit']})",
        f"- Crossings: {result['crossings']} (signal if fewer than {result['crossings_limit']})",
    ]
    if result["signal"]:
        which = [w for w, on in (("an unusually long run", result["signal_long_run"]),
                                 ("unusually few crossings", result["signal_few_crossings"])) if on]
        lines.append("- Reading: SIGNAL of non-random variation (" + " and ".join(which) + ").")
        lines.append("  A signal is not proof of cause. List what else changed in this period before saying why.")
    else:
        lines.append("- Reading: NO SIGNAL. The pattern is what chance alone could produce.")
        lines.append("  This does not prove that nothing changed. Keep plotting.")
    if result["points"] < 20:
        lines.append("- Fewer than 20 points: treat the median as provisional.")
    if result["beyond_published_table"]:
        lines.append("- More than 100 useful observations: the limits come from the paper's formulas, beyond its table.")
    lines.extend(f"- Note: {w}" for w in warnings)
    return "\n".join(lines)


PERIOD_LABEL = re.compile(r"^(?:[A-Za-z]{1,9}[ .-]?)?\d{1,4}(?:[-/ .]\d{1,4}){0,2}$|^\d{1,4}[-/ ][A-Za-z]{3,9}$")


def _clean(text: str, limit: int = 60) -> str:
    """One short, printable, XML-safe line."""
    flat = " ".join("".join(ch if ch.isprintable() else " " for ch in str(text)).split())
    return escape(flat[:limit])


def svg(values: list, result: dict, periods=None, title: str = "", unit: str = "", notes=(), why: str = "") -> str:
    """Return the run chart as an SVG document: the series, the median line, the reading and the script's notes."""
    notes = list(notes)
    if result is None:
        notes.insert(0, why or f"Too few points to read: {len(values)} of {MIN_POINTS}.")
    elif result["points"] < 20:
        notes.insert(0, "Fewer than 20 points: treat the median as provisional.")
    if not math.isfinite(max(values) - min(values)):
        raise Refusal("The values are too far apart to draw.")
    width, left, right, top, bottom = 760, 64, 24, 56, 76 + 16 * len(notes)
    height = 420 + 16 * len(notes)
    plot_w, plot_h = width - left - right, height - top - bottom
    low, high = min(values), max(values)
    if high == low:
        low, high = low - 1, high + 1
    pad = (high - low) * 0.08
    low, high = low - pad, high + pad
    step = plot_w / max(1, len(values) - 1)

    def x(i):
        return left + i * step

    def y(v):
        return top + plot_h * (1 - (v - low) / (high - low))

    centre = median(values)
    if result is None:
        reading = "No reading yet. Keep plotting."
        counts = f"{len(values)} points; no median line is drawn until a reading is possible"
    else:
        reading = ("Signal of non-random variation. A signal is not proof of cause." if result["signal"]
                   else "No signal. This does not prove that nothing changed.")
        counts = (f"{result['points']} points, median {centre:.4g}; longest run {result['longest_run']} "
                  f"(limit {result['longest_run_limit']}); crossings {result['crossings']} "
                  f"(limit {result['crossings_limit']})")
    font = 'font-family="Helvetica, Arial, sans-serif"'
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="Run chart. {_clean(counts, 200)}. {_clean(reading, 120)}">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{left}" y="26" {font} font-size="17" fill="#1a1a1a">{_clean(title or "Run chart", 80)}</text>',
        f'<text x="{left}" y="44" {font} font-size="12" fill="#555555">{_clean(unit, 40)}</text>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#888888"/>',
        f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#888888"/>',
    ]
    for value in ((min(values), max(values)) if result is None else (min(values), centre, max(values))):
        out.append(f'<text x="{left - 8}" y="{y(value) + 4:.1f}" {font} font-size="11" fill="#555555" '
                   f'text-anchor="end">{value:.4g}</text>')
    if result is not None:
        out.append(f'<line x1="{left}" y1="{y(centre):.1f}" x2="{left + plot_w}" y2="{y(centre):.1f}" stroke="#b3541e" '
                   f'stroke-width="1.5" stroke-dasharray="6 4"/>')
        out.append(f'<text x="{left + plot_w}" y="{y(centre) - 6:.1f}" {font} font-size="11" fill="#b3541e" '
                   f'text-anchor="end">median {centre:.4g}</text>')
    points = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(values))
    out.append(f'<polyline points="{points}" fill="none" stroke="#1f4e79" stroke-width="2"/>')
    for i, v in enumerate(values):
        out.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3.5" fill="#1f4e79"/>')
    labels = [str(i + 1) for i in range(len(values))]
    if periods and len(periods) == len(values) and all(PERIOD_LABEL.match(p.strip()) for p in periods):
        labels = periods
    longest_label = max(len(str(label)) for label in labels)
    every = max(1, math.ceil(len(values) * (longest_label * 6 + 10) / plot_w))    # leave room so labels do not overlap
    for i, label in enumerate(labels):
        if i % every == 0:
            out.append(f'<text x="{x(i):.1f}" y="{top + plot_h + 16}" {font} font-size="10" fill="#555555" '
                       f'text-anchor="middle">{_clean(label, 10)}</text>')
    base = top + plot_h + 46
    out.append(f'<text x="{left}" y="{base}" {font} font-size="12" fill="#1a1a1a">{_clean(counts, 200)}</text>')
    out.append(f'<text x="{left}" y="{base + 18}" {font} font-size="12" fill="#1a1a1a">{_clean(reading, 120)} '
               f'Rules: Anhoej and Olesen 2014.</text>')
    for k, note in enumerate(notes):
        out.append(f'<text x="{left}" y="{base + 36 + 16 * k}" {font} font-size="11" fill="#8a3b12">'
                   f'Note: {_clean(note, 118)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def html_page(picture: str, title: str = "") -> str:
    """Wrap the picture in a small web page: no scripts, no links, nothing fetched. For tools that cannot show an SVG file."""
    name = _clean(title, 80) or "Run chart"
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<title>{name}</title>\n<style>body{{margin:12px;background:#ffffff}}svg{{max-width:100%;height:auto}}</style>\n"
            f"</head>\n<body>\n{picture}\n</body>\n</html>\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Read a run chart of aggregate QI data. No network; writes nothing.")
    parser.add_argument("csv", nargs="?", help="CSV with header 'period,value' or 'period,numerator,denominator'")
    parser.add_argument("--values", help="comma-separated numbers in time order, instead of a file")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--min-count", type=int, default=DEFAULT_MIN_COUNT,
                        help="counts from 1 to this minus 1 are treated as small (default 11)")
    parser.add_argument("--allow-small", action="store_true", help="read periods with small counts, with a warning")
    parser.add_argument("--process-measure", action="store_true",
                        help="the numbers count visits or steps done, not people with a result: small counts get a note")
    parser.add_argument("--svg", metavar="CHART.svg", help="also draw the chart to this new file")
    parser.add_argument("--html", metavar="CHART.html",
                        help="also write the chart as a web page that any browser or phone opens (no scripts, no links)")
    parser.add_argument("--title", default="", help="title for the picture, for example the measure's name")
    parser.add_argument("--force", action="store_true", help="let --svg or --html replace an existing file")
    args = parser.parse_args(argv)
    if bool(args.csv) == bool(args.values):
        parser.print_usage(sys.stderr)
        print("Give a CSV file or --values, not both.", file=sys.stderr)
        return 2
    if args.min_count < 1:
        print("--min-count must be 1 or more.", file=sys.stderr)
        return 2
    if args.svg and not args.svg.lower().endswith(".svg"):
        print("--svg needs a file name that ends in .svg", file=sys.stderr)
        return 2
    if args.html and not args.html.lower().endswith((".html", ".htm")):
        print("--html needs a file name that ends in .html", file=sys.stderr)
        return 2
    for flag, name in (("--svg", args.svg), ("--html", args.html)):
        if name and Path(name).exists() and not args.force:
            print(f"The {flag} file already exists. Choose another name, or add --force.", file=sys.stderr)
            return 2
    warnings: list = []
    periods, unit = None, ""
    try:
        if args.values:
            values = [_number(v, "--values") for v in args.values.split(",") if v.strip()]
            warnings.append("Numbers were typed in, so small counts could not be checked.")
        else:
            try:
                data = read_csv(args.csv, args.min_count, args.allow_small, args.process_measure)
            except (OSError, UnicodeDecodeError, csv.Error) as error:
                print(f"Could not read the file: {type(error).__name__}", file=sys.stderr)
                return 2
            values, warnings = data["values"], data["warnings"]
            periods, unit = data["periods"], data["unit"]
        try:
            result = analyse(values)
            too_few = None
        except TooFew as refusal:
            result, too_few = None, str(refusal)
    except Refusal as refusal:
        if args.json:
            print(json.dumps({"reading": None, "reason": str(refusal)}))
        else:
            print("No reading. " + str(refusal))
        return 1
    drawn = False
    if (args.svg or args.html) and len(values) >= 2:
        try:
            why = ""
            if too_few:
                why = (f"Too few points to read: {len(values)} of {MIN_POINTS}." if len(values) < MIN_POINTS
                       else f"Too few points off the median to read ({MIN_USEFUL} are needed).")
            picture = svg(values, result, periods, args.title, unit, warnings, why)
            for name, text in ((args.svg, picture), (args.html, html_page(picture, args.title))):
                if name:
                    with open(name, "w" if args.force else "x", encoding="utf-8") as handle:
                        handle.write(text)
            drawn = True
        except Refusal as refusal:
            print("No picture. " + str(refusal), file=sys.stderr)
            return 1
        except OSError as error:
            print(f"Could not write the picture: {type(error).__name__}", file=sys.stderr)
            return 2
        warnings.append("Chart drawn. Check small counts and your organisation's rules before sharing it.")
    if too_few:
        extra = " A plain chart was drawn, marked as too few points to read." if drawn else ""
        if args.json:
            print(json.dumps({"reading": None, "reason": too_few, "chart_drawn": drawn, "warnings": warnings}))
        else:
            print("No reading. " + too_few + extra)
            for warning in warnings:
                print(f"- Note: {warning}")
        return 1
    if args.json:
        print(json.dumps({"reading": "signal" if result["signal"] else "no signal", **result, "warnings": warnings}))
    else:
        print(render(result, warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
