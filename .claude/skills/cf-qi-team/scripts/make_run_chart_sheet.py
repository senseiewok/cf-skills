#!/usr/bin/env python3
"""Build assets/run-chart.xlsx: a run chart that needs no AI and no code.

    python scripts/make_run_chart_sheet.py            write assets/run-chart.xlsx
    python scripts/make_run_chart_sheet.py --check    exit 1 if the file on disk differs from what this script builds

A team types one total per period into the sheet on their own computer. Formulas work out the median, the useful
observations, the longest run and the crossings, look the two limits up in a table on the second sheet, and write the
reading. The rules and the limits are the ones scripts/run_chart.py applies (Anhoj and Olesen 2014, CC BY 4.0); the
limit table is computed here by that script's own functions, so the two cannot differ.

The workbook holds formulas, text and one line chart. It holds no macros, no links, no external data and no personal
details. Standard library only; no network. The output is byte-for-byte reproducible (stored entries, fixed dates).
"""

from __future__ import annotations

import argparse
import io
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_chart  # noqa: E402

FIRST = 6            # first data row
ROWS = 40            # data rows; the limit table in references/run-chart.md also stops at 40
LAST = FIRST + ROWS - 1
MIN_N, MAX_N = run_chart.MIN_USEFUL, 40
OUT = Path(__file__).resolve().parent.parent / "assets" / "run-chart.xlsx"

SIGNAL = ("Signal: the pattern is unlikely to be chance alone. A signal is not proof of cause. "
          "What else changed in this period?")
BAD_ENTRY = ("Check your entries: a row is not a number, or its 'out of' is zero or not a number. No reading until "
             "that is fixed.")
MIXED = ("Some rows have an 'out of' number and some do not. Fill column C in every row or in none. No reading until "
         "that is fixed.")
NO_SIGNAL = ("No signal: this pattern is what chance alone could produce. That does not prove nothing changed. "
             "Keep plotting.")


def _text(ref: str, text: str, style: int = 0) -> str:
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(text)}</t></is></c>'


def _num(ref: str, value, style: int = 0) -> str:
    return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'


def _formula(ref: str, formula: str, style: int = 0, text: bool = False) -> str:
    kind = ' t="str"' if text else ""
    return f'<c r="{ref}" s="{style}"{kind}><f>{escape(formula)}</f></c>'


def _row(number: int, cells: list) -> str:
    return f'<row r="{number}">{"".join(cells)}</row>'


