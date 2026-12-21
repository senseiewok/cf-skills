"""Tests for run_chart.py.

The limits are checked against every row of table 1 in Anhoej and Olesen, "Run charts revisited", PLoS One 2014,
doi:10.1371/journal.pone.0113825 (CC BY 4.0): number of useful observations, upper limit for the longest run,
lower limit for the number of crossings. All data below are invented.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = str(Path(__file__).resolve().parents[1] / "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import run_chart as rc

SCRIPT = Path(SCRIPTS_DIR) / "run_chart.py"

# (n, longest run limit, crossings limit) for n = 10 to 100, as printed in the paper's table 1.
PAPER_TABLE = [
    (10, 6, 2), (11, 6, 2), (12, 7, 3), (13, 7, 3), (14, 7, 4), (15, 7, 4), (16, 7, 4), (17, 7, 5), (18, 7, 5),
    (19, 7, 6), (20, 7, 6), (21, 7, 6), (22, 7, 7), (23, 8, 7), (24, 8, 8), (25, 8, 8), (26, 8, 8), (27, 8, 9),
    (28, 8, 9), (29, 8, 10), (30, 8, 10), (31, 8, 11), (32, 8, 11), (33, 8, 11), (34, 8, 12), (35, 8, 12),
    (36, 8, 13), (37, 8, 13), (38, 8, 14), (39, 8, 14), (40, 8, 14), (41, 8, 15), (42, 8, 15), (43, 8, 16),
    (44, 8, 16), (45, 8, 17), (46, 9, 17), (47, 9, 17), (48, 9, 18), (49, 9, 18), (50, 9, 19), (51, 9, 19),
    (52, 9, 20), (53, 9, 20), (54, 9, 21), (55, 9, 21), (56, 9, 21), (57, 9, 22), (58, 9, 22), (59, 9, 23),
    (60, 9, 23), (61, 9, 24), (62, 9, 24), (63, 9, 25), (64, 9, 25), (65, 9, 25), (66, 9, 26), (67, 9, 26),
    (68, 9, 27), (69, 9, 27), (70, 9, 28), (71, 9, 28), (72, 9, 29), (73, 9, 29), (74, 9, 29), (75, 9, 30),
    (76, 9, 30), (77, 9, 31), (78, 9, 31), (79, 9, 32), (80, 9, 32), (81, 9, 33), (82, 9, 33), (83, 9, 34),
    (84, 9, 34), (85, 9, 34), (86, 9, 35), (87, 9, 35), (88, 9, 36), (89, 9, 36), (90, 9, 37), (91, 10, 37),
    (92, 10, 38), (93, 10, 38), (94, 10, 39), (95, 10, 39), (96, 10, 39), (97, 10, 40), (98, 10, 40), (99, 10, 41),
    (100, 10, 41),
]

ALTERNATING = [10, 20] * 10                      # 20 points, as many crossings as possible
SHIFT = [10, 12, 11, 13, 10, 12, 11, 13, 10, 12, 21, 23, 20, 22, 21, 23, 20, 22, 21, 23]  # a clear step up


def test_table_is_complete():
    assert [row[0] for row in PAPER_TABLE] == list(range(10, 101))


@pytest.mark.parametrize("n,run_limit,cross_limit", PAPER_TABLE)
def test_limits_match_the_paper(n, run_limit, cross_limit):
    assert rc.longest_run_limit(n) == run_limit
    assert rc.crossings_limit(n) == cross_limit


def test_reference_page_table_matches_the_paper():
    page = (Path(SCRIPTS_DIR).parent / "references" / "run-chart.md").read_text(encoding="utf-8")
    rows = []
    for line in page.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and all(c.isdigit() for c in cells):
            rows.append(tuple(int(c) for c in cells))
    assert rows == PAPER_TABLE[:31]


def test_paper_example_twenty_points():
    # The paper: with 20 points, a run of more than 7 or fewer than 6 crossings signals.
    assert (rc.longest_run_limit(20), rc.crossings_limit(20)) == (7, 6)


def test_alternating_series_has_no_signal():
    r = rc.analyse(ALTERNATING)
    assert r["median"] == 15 and r["useful_observations"] == 20
    assert r["longest_run"] == 1 and r["crossings"] == 19
    assert r["signal"] is False


def test_step_change_signals_on_both_rules():
    r = rc.analyse(SHIFT)
    assert r["longest_run"] == 10 and r["crossings"] == 1
    assert r["signal_long_run"] and r["signal_few_crossings"] and r["signal"]


def test_points_on_the_median_do_not_count_and_do_not_break_a_run():
    # Median is 5. The three 5s are not useful; the run of 1s continues across them.
    values = [1, 1, 5, 1, 1, 5, 1, 1, 9, 9, 9, 5, 9, 9, 9, 1, 9]
    r = rc.analyse(values)
    assert r["median"] == 5
    assert r["useful_observations"] == 14
    assert r["longest_run"] == 6          # six 1s in a row once the 5s are skipped; then six 9s
    assert r["crossings"] == 3


def test_run_exactly_at_the_limit_is_not_a_signal():
    # Seven 9s then seven 1s: median 5, all 14 points useful, limit 7. A run of 7 is not longer than 7.
    values = [9] * 7 + [1] * 7
    r = rc.analyse(values)
    assert r["useful_observations"] == 14 and r["longest_run"] == 7 and r["longest_run_limit"] == 7
    assert r["signal_long_run"] is False


def test_fewer_than_twelve_points_gives_no_reading():
    with pytest.raises(rc.Refusal) as e:
        rc.analyse([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
    assert "cannot tell yet" in str(e.value)


def test_too_few_useful_observations_gives_no_reading():
    with pytest.raises(rc.Refusal) as e:
        rc.analyse([5] * 10 + [1, 9, 1, 9])
    assert "off the median" in str(e.value)


def write(tmp_path, text):
    p = tmp_path / "data.csv"
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_person_level_file_is_refused_and_not_echoed(tmp_path, capsys):
    path = write(tmp_path, "patient_name,dob,fev1\nInvented Person,2010-01-01,88\n")
    assert rc.main([path]) == 1
    out = capsys.readouterr().out
    assert "one row per person" in out
    assert "Invented" not in out and "2010" not in out and "88" not in out


@pytest.mark.parametrize("header", [
    "period,mrn,value", "id,value", "month,age,total", "period,genotype,count", "PatientID,count", "FirstName,value",
    "dateofbirth,value", "patients,value", "nhsnumber,value", "hospital_number,value", "study_id,value", "names,count",
])
def test_person_like_headers_are_refused(tmp_path, header):
    path = write(tmp_path, header + "\n1,2,3\n")
    with pytest.raises(rc.Refusal):
        rc.read_csv(path)


@pytest.mark.parametrize("header", ["period,value", "month,numerator,denominator", "week,count", "quarter,met,visits",
                                    "clinic session,events,eligible"])
def test_ordinary_headers_are_not_taken_for_person_data(header):
    assert not any(rc.looks_like_person_header(h) for h in header.split(","))


def test_small_values_in_a_count_column_stop_the_reading(tmp_path):
    body = "period,count\n" + "\n".join(f"m{i},{v}" for i, v in enumerate([3, 14, 2, 15] * 4, 1)) + "\n"
    path = write(tmp_path, body)
    with pytest.raises(rc.Refusal):
        rc.read_csv(path)
    assert any("small counts" in w for w in rc.read_csv(path, allow_small=True)["warnings"])


def test_commas_percent_signs_and_fractions_are_refused(tmp_path):
    for body in ('m1,"7,7",60\n', "m1,50%,60\n", "m1,0.5,60\n", "m1,20,60.5\n"):
        with pytest.raises(rc.Refusal):
            rc.read_csv(write(tmp_path, "period,numerator,denominator\n" + body))
    with pytest.raises(rc.Refusal):
        rc.read_csv(write(tmp_path, 'period,value\nm1,"1,250"\n'))
    assert rc.read_csv(write(tmp_path, "period,value\nm1,41.5%\n"))["values"] == [41.5]


def test_unknown_columns_are_refused(tmp_path):
    with pytest.raises(rc.Refusal):
        rc.read_csv(write(tmp_path, "period,a,b,c\n1,2,3,4\n"))


def proportion_csv(rows):
    return "period,numerator,denominator\n" + "\n".join(f"m{i},{n},{d}" for i, (n, d) in enumerate(rows, 1)) + "\n"


def test_small_counts_stop_the_reading(tmp_path, capsys):
    rows = [(30, 60)] * 13 + [(4, 60)]
    path = write(tmp_path, proportion_csv(rows))
    assert rc.main([path]) == 1
    assert "can point to one person" in capsys.readouterr().out


def test_small_gap_between_numerator_and_denominator_is_small(tmp_path):
    rows = [(30, 60)] * 13 + [(57, 60)]
    with pytest.raises(rc.Refusal):
        rc.read_csv(write(tmp_path, proportion_csv(rows)))


def test_zero_numerator_is_not_a_small_count(tmp_path):
    rows = [(30, 60)] * 13 + [(0, 60)]
    assert len(rc.read_csv(write(tmp_path, proportion_csv(rows)))["values"]) == 14


def test_allow_small_reads_with_a_warning(tmp_path):
    rows = [(30, 60)] * 13 + [(4, 60)]
    data = rc.read_csv(write(tmp_path, proportion_csv(rows)), allow_small=True)
    assert any("small counts" in w for w in data["warnings"])


def test_min_count_can_be_changed(tmp_path):
    rows = [(12, 40)] * 14
    path = write(tmp_path, proportion_csv(rows))
    rc.read_csv(path)
    with pytest.raises(rc.Refusal):
        rc.read_csv(path, min_count=20)


def test_uneven_denominators_warn(tmp_path):
    rows = [(20, 40), (60, 120)] * 7
    data = rc.read_csv(write(tmp_path, proportion_csv(rows)))
    assert any("p-chart" in w for w in data["warnings"])


def test_bad_rows_are_refused(tmp_path):
    for body in ("m1,70,60\n", "m1,x,60\n", "m1,20\n", "m1,20,0\n"):
        with pytest.raises(rc.Refusal):
            rc.read_csv(write(tmp_path, "period,numerator,denominator\n" + body))


def test_proportion_file_end_to_end(tmp_path, capsys):
    rows = [(20, 60), (22, 61), (21, 59), (23, 62), (20, 60), (22, 60), (21, 61), (23, 60), (20, 59), (22, 60),
            (41, 60), (43, 61), (40, 59), (42, 60), (41, 62), (43, 60), (40, 60), (42, 61), (41, 60), (43, 59)]
    path = write(tmp_path, proportion_csv(rows))
    assert rc.main([path, "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["reading"] == "signal" and result["points"] == 20
    assert rc.main([path]) == 0
    text = capsys.readouterr().out
    assert "SIGNAL" in text and "not proof of cause" in text


def test_no_signal_text_and_low_power_note(capsys):
    assert rc.main(["--values", ",".join(str(v) for v in ALTERNATING[:14])]) == 0
    text = capsys.readouterr().out
    assert "NO SIGNAL" in text and "does not prove that nothing changed" in text and "provisional" in text


def test_usage_errors(tmp_path, capsys):
    assert rc.main([]) == 2
    assert rc.main([str(tmp_path / "missing.csv")]) == 2
    assert rc.main(["--values", "1,2,3", "--min-count", "0"]) == 2


def test_command_line_runs_as_a_script():
    done = subprocess.run([sys.executable, str(SCRIPT), "--values", ",".join(map(str, SHIFT)), "--json"],
                          capture_output=True, text=True, check=False)
    assert done.returncode == 0
    assert json.loads(done.stdout)["signal"] is True


def test_svg_is_drawn_well_formed_and_safe(tmp_path, capsys):
    import xml.etree.ElementTree as ET
    rows = "period,numerator,denominator\n" + "\n".join(
        f"<m{i}>&,{n},60" for i, n in enumerate([20, 22, 21, 23, 20, 22, 21, 23, 20, 22, 41, 43, 40, 42, 41, 43, 40, 42, 41, 43], 1)) + "\n"
    path = write(tmp_path, rows)
    out = tmp_path / "chart.svg"
    assert rc.main([path, "--svg", str(out), "--title", "Agenda set <together> & more"]) == 0
    text = out.read_text(encoding="utf-8")
    root = ET.fromstring(text)                      # well formed even with < and & in the title and periods
    assert root.tag.endswith("svg")
    assert "median" in text and "not proof of cause" in text
    assert "<together>" not in text and "<script" not in text.lower()
    assert len(root.findall("{http://www.w3.org/2000/svg}circle")) == 20
    assert "Chart drawn" in capsys.readouterr().out


def test_svg_is_not_written_when_there_is_no_reading_or_the_file_exists(tmp_path):
    out = tmp_path / "chart.svg"
    assert rc.main(["--values", "7", "--svg", str(out)]) == 1
    assert not out.exists()
    person = write(tmp_path, "patient_name,value\nInvented Person,5\n")
    assert rc.main([person, "--svg", str(out)]) == 1
    assert not out.exists()
    out.write_text("keep", encoding="utf-8")
    values = ",".join(map(str, SHIFT))
    assert rc.main(["--values", values, "--svg", str(out)]) == 2
    assert out.read_text(encoding="utf-8") == "keep"
    assert rc.main(["--values", values, "--svg", str(out), "--force"]) == 0
    assert out.read_text(encoding="utf-8").startswith("<svg")
    assert rc.main(["--values", values, "--svg", str(tmp_path / "chart.txt")]) == 2


def test_script_uses_no_network_and_writes_only_the_picture():
    source = SCRIPT.read_text(encoding="utf-8")
    for word in ("urllib", "socket", "http.client", "requests", "subprocess", ".write_text("):
        assert word not in source
    assert source.count("handle.write(") == 1


def test_svg_shows_only_period_like_labels_and_carries_the_notes(tmp_path):
    numerators = [20, 22, 21, 23, 20, 22, 21, 23, 20, 22, 41, 43, 40, 42]
    free_text = "period,numerator,denominator\n" + "\n".join(
        f"Jan{i} Invented Person seen,{n},60" for i, n in enumerate(numerators, 1)) + "\n"
    out = tmp_path / "a.svg"
    assert rc.main([write(tmp_path, free_text), "--svg", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert "Invented" not in text and "Inv" not in text
    assert "Fewer than 20 points" in text
    for label in ("2026-01", "Jan 2026", "W12", "Q1 2026", "M3", "3", "01/2026", "12-Jan"):
        assert rc.PERIOD_LABEL.match(label), label
    for label in ("Jan1 Invented Person seen", "Smith", "bed 4 north ward"):
        assert not rc.PERIOD_LABEL.match(label), label
    small = "period,numerator,denominator\n" + "\n".join(f"2026-{i:02d},{n},60" for i, n in enumerate(
        [3, 22, 21, 23, 20, 22, 21, 23, 20, 22, 41, 43, 40, 42], 1)) + "\n"
    out2 = tmp_path / "b.svg"
    assert rc.main([write(tmp_path, small), "--svg", str(out2), "--allow-small"]) == 0
    text2 = out2.read_text(encoding="utf-8")
    assert "small counts" in text2 and "2026-01" in text2


def test_svg_refuses_values_too_far_apart(tmp_path, capsys):
    out = tmp_path / "c.svg"
    values = ",".join(["1e308", "-1e308"] * 7)
    assert rc.main(["--values", values, "--svg", str(out)]) == 1
    assert not out.exists() or "nan" not in out.read_text(encoding="utf-8")


def test_too_few_points_still_draws_a_plain_chart_marked_as_unread(tmp_path, capsys):
    rows = "period,numerator,denominator\n" + "\n".join(f"2026-{i:02d},{n},60" for i, n in enumerate(
        [31, 29, 35, 33, 36, 30, 34, 37], 1)) + "\n"
    out = tmp_path / "early.svg"
    assert rc.main([write(tmp_path, rows), "--svg", str(out)]) == 1
    text = out.read_text(encoding="utf-8")
    assert "Too few points to read: 8 of 12" in text and "No reading yet" in text
    assert "Signal" not in text and "No signal" not in text
    assert "stroke-dasharray" not in text and ">median " not in text  # no median line to read by eye
    printed = capsys.readouterr().out
    assert "No reading." in printed and "plain chart was drawn" in printed
    assert "- Note:" in printed  # warnings are not lost when there is no reading


def test_process_measure_reads_high_performing_steps_with_a_note(tmp_path):
    rows = [(56, 60), (57, 61), (55, 60), (58, 62)] * 4
    path = write(tmp_path, proportion_csv(rows))
    with pytest.raises(rc.Refusal) as e:
        rc.read_csv(path)
    assert "--process-measure" in str(e.value)
    data = rc.read_csv(path, process_measure=True)
    assert len(data["values"]) == 16
    assert any("visits or steps done" in w for w in data["warnings"])
    person = write(tmp_path, "patient_name,numerator,denominator\nInvented Person,5,6\n")
    with pytest.raises(rc.Refusal):
        rc.read_csv(person, process_measure=True)


def test_html_page_holds_the_picture_and_no_script_or_link(tmp_path):
    data = tmp_path / "d.csv"
    data.write_text("period,value\n" + "".join(f"{i},{v}\n" for i, v in enumerate([20, 24, 19, 23, 21, 25, 18, 22, 26, 17, 27, 16, 28], 1)))
    page = tmp_path / "chart.html"
    assert rc.main([str(data), "--html", str(page), "--title", "Checklist <done>"]) == 0
    text = page.read_text(encoding="utf-8")
    assert text.startswith("<!DOCTYPE html>") and "<svg" in text and "</svg>" in text
    assert "Checklist &lt;done&gt;" in text
    low = text.lower()
    assert "<script" not in low and "href=" not in low and "src=" not in low and "<?xml" not in low
    assert rc.main([str(data), "--html", str(page)]) == 2  # will not replace a file without --force


def test_process_measure_does_not_cover_a_small_denominator(tmp_path, capsys):
    path = write(tmp_path, "period,events,visits\n" + "".join(f"2026-{i:02d},{n},{d}\n" for i, (n, d) in enumerate(
        [(2, 3), (1, 3), (3, 4), (2, 5)] * 4, 1)))
    with pytest.raises(rc.Refusal) as e:
        rc.read_csv(path, process_measure=True)
    assert "denominator under 11" in str(e.value)
    out = tmp_path / "c.svg"
    assert rc.main([path, "--process-measure", "--svg", str(out)]) == 1 and not out.exists()


def test_refusal_does_not_invite_the_assistant_to_bypass_it(tmp_path):
    path = write(tmp_path, proportion_csv([(56, 60), (57, 61), (55, 60), (58, 62)] * 4))
    with pytest.raises(rc.Refusal) as e:
        rc.read_csv(path)
    assert "Only if a person on the team confirms" in str(e.value)
    assert "run again with" not in str(e.value)


def test_process_note_puts_the_policy_sentence_where_the_picture_keeps_it(tmp_path):
    path = write(tmp_path, proportion_csv([(56, 60), (57, 61), (55, 60), (58, 62)] * 4))
    out = tmp_path / "c.svg"
    assert rc.main([path, "--process-measure", "--svg", str(out)]) == 0
    assert "Check your data policy before sharing outside the team" in out.read_text(encoding="utf-8")


def test_few_points_off_the_median_says_so_on_the_picture(tmp_path):
    out = tmp_path / "c.svg"
    assert rc.main(["--values", ",".join(["10"] * 12 + ["11", "9"]), "--svg", str(out)]) == 1
    assert "Too few points off the median to read" in out.read_text(encoding="utf-8")
