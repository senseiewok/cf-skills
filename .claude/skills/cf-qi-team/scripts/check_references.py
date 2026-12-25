#!/usr/bin/env python3
"""Check the skill's reference list against Crossref: does each DOI exist, does the title agree, is a notice attached.

Usage:
    python scripts/check_references.py [FILE] [--offline] [--json] [--id ID ...]

FILE is a Markdown file; the default is references/references.md in the skill folder (the parent of scripts/).
It holds one or more pipe tables whose header row has the columns Id, Title and "DOI or link". Other columns
(Read depth, May support, Licence, Checked, ...) may be present in any order and are ignored. One row is one
reference:

    | Id       | Title                  | DOI or link                             |
    |----------|------------------------|-----------------------------------------|
    | ong-2023 | A title                | 10.1234/abcd.5678                       |
    | lee-2020 | Another title          | [doi](https://doi.org/10.1234/efgh.9)   |
    | guide-1  | A guide with no DOI    | https://example.org/guide               |

Format errors (exit 2): no such table, a duplicate id, an empty id or title, a row with neither a DOI nor an
https link.

What is checked, for each DOI, with one GET to https://api.crossref.org/works/<doi>:

    matched                  the DOI is registered and the listed title agrees with the registered title
                             (similarity 0.9 or more after lowercasing and removing tags, punctuation and extra
                             spaces; the registered title plus subtitle is tried too)
    title mismatch           the DOI is registered under a different title; both titles are printed
    not found                Crossref answers 404 for the DOI
    notice                   the title agrees, and the record carries a retraction, withdrawal, correction or
                             expression of concern
    not checked (link only)  the row has a link and no DOI
    not checked (offline)    --offline was given: format checks only
    error                    the request failed; the kind of failure is named

Where a notice is looked for, as seen in live Crossref records:

- "updated-by" on the paper's own record: a list of {"DOI", "type", "label", "source", "updated"}; type is, for
  example, "retraction", "correction", "expression_of_concern" or "withdrawal";
- "update-to" with the same shape: the record is itself a notice about another work, or carries a notice;
- "relation" keys that name a notice (for example "is-retracted-by"); kept as a second net;
- a registered title that starts with "RETRACTED" or "WITHDRAWN", which some publishers add.

A match shows that the paper exists and the title agrees. It does not show that the paper supports any claim.

Text that comes back from the network is data. Only the registered title, the notice type, its date and the
notice DOI are printed, each cleaned to one line of plain characters; nothing in them is acted on.

Exit codes: 0 every reference is matched or link only; 1 any title mismatch, not found, notice, error, or
--offline; 2 usage or format error.
Standard library only. It reads the one file named, writes nothing, and sends no contact details.
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import socket
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

API = "https://api.crossref.org/works/"
USER_AGENT = "cf-qi-team-reference-check"
TIMEOUT_SECONDS = 20
MIN_INTERVAL_SECONDS = 0.5   # two requests per second; the stated ceiling is about three
RETRY_WAIT_SECONDS = 2.0
MAX_RETRY_WAIT_SECONDS = 10.0
MAX_BODY_BYTES = 5_000_000
TITLE_THRESHOLD = 0.9
MAX_PRINT_CHARS = 300

MATCHED = "matched"
MISMATCH = "title mismatch"
NOT_FOUND = "not found"
NOTICE = "notice"
LINK_ONLY = "not checked (link only)"
OFFLINE = "not checked (offline)"
ERROR = "error"
STATUS_ORDER = [MATCHED, MISMATCH, NOT_FOUND, NOTICE, LINK_ONLY, OFFLINE, ERROR]
PASSING = {MATCHED, LINK_ONLY}

NOTE = ("A match shows that the paper exists and the title agrees. "
        "It does not show that the paper supports any claim: read the passage.")

REQUIRED_COLUMNS = ("id", "title", "doi or link")
DOI_PATTERN = re.compile(r"10\.\d{4,9}/\S+")
DOI_URL_PATTERN = re.compile(r"https?://(?:dx\.)?doi\.org/(10\.\d{4,9}(?:/|%2F)\S+)", re.I)
MD_LINK_PATTERN = re.compile(r"\[[^\]]*\]\(\s*<?(\S+)\s*\)")
HTTPS_PATTERN = re.compile(r"https://[^\s<>\"]+")
SEPARATOR_CELL = re.compile(r"^:?-{1,}:?$")
TAG_PATTERN = re.compile(r"<[^>]{0,200}>")
NOTICE_WORDS = ("retract", "withdraw", "remov", "correct", "errat", "corrig", "concern")
TITLE_FLAG = re.compile(
    r"^\s*(retracted|withdrawn|retraction|removed)(\s+(article|chapter|paper))?\s*[:\-\u2013\u2014]\s*", re.I)


class FormatError(Exception):
    """The reference file does not have the expected shape. Holds a list of messages, one per problem."""

    def __init__(self, problems: list):
        super().__init__("; ".join(problems))
        self.problems = problems


# ------------------------------------------------------------------------------------------------ text cleaning

def clean(value, limit: int = MAX_PRINT_CHARS) -> str:
    """Make text from the file or the network safe to print: one line, no tags, no control characters, bounded."""
    if not isinstance(value, str):
        return ""
    text = TAG_PATTERN.sub(" ", html.unescape(value))
    text = "".join(" " if unicodedata.category(ch)[0] in ("C", "Z") else ch for ch in text)
    text = " ".join(text.split())
    if len(text) > limit:
        text = text[:limit - 3].rstrip() + "..."
    return text


def normalise(title: str) -> str:
    """Lowercase, drop tags, accents, punctuation and extra spaces, for comparing two titles."""
    text = unicodedata.normalize("NFKD", clean(title, limit=5000))
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    return " ".join(re.sub(r"[\W_]+", " ", text).split())


def similarity(left: str, right: str) -> float:
    a, b = normalise(left), normalise(right)
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


# ------------------------------------------------------------------------------------------------------ parser

def _cells(line: str) -> list:
    """Split one pipe-table line into cells. A backslash before a pipe keeps the pipe inside the cell."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [part.replace("\\|", "|").strip() for part in re.split(r"(?<!\\)\|", text)]