def main_sheet(data=None) -> str:
    """The first sheet. data, for tests only, is a list of (period, value, out_of or None) typed into the input cells."""
    data = list(data or [])
    if len(data) > ROWS:
        raise ValueError(f"at most {ROWS} rows")
    rng = lambda col: f"{col}{FIRST}:{col}{LAST}"  # noqa: E731
    rows = [
        _row(1, [_text("A1", "Run chart", 1)]),
        _row(2, [_text("A2", "Type one row per period in the shaded cells: the period, then the value. For a percent, "
                             "type the number done in column B and the number it is out of in column C.")]),
        _row(3, [_text("A3", "Totals only: never one row per person, and no names. Check your data policy before "
                             "sharing a chart that rests on small numbers: this sheet does not check them. The "
                             "file works on your own computer; nothing is sent anywhere.")]),
        _row(5, [_text("A5", "Period", 1), _text("B5", "Value, or number done", 1), _text("C5", "Out of (optional)", 1),
                 _text("D5", "Plotted value", 1), _text("E5", "Side of median", 1), _text("F5", "Side before", 1),
                 _text("G5", "Run length", 1), _text("H5", "Run before", 1), _text("I5", "Crossing", 1),
                 _text("K5", "Result", 1),
                 _text("S5", "Chart: value", 1), _text("T5", "Chart: median", 1)]),
    ]
    results = {
        FIRST: ("Points", f"COUNT({rng('D')})", False),
        FIRST + 1: ("Median", f'IF(L{FIRST}=0,"",MEDIAN({rng("D")}))', False),
        FIRST + 2: ("Useful observations (points not on the median)", f"COUNT({rng('G')})", False),
        FIRST + 3: ("Longest run", f"IF(L{FIRST + 2}=0,0,MAX({rng('G')}))", False),
        FIRST + 4: ("Signal if the longest run is longer than",
                    f'IF(L{FIRST + 2}<{MIN_N},"",INDEX(Limits!$B$2:$B${MAX_N - MIN_N + 2},L{FIRST + 2}-{MIN_N - 1}))', False),
        FIRST + 5: ("Crossings", f"SUM({rng('I')})", False),
        FIRST + 6: ("Signal if the crossings are fewer than",
                    f'IF(L{FIRST + 2}<{MIN_N},"",INDEX(Limits!$C$2:$C${MAX_N - MIN_N + 2},L{FIRST + 2}-{MIN_N - 1}))', False),
        FIRST + 8: ("",
                    f'IF(COUNTA({rng("B")})<>COUNT({rng("D")}),"{BAD_ENTRY}",'
                    f'IF(AND(COUNTA({rng("C")})>0,COUNTA({rng("C")})<>COUNTA({rng("B")})),"{MIXED}",'
                    f'IF(L{FIRST}<{run_chart.MIN_POINTS},"Too few points to read: "&L{FIRST}&" of {run_chart.MIN_POINTS}. '
                    f'Keep plotting.",IF(L{FIRST + 2}<{MIN_N},"Too few points off the median to read. Keep plotting.",'
                    f'IF(OR(L{FIRST + 3}>L{FIRST + 4},L{FIRST + 5}<L{FIRST + 6}),"{SIGNAL}","{NO_SIGNAL}")))))', True),
    }
    notes = {
        FIRST + 7: "Reading:",
        FIRST + 10: "With 12 to 19 points, no signal does not mean no change. 20 or more points is better.",
        FIRST + 11: "Do not use this sheet for a rolling measure (such as a rolling 12-month rate), for percents whose",
        FIRST + 12: "denominators differ by more than about two to one, or for rare events. Ask a QI analyst.",
        FIRST + 13: "Rules: Anhoj and Olesen, PLoS One 2014, doi 10.1371/journal.pone.0113825 (CC BY 4.0).",
        FIRST + 14: "The formulas in columns D to I and on the Limits sheet do the count. A person decides what it means.",
        FIRST + 15: "In LibreOffice, clear columns S and T below your last row, so the chart ends at your last point.",
    }
    median = f"$L${FIRST + 1}"
    for i in range(ROWS):
        r = FIRST + i
        cells = []
        if i < len(data):
            period, value, out_of = data[i]
            cells.append(_text(f"A{r}", str(period), 2))
            cells.append(_text(f"B{r}", value, 2) if isinstance(value, str)
                         else _num(f"B{r}", repr(value) if isinstance(value, float) else value, 2))
            cells.append(_num(f"C{r}", out_of, 2) if out_of is not None else f'<c r="C{r}" s="2"/>')
        else:
            cells += [f'<c r="A{r}" s="2"/>', f'<c r="B{r}" s="2"/>', f'<c r="C{r}" s="2"/>']
        cells.append(_formula(f"D{r}", f'IF(NOT(ISNUMBER(B{r})),"",IF(C{r}="",B{r},IF(ISNUMBER(C{r}),'
                                       f'IF(C{r}>0,100*B{r}/C{r},""),"")))'))
        cells.append(_formula(f"E{r}", f'IF(D{r}="","",IF(D{r}>{median},1,IF(D{r}<{median},-1,0)))'))
        if i == 0:
            cells.append(_num(f"F{r}", 0))
        else:
            cells.append(_formula(f"F{r}", f'IF(OR(E{r - 1}="",E{r - 1}=0),F{r - 1},E{r - 1})'))
        cells.append(_formula(f"G{r}", f'IF(OR(E{r}="",E{r}=0),"",IF(E{r}=F{r},H{r}+1,1))'))
        if i == 0:
            cells.append(_num(f"H{r}", 0))
        else:
            cells.append(_formula(f"H{r}", f'IF(G{r - 1}="",H{r - 1},G{r - 1})'))
        cells.append(_formula(f"I{r}", f'IF(OR(E{r}="",E{r}=0),"",IF(AND(F{r}<>0,E{r}<>F{r}),1,0))'))
        if r in results:
            label, formula, is_text = results[r]
            if is_text:
                cells.append(_formula(f"K{r}", formula, 1, True))
            else:
                cells.append(_text(f"K{r}", label))
                cells.append(_formula(f"L{r}", formula))
        elif r in notes:
            cells.append(_text(f"K{r}", notes[r], 1 if notes[r] == "Reading:" else 0))
        cells.append(_formula(f"S{r}", f'IF(D{r}="",NA(),D{r})'))
        cells.append(_formula(f"T{r}", f'IF(D{r}="",NA(),{median})'))
        rows.append(_row(r, cells))
    cols = ('<cols><col min="1" max="1" width="14" customWidth="1"/><col min="2" max="4" width="20" customWidth="1"/>'
            '<col min="5" max="9" width="13" customWidth="1"/><col min="11" max="11" width="46" customWidth="1"/>'
            '<col min="12" max="12" width="16" customWidth="1"/><col min="19" max="20" width="14" customWidth="1"/></cols>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'{cols}<sheetData>{"".join(rows)}</sheetData><drawing r:id="rId1"/></worksheet>')


def limits_sheet() -> str:
    rows = [_row(1, [_text("A1", "Useful observations", 1), _text("B1", "Longest run: signal if longer than", 1),
                     _text("C1", "Crossings: signal if fewer than", 1)])]
    for k, n in enumerate(range(MIN_N, MAX_N + 1), start=2):
        rows.append(_row(k, [_num(f"A{k}", n), _num(f"B{k}", run_chart.longest_run_limit(n)),
                             _num(f"C{k}", run_chart.crossings_limit(n))]))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<cols><col min="1" max="3" width="34" customWidth="1"/></cols>'
            f'<sheetData>{"".join(rows)}</sheetData></worksheet>')


