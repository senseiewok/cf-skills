"""Tests for scripts/make_run_chart_sheet.py: the workbook is up to date, well formed, and built from the script's own limits.

The formulas themselves were compared with scripts/run_chart.py in LibreOffice on 30 data sets when the sheet was written
(see references/maintainers.md). That comparison needs an office program, so it runs here only where one is installed.
"""

from __future__ import annotations

import csv
import io
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.dom import minidom

import pytest

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))

import make_run_chart_sheet as sheet  # noqa: E402
import run_chart as rc  # noqa: E402


def test_the_file_on_disk_is_what_the_script_builds():
    assert (SKILL / "assets" / "run-chart.xlsx").read_bytes() == sheet.build()
    assert sheet.build() == sheet.build()


def test_every_part_is_well_formed_xml_and_nothing_points_outside():
    with zipfile.ZipFile(io.BytesIO(sheet.build())) as archive:
        names = archive.namelist()
        assert "xl/workbook.xml" in names and not any("vba" in n.lower() or "external" in n.lower() for n in names)
        for name in names:
            text = archive.read(name).decode("utf-8")
            minidom.parseString(text)
            assert 'TargetMode="External"' not in text


def test_the_limit_sheet_holds_the_script_limits():
    text = sheet.limits_sheet()
    for row, n in enumerate(range(sheet.MIN_N, sheet.MAX_N + 1), start=2):
        assert f'<c r="B{row}" s="0"><v>{rc.longest_run_limit(n)}</v></c>' in text
        assert f'<c r="C{row}" s="0"><v>{rc.crossings_limit(n)}</v></c>' in text


def test_the_reading_words_match_the_reference_page():
    page = (SKILL / "references" / "run-chart.md").read_text(encoding="utf-8")
    assert "A signal is not proof of cause. What else changed in this period?" in sheet.SIGNAL
    assert "The pattern is unlikely to be chance alone." in page and "unlikely to be chance alone" in sheet.SIGNAL
    assert "what chance alone could produce" in page and "what chance alone could produce" in sheet.NO_SIGNAL


def test_too_many_rows_are_refused():
    with pytest.raises(ValueError):
        sheet.main_sheet([("p", 1, None)] * (sheet.ROWS + 1))


@pytest.mark.skipif(shutil.which("soffice") is None, reason="needs LibreOffice to work the formulas out")
def test_formulas_agree_with_the_script(tmp_path):
    cases = [
        [(f"m{i}", v, None) for i, v in enumerate([20, 24, 19, 23, 21, 25, 18, 22, 26, 17, 27, 16, 28])],
        [(f"m{i}", v, None) for i, v in enumerate([9] * 7 + [1] * 7)],
        [(f"m{i}", v, None) for i, v in enumerate([50, 52, 49, 51, 48, 53, 60, 61, 62, 63, 64, 65, 66, 67, 68])],
        [(f"m{i}", n, 60) for i, n in enumerate([40, 44, 39, 41, 40, 45, 38, 42, 46, 37, 47, 36, 48, 40])],
        [(f"m{i}", v, None) for i, v in enumerate([5, 6, 7])],
    ]
    bad = {
        "text": [(f"m{i}", v, None) for i, v in enumerate([20, 24, 19, 23, 21, 25, 18, 22, 26, 17, 27, 16])] + [("m12", "19 ", None)],
        "zero": [(f"m{i}", 30 + i, 0 if i == 4 else 60) for i in range(13)],
        "mixed": [(f"m{i}", 30 + i, None if i == 4 else 60) for i in range(13)],
    }
    files = []
    for k, case in enumerate(cases):
        path = tmp_path / f"c{k}.xlsx"
        path.write_bytes(sheet.build(case))
        files.append(str(path))
    for name, case in bad.items():
        path = tmp_path / f"bad-{name}.xlsx"
        path.write_bytes(sheet.build(case))
        files.append(str(path))
    subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{tmp_path}/profile", "--convert-to", "csv",
                    "--outdir", str(tmp_path)] + files, check=True, capture_output=True, timeout=180)
    for name in bad:
        rows = list(csv.reader((tmp_path / f"bad-{name}.csv").open(encoding="utf-8")))
        reading = rows[sheet.FIRST + 8 - 1][10]
        assert "No reading until that is fixed" in reading, (name, reading)
    for k, case in enumerate(cases):
        rows = list(csv.reader((tmp_path / f"c{k}.csv").open(encoding="utf-8")))
        cell = lambda r: rows[r - 1][11]  # noqa: E731  column L
        reading = rows[sheet.FIRST + 8 - 1][10]
        values = [100 * v / d if d else v for _, v, d in case]
        try:
            want = rc.analyse(values)
        except rc.TooFew:
            assert reading.startswith("Too few")
            continue
        first = sheet.FIRST
        assert int(cell(first)) == want["points"]
        assert abs(float(cell(first + 1)) - want["median"]) < 1e-9
        assert int(cell(first + 2)) == want["useful_observations"]
        assert int(cell(first + 3)) == want["longest_run"]
        assert int(cell(first + 4)) == want["longest_run_limit"]
        assert int(cell(first + 5)) == want["crossings"]
        assert int(cell(first + 6)) == want["crossings_limit"]
        assert reading.startswith("Signal" if want["signal"] else "No signal")