def _is_separator(cells: list) -> bool:
    return bool(cells) and all(SEPARATOR_CELL.match(c.replace(" ", "")) for c in cells)


def _plain(cell: str) -> str:
    """Remove Markdown emphasis, code marks and link syntax from a cell, keeping the visible words."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell)
    text = re.sub(r"[*`]+", "", text)
    return " ".join(text.split())


def _trim_doi(doi: str) -> str:
    doi = urllib.parse.unquote(doi).strip().rstrip(".,;:")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    return doi.rstrip(".,;:>")


def parse_locator(cell: str) -> tuple:
    """Read a "DOI or link" cell. Returns (doi, link); either may be None. A DOI wins over a link."""
    text = cell.strip()
    targets = [m.group(1) for m in MD_LINK_PATTERN.finditer(text)]
    for candidate in targets + [text]:
        found = DOI_URL_PATTERN.search(candidate)
        if found:
            return _trim_doi(found.group(1)), None
    bare = re.sub(r"^doi:\s*", "", _plain(text), flags=re.I)
    if "://" not in text:
        found = DOI_PATTERN.search(bare)
        if found:
            return _trim_doi(found.group(0)), None
    for candidate in targets + [text]:
        found = HTTPS_PATTERN.search(candidate)
        if found:
            link = found.group(0).rstrip(".,;>")
            while link.endswith(")") and link.count(")") > link.count("("):
                link = link[:-1]
            return None, link
    return None, None


def parse_references(text: str) -> list:
    """Return the references in a Markdown text as a list of dicts: id, title, doi, link, line.

    Raises FormatError with every problem found. Tables without the three needed columns are skipped.
    """
    lines = text.splitlines()
    references, problems, seen = [], [], {}
    tables = 0
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.lstrip().startswith("|") or index + 1 >= len(lines):
            index += 1
            continue
        header = [_plain(c).lower() for c in _cells(line)]
        if not all(name in header for name in REQUIRED_COLUMNS) or not _is_separator(_cells(lines[index + 1])):
            index += 1
            continue
        tables += 1
        col = {name: header.index(name) for name in REQUIRED_COLUMNS}
        index += 2
        while index < len(lines) and lines[index].lstrip().startswith("|"):
            cells = _cells(lines[index])
            number = index + 1
            index += 1
            if not any(cells):
                continue

            def cell(name: str) -> str:
                return cells[col[name]] if col[name] < len(cells) else ""

            ref_id = clean(_plain(cell("id")), limit=80)
            title = clean(_plain(cell("title")), limit=1000)
            doi, link = parse_locator(cell("doi or link"))
            label = f"line {number}" + (f" ({ref_id})" if ref_id else "")
            if not ref_id:
                problems.append(f"{label}: empty id")
            elif ref_id in seen:
                problems.append(f"{label}: duplicate id, first used on line {seen[ref_id]}")
            else:
                seen[ref_id] = number
            if not title:
                problems.append(f"{label}: empty title")
            if not doi and not link:
                problems.append(f"{label}: neither a DOI nor an https link")
            references.append({"id": ref_id, "title": title, "doi": doi, "link": link, "line": number})
    if tables == 0:
        problems.append("no table with the columns Id, Title and DOI or link")
    elif not references:
        problems.append("the reference table has no rows")
    if problems:
        raise FormatError(problems)
    return references


# ----------------------------------------------------------------------------------------------------- network

class CrossrefFetcher:
    """Fetch one Crossref record per call, paced, with one retry on 429 or 5xx.

    Calling it with a DOI returns a tuple (outcome, message, problem):
        ("ok", <the "message" object of the answer>, "")
        ("not_found", None, "")
        ("error", None, <kind of failure, a few plain words>)
    Tests pass any callable with the same contract instead.
    """

    def __init__(self, opener=None, sleep=time.sleep, clock=time.monotonic):
        self._open = opener or urllib.request.urlopen
        self._sleep = sleep
        self._clock = clock
        self._last = None

    def _pace(self) -> None:
        if self._last is not None:
            wait = MIN_INTERVAL_SECONDS - (self._clock() - self._last)
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()

    def _once(self, doi: str) -> tuple:
        """One request. Returns (outcome, message, problem, retry_after) where retry_after is None or seconds."""
        self._pace()
        request = urllib.request.Request(API + urllib.parse.quote(doi, safe=""),
                                         headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with self._open(request, timeout=TIMEOUT_SECONDS) as response:
                body = response.read(MAX_BODY_BYTES + 1)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return "not_found", None, "", None
            if err.code == 429 or 500 <= err.code < 600:
                wait = RETRY_WAIT_SECONDS
                try:
                    wait = float(err.headers.get("Retry-After", ""))
                except (TypeError, ValueError, AttributeError):
                    pass
                return "error", None, f"HTTP {err.code}", max(0.0, min(wait, MAX_RETRY_WAIT_SECONDS))
            return "error", None, f"HTTP {err.code}", None
        except (socket.timeout, TimeoutError):
            return "error", None, "timeout", None
        except urllib.error.URLError as err:
            reason = err.reason
            if isinstance(reason, (socket.timeout, TimeoutError)):
                return "error", None, "timeout", None
            if isinstance(reason, socket.gaierror):
                return "error", None, "name lookup failed", None
            if isinstance(reason, ConnectionError):
                return "error", None, "connection failed", None
            return "error", None, f"network failure ({type(reason).__name__})", None
        except (OSError, ValueError) as err:
            return "error", None, f"network failure ({type(err).__name__})", None
        if len(body) > MAX_BODY_BYTES:
            return "error", None, "answer too large", None
        try:
            message = json.loads(body.decode("utf-8"))["message"]
        except (ValueError, KeyError, TypeError):
            return "error", None, "answer was not a Crossref record", None
        if not isinstance(message, dict):
            return "error", None, "answer was not a Crossref record", None
        return "ok", message, "", None

    def __call__(self, doi: str) -> tuple:
        outcome, message, problem, retry_after = self._once(doi)
        if retry_after is not None:
            self._sleep(retry_after)
            outcome, message, problem, _ = self._once(doi)
            if outcome == "error":
                problem += " after one retry"
        return outcome, message, problem


# ----------------------------------------------------------------------------------------------- reading a record

def _strings(value) -> list:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [v for v in value if isinstance(v, str)]
    return []


def registered_titles(message: dict) -> list:
    """Every form of the registered title worth comparing: title, title plus subtitle, each without a flag prefix."""
    titles = [t for t in _strings(message.get("title")) if t.strip()]
    subtitles = [s for s in _strings(message.get("subtitle")) if s.strip()]
    candidates = list(titles)
    for title in titles:
        for subtitle in subtitles:
            candidates.append(f"{title}: {subtitle}")
    for candidate in list(candidates):
        stripped = TITLE_FLAG.sub("", clean(candidate, limit=5000))
        if stripped and stripped != candidate:
            candidates.append(stripped)
    return candidates


def _is_notice_word(text: str) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in NOTICE_WORDS)


def _date(entry: dict) -> str:
    updated = entry.get("updated")
    if isinstance(updated, dict):
        parts = updated.get("date-parts")
        if isinstance(parts, list) and parts and isinstance(parts[0], list):
            numbers = [p for p in parts[0][:3] if isinstance(p, int) and not isinstance(p, bool) and 0 < p < 10000]
            if numbers:
                return "-".join(f"{n:04d}" if i == 0 else f"{n:02d}" for i, n in enumerate(numbers))
    return ""


def find_notices(message: dict) -> list:
    """List the notices on a Crossref record as dicts: type, field, doi, date. Empty when there are none."""
    notices, seen = [], set()

    def add(kind: str, field: str, doi: str, date: str) -> None:
        kind = clean(kind, limit=60).lower().replace("_", " ").replace("-", " ")
        doi = clean(doi, limit=120).lower()
        key = (kind, doi)
        if kind and key not in seen:
            seen.add(key)
            notices.append({"type": kind, "field": field, "doi": doi, "date": date})

    for field in ("updated-by", "update-to"):
        entries = message.get(field)
        for entry in entries if isinstance(entries, list) else []:
            if not isinstance(entry, dict):
                continue
            kind = entry.get("type") if isinstance(entry.get("type"), str) else ""
            label = entry.get("label") if isinstance(entry.get("label"), str) else ""
            if _is_notice_word(kind) or _is_notice_word(label):
                add(kind or label, field, entry.get("DOI") if isinstance(entry.get("DOI"), str) else "", _date(entry))
    relation = message.get("relation")
    for key, targets in relation.items() if isinstance(relation, dict) else []:
        if not isinstance(key, str) or not _is_notice_word(key):
            continue
        for target in targets if isinstance(targets, list) else []:
            if isinstance(target, dict):
                add(key, "relation", target.get("id") if isinstance(target.get("id"), str) else "", "")
    for title in _strings(message.get("title")):
        flag = TITLE_FLAG.match(clean(title, limit=5000))
        if flag:
            add(f"title flagged {flag.group(1).lower()}", "title", "", "")
    return notices


# ------------------------------------------------------------------------------------------------------- checking

def check_reference(ref: dict, fetch, offline: bool = False) -> dict:
    """Return the result for one reference: id, title, doi, link, status and the detail fields."""
    result = {"id": ref["id"], "title": ref["title"], "doi": ref["doi"], "link": ref["link"], "status": "",
              "registered_title": None, "similarity": None, "notices": [], "error": None}
    if offline:
        result["status"] = OFFLINE
        return result
    if not ref["doi"]:
        result["status"] = LINK_ONLY
        return result
    try:
        outcome, message, problem = fetch(ref["doi"])
    except Exception as err:  # a fetcher must never take the run down, and no traceback is shown
        outcome, message, problem = "error", None, f"fetch failed ({type(err).__name__})"
    if outcome == "not_found":
        result["status"] = NOT_FOUND
        return result
    if outcome != "ok" or not isinstance(message, dict):
        result["status"] = ERROR
        result["error"] = clean(problem, limit=80) or "unknown failure"
        return result
    candidates = registered_titles(message)
    best = max((similarity(ref["title"], c) for c in candidates), default=0.0)
    result["registered_title"] = clean(candidates[0]) if candidates else ""
    result["similarity"] = round(best, 3)
    result["notices"] = find_notices(message)
    if best < TITLE_THRESHOLD:
        result["status"] = MISMATCH
    elif result["notices"]:
        result["status"] = NOTICE
    else:
        result["status"] = MATCHED
    return result


def run(references: list, fetch, offline: bool = False, today: str = "") -> dict:
    """Check every reference and return the whole report as a dict (the JSON output)."""
    results = [check_reference(ref, fetch, offline) for ref in references]
    counts = {status: sum(1 for r in results if r["status"] == status) for status in STATUS_ORDER}
    ok = bool(results) and all(r["status"] in PASSING for r in results)
    return {
        "date_utc": today or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "offline": offline,
        "references": results,
        "summary": {"total": len(results), **counts},
        "all_clear": ok,
        "note": NOTE,
    }


def render(report: dict) -> str:
    """The human output: one line per reference, detail lines, a summary line, the date and the note."""
    lines = []
    for r in report["references"]:
        lines.append(f"{r['id']}: {r['status']}")
        if r["status"] == MISMATCH:
            lines.append(f"    listed title:     {clean(r['title'])}")
            lines.append(f"    registered title: {r['registered_title'] or '(none registered)'}")
            lines.append(f"    similarity:       {r['similarity']:.2f}")
        if r["status"] == ERROR:
            lines.append(f"    {r['error']}")
        if r["status"] == NOT_FOUND:
            lines.append(f"    Crossref has no record for {clean(r['doi'], limit=120)}")
        for notice in r["notices"]:
            detail = f"    notice: {notice['type']}"
            if notice["date"]:
                detail += f", dated {notice['date']}"
            if notice["doi"]:
                detail += f", see {notice['doi']}"
            lines.append(detail + f" (Crossref field: {notice['field']})")
    summary = report["summary"]
    parts = [f"{summary[s]} {s}" for s in STATUS_ORDER if summary[s]]
    lines.append("")
    lines.append(f"Summary: {summary['total']} references: " + ", ".join(parts) + ".")
    lines.append(f"Checked on {report['date_utc']} (UTC)" + (", offline: nothing was looked up." if report["offline"]
                                                              else " against the Crossref REST API."))
    lines.append(NOTE)
    return "\n".join(lines)


# ----------------------------------------------------------------------------------------------------------- main

def default_file() -> Path:
    return Path(__file__).resolve().parents[1] / "references" / "references.md"


def main(argv=None, fetch=None, out=None, err=None) -> int:
    out = out or sys.stdout
    err = err or sys.stderr
    parser = argparse.ArgumentParser(description="Check a reference list against Crossref.", add_help=True)
    parser.add_argument("file", nargs="?", help="Markdown file with the reference table "
                                                "(default: references/references.md in the skill folder)")
    parser.add_argument("--offline", action="store_true", help="format checks only; nothing is looked up")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--id", action="append", nargs="+", default=[], metavar="ID",
                        help="check only these reference ids")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 0 if stop.code == 0 else 2
    path = Path(args.file) if args.file else default_file()
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as problem:
        print(f"Cannot read {path.name}: {type(problem).__name__}.", file=err)
        return 2
    try:
        references = parse_references(text)
    except FormatError as problem:
        print(f"Format errors in {path.name}:", file=err)
        for item in problem.problems:
            print(f"  {item}", file=err)
        return 2
    wanted = [i for group in args.id for i in group]
    if wanted:
        known = {r["id"] for r in references}
        missing = [clean(i, limit=80) for i in wanted if i not in known]
        if missing:
            print("No reference with id: " + ", ".join(missing), file=err)
            return 2
        references = [r for r in references if r["id"] in set(wanted)]
    if fetch is None and not args.offline:
        fetch = CrossrefFetcher()
    report = run(references, fetch, offline=args.offline)
    report = {"file": path.name, **report}
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=True), file=out)
    else:
        print(render(report), file=out)
    return 0 if report["all_clear"] else 1


if __name__ == "__main__":
    sys.exit(main())