def _series(index: int, name: str, col: str, colour: str, marker: bool) -> str:
    sheet = "'Run chart'"
    mark = ('<c:marker><c:symbol val="circle"/><c:size val="6"/></c:marker>' if marker
            else '<c:marker><c:symbol val="none"/></c:marker>')
    return (f'<c:ser><c:idx val="{index}"/><c:order val="{index}"/><c:tx><c:v>{name}</c:v></c:tx>'
            f'<c:spPr><a:ln w="22225"><a:solidFill><a:srgbClr val="{colour}"/></a:solidFill></a:ln></c:spPr>{mark}'
            f'<c:cat><c:strRef><c:f>{sheet}!$A${FIRST}:$A${LAST}</c:f></c:strRef></c:cat>'
            f'<c:val><c:numRef><c:f>{sheet}!${col}${FIRST}:${col}${LAST}</c:f></c:numRef></c:val>'
            '<c:smooth val="0"/></c:ser>')


def chart() -> str:
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<c:chart><c:autoTitleDeleted val="1"/><c:plotArea><c:layout/>'
            '<c:lineChart><c:grouping val="standard"/><c:varyColors val="0"/>'
            + _series(0, "Value", "S", "1F4E79", True) + _series(1, "Median", "T", "C55A11", False) +
            '<c:marker val="1"/><c:axId val="111111111"/><c:axId val="222222222"/></c:lineChart>'
            '<c:catAx><c:axId val="111111111"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/>'
            '<c:axPos val="b"/><c:tickLblPos val="nextTo"/><c:crossAx val="222222222"/><c:crosses val="autoZero"/>'
            '</c:catAx>'
            '<c:valAx><c:axId val="222222222"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/>'
            '<c:axPos val="l"/><c:majorGridlines/><c:numFmt formatCode="General" sourceLinked="0"/>'
            '<c:tickLblPos val="nextTo"/><c:crossAx val="111111111"/><c:crosses val="autoZero"/></c:valAx>'
            '</c:plotArea><c:legend><c:legendPos val="b"/><c:overlay val="0"/></c:legend>'
            '<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart></c:chartSpace>')


