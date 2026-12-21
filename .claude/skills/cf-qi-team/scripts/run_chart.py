#!/usr/bin/env python3
"""Read a run chart of aggregate quality improvement data and say whether it shows non-random variation.

Usage:
    python scripts/run_chart.py DATA.csv [--json] [--min-count 11] [--allow-small]
    python scripts/run_chart.py --values 12,15,11,...  [--json]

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
  1 to 10, unless --allow-small is given, because a small count can point to one person. 11 is a convention used in the United States; --min-count sets another floor.

A signal means the pattern is unlikely to be chance alone. It does not say what caused it, and it is not proof that a
change worked. No signal does not prove that nothing changed.

Exit codes: 0 a reading was given; 1 no reading (too few points, refused, or the file is not in the expected shape);
2 a usage error, or the file could not be opened.
Standard library only. No network. It reads the one file named and writes nothing.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from statistics import median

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
        raise Refusal(f"{points} data points. A run chart needs at least {MIN_POINTS} before the median means much; "
                      "20 or more is better. Keep plotting. The data cannot tell yet.")
    centre = median(values)
    sides = [1 if v > centre else -1 if v < centre else 0 for v in values]
    useful = [s for s in sides if s != 0]
    n = len(useful)
    if n < MIN_USEFUL:
        raise Refusal(f"Only {n} of {points} points are off the median. The rules need at least {MIN_USEFUL} such "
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


def read_csv(path: str, min_count: int = DEFAULT_MIN_COUNT, allow_small: bool = False) -> dict:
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
    values, warnings, denominators, small = [], [], [], 0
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
        denominators.append(den)
        values.append(100.0 * num / den)
    if small and not allow_small:
        raise Refusal(f"{small} period(s) have a count from 1 to {min_count - 1}, or a gap that small between numerator and "
                      "denominator. A count that small can point to one person. Pool periods (for example quarters), or "
                      "ask your data or privacy lead what your organisation allows; then use --min-count or --allow-small.")
    if small:
        warnings.append(f"{small} period(s) have small counts. You chose to read them; do not share them outside the team "
                        "without your organisation's approval.")
    if denominators and max(denominators) > 2 * min(denominators):
        warnings.append("The denominators differ a lot between periods (the largest is more than twice the smallest). "
                        "A run chart of percents can mislead here. Ask a QI analyst about a p-chart.")
    if shape == "value" and header[1] not in COUNT_NAMES:
        warnings.append("Only one number per period was given, so small counts could not be checked. If these are "
                        "percents, check the counts behind them yourself.")
    return {"values": values, "warnings": warnings, "shape": shape}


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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Read a run chart of aggregate QI data. No network; writes nothing.")
    parser.add_argument("csv", nargs="?", help="CSV with header 'period,value' or 'period,numerator,denominator'")
    parser.add_argument("--values", help="comma-separated numbers in time order, instead of a file")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--min-count", type=int, default=DEFAULT_MIN_COUNT,
                        help="counts from 1 to this minus 1 are treated as small (default 11)")
    parser.add_argument("--allow-small", action="store_true", help="read periods with small counts, with a warning")
    args = parser.parse_args(argv)
    if bool(args.csv) == bool(args.values):
        parser.print_usage(sys.stderr)
        print("Give a CSV file or --values, not both.", file=sys.stderr)
        return 2
    if args.min_count < 1:
        print("--min-count must be 1 or more.", file=sys.stderr)
        return 2
    warnings: list = []
    try:
        if args.values:
            values = [_number(v, "--values") for v in args.values.split(",") if v.strip()]
            warnings.append("Numbers were typed in, so small counts could not be checked.")
        else:
            try:
                data = read_csv(args.csv, args.min_count, args.allow_small)
            except (OSError, UnicodeDecodeError, csv.Error) as error:
                print(f"Could not read the file: {type(error).__name__}", file=sys.stderr)
                return 2
            values, warnings = data["values"], data["warnings"]
        result = analyse(values)
    except Refusal as refusal:
        if args.json:
            print(json.dumps({"reading": None, "reason": str(refusal)}))
        else:
            print("No reading. " + str(refusal))
        return 1
    if args.json:
        print(json.dumps({"reading": "signal" if result["signal"] else "no signal", **result, "warnings": warnings}))
    else:
        print(render(result, warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