DRAWING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
           '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           '<xdr:twoCellAnchor><xdr:from><xdr:col>10</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>23</xdr:row>'
           '<xdr:rowOff>0</xdr:rowOff></xdr:from><xdr:to><xdr:col>17</xdr:col><xdr:colOff>0</xdr:colOff>'
           '<xdr:row>45</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:to>'
           '<xdr:graphicFrame macro=""><xdr:nvGraphicFramePr><xdr:cNvPr id="2" name="Run chart" '
           'descr="Line chart of the plotted values in time order with the median as a flat line"/>'
           '<xdr:cNvGraphicFramePr/></xdr:nvGraphicFramePr><xdr:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/></xdr:xfrm>'
           '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart">'
           '<c:chart xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId1"/>'
           '</a:graphicData></a:graphic></xdr:graphicFrame><xdr:clientData/></xdr:twoCellAnchor></xdr:wsDr>')

STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
          '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill></fills>'
          '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
          '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
          '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
          '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
          '<xf numFmtId="0" fontId="0" fillId="2" borderId="0" xfId="0" applyFill="1"/></cellXfs>'
          '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
          '</styleSheet>')

REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def parts(data=None) -> dict:
    return {
        "[Content_Types].xml": HEAD + (
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>'
            '<Override PartName="/xl/charts/chart1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>'
            '</Types>'),
        "_rels/.rels": HEAD + (
            f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>'),
        "xl/workbook.xml": HEAD + (
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            f'xmlns:r="{REL}"><sheets><sheet name="Run chart" sheetId="1" r:id="rId1"/>'
            '<sheet name="Limits" sheetId="2" r:id="rId2"/></sheets><calcPr fullCalcOnLoad="1"/></workbook>'),
        "xl/_rels/workbook.xml.rels": HEAD + (
            f'<Relationships xmlns="{PKG}">'
            f'<Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/>'
            f'<Relationship Id="rId2" Type="{REL}/worksheet" Target="worksheets/sheet2.xml"/>'
            f'<Relationship Id="rId3" Type="{REL}/styles" Target="styles.xml"/></Relationships>'),
        "xl/worksheets/sheet1.xml": main_sheet(data),
        "xl/worksheets/_rels/sheet1.xml.rels": HEAD + (
            f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/drawing" Target="../drawings/drawing1.xml"/>'
            '</Relationships>'),
        "xl/worksheets/sheet2.xml": limits_sheet(),
        "xl/styles.xml": STYLES,
        "xl/drawings/drawing1.xml": DRAWING,
        "xl/drawings/_rels/drawing1.xml.rels": HEAD + (
            f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/chart" Target="../charts/chart1.xml"/>'
            '</Relationships>'),
        "xl/charts/chart1.xml": chart(),
    }


def build(data=None) -> bytes:
    """The workbook as bytes. The same input always gives the same bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for name, text in parts(data).items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            archive.writestr(info, text.encode("utf-8"))
    return buffer.getvalue()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build assets/run-chart.xlsx. No network.")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 if the file is out of date")
    args = parser.parse_args(argv)
    wanted = build()
    if args.check:
        if not OUT.is_file() or OUT.read_bytes() != wanted:
            print("ERROR assets/run-chart.xlsx is out of date. Run: python scripts/make_run_chart_sheet.py")
            return 1
        print("ok: assets/run-chart.xlsx is up to date")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(wanted)
    print(f"wrote assets/run-chart.xlsx ({len(wanted):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
