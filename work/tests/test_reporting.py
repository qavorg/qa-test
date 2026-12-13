"""Contracts for the results, summary and full views of the same findings."""
import json
import re

import pytest


ARGS = ("--config", "config.json", "webserver.log", "auth.log")
LEVELS = ("results", "summary", "full")


def headings(text):
    """Select physical finding headings without counting the by-rule totals."""
    return [s for s in text.splitlines() if re.match(r"^[AWX]-\w+ \(", s)]


def assert_printable(text):
    """Only renderer line breaks may be nonprinting."""
    assert all(char == "\n" or char.isprintable() for char in text)


@pytest.mark.parametrize("detail", LEVELS)
def test_counts_for_every_level(baseline_dir, run_text, detail):
    """All three views report the same finding breakdown and scan quality."""
    text = run_text(baseline_dir, "--detail", detail, *ARGS)
    assert "45 lines | 44 events | 12 findings (10 local, 2 cross-file)" in text
    assert "1 malformed | 0 unresolved" in text and "W-SQL=2" in text


def test_results_reports_totals_only(baseline_dir, run_text):
    """Results reports matched rules and diagnostic totals without finding headings."""
    text = run_text(baseline_dir, "--detail", "results", *ARGS)
    assert headings(text) == []
    assert "Row diagnostics: malformed=1" in text and "Investigate:" not in text


@pytest.mark.parametrize("detail", ["summary", "full"])
def test_labels_match_report_order(baseline_dir, run_text, run_json, detail):
    """Each local finding and linked pair keeps its JSON label and display order."""
    report = run_json(baseline_dir, *ARGS)
    text = run_text(baseline_dir, "--detail", detail, *ARGS)
    labels = [f"{i['rule']} ({i['id']})" for i in report["local"]]
    labels += [f"{i['rule']} ({' + '.join(i['local_pair'])})" for i in report["cross"]]
    assert len(headings(text)) == len(labels) == 12
    assert all(line.startswith(label + " ") for line, label in zip(headings(text), labels))


def test_summary_one_line_per_finding(baseline_dir, run_text):
    """Summary has exactly twelve single-line observations between totals and diagnostics."""
    text = run_text(baseline_dir, "--detail", "summary", *ARGS)
    lines = text.splitlines()
    assert lines[2:-1] == headings(text)
    assert len(lines[2:-1]) == 12 and all(" | " in line for line in lines[2:-1])
    assert lines[-1] == "Row diagnostics: malformed=1" and "Investigate:" not in text


def test_full_includes_windows_and_investigation(baseline_dir, run_text):
    """Full text exposes both joins' cited windows, twelve next steps and the rejected row."""
    text = run_text(baseline_dir, "--detail", "full", *ARGS)
    assert text.count("Investigate:") == 12 and "webserver.log:26 malformed" in text
    for rule, web, auth in [("X-LOGIN", range(3, 8), range(1, 6)), ("X-PROBE", range(9, 13), range(6, 9))]:
        section = text.split("\n" + rule + " (", 1)[1].split("Investigate:", 1)[0]
        assert set(map(int, re.findall(r"webserver\.log:(\d+)", section))) == set(web)
        assert set(map(int, re.findall(r"auth\.log:(\d+)", section))) == set(auth)


@pytest.mark.parametrize("format_args", [(), ("--format", "json")], ids=["text", "json"])
def test_full_is_default(baseline_dir, run_cli, format_args):
    """Default and explicit full are byte-identical in each supported format."""
    default = run_cli(baseline_dir, *format_args, *ARGS)
    full = run_cli(baseline_dir, *format_args, "--detail", "full", *ARGS)
    assert default.returncode == full.returncode == 0
    assert default.stderr == full.stderr == b""
    assert default.stdout == full.stdout


@pytest.mark.parametrize("detail", ["results", "summary"])
def test_json_rejects_compact_detail(baseline_dir, run_cli, detail):
    """Compact detail with machine-readable output diagnoses invalid usage."""
    proc = run_cli(baseline_dir, "--format", "json", "--detail", detail, *ARGS)
    assert proc.returncode == 2 and b"--format json requires --detail full" in proc.stderr


def test_investigative_wording(baseline_dir, run_json):
    """SQL, sudo and linked login findings describe the evidence and a specific follow-up."""
    r = run_json(baseline_dir, *ARGS)
    sql = next(f for f in r["local"] if f["rule"] == "W-SQL" and ["webserver.log", 14] in f["members"])
    sudo = next(f for f in r["local"] if f["rule"] == "A-SUDO")
    login = next(f for f in r["cross"] if f["rule"] == "X-LOGIN")
    assert "sql" in sql["reason"].lower() and "application" in sql["follow_up"].lower()
    assert "sensitive file" in sudo["reason"] and "authorization" in sudo["follow_up"]
    assert "HTTP 200" in login["reason"] and "SSH accepted password" in login["reason"]
    assert "application" in login["follow_up"] and "SSH" in login["follow_up"]


SAMPLES = ("10-terminal-control", "21-api-route-color", "22-api-route-bell", "23-api-route-clean")


@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.parametrize("detail", LEVELS)
def test_operator_samples_printable(cases_dir, run_text, name, detail):
    """Both control and clean operator samples render safely at every detail level."""
    text = run_text(cases_dir / "manual" / name, "--detail", detail, name + ".log")
    assert_printable(text)


@pytest.mark.parametrize("name,code", [(SAMPLES[0], 27), (SAMPLES[1], 27), (SAMPLES[2], 7)])
@pytest.mark.parametrize("detail", ["summary", "full"])
def test_control_in_attribution_visible(cases_dir, run_text, name, code, detail):
    """Escaped control characters remain visible when finding attribution is printed."""
    directory = cases_dir / "manual" / name
    assert bytes([code]) in (directory / (name + ".log")).read_bytes()
    text = run_text(directory, "--detail", detail, name + ".log")
    assert ascii(chr(code))[1:-1] in headings(text)[0]


@pytest.mark.parametrize("name", SAMPLES)
def test_operator_json_preserves_bytes(cases_dir, run_text, name):
    """Serialized JSON is printable and decoding restores each original raw row."""
    directory = cases_dir / "manual" / name
    filename = name + ".log"
    encoded = run_text(directory, "--format", "json", filename)
    assert_printable(encoded)
    originals = (directory / filename).read_bytes().decode("utf-8-sig").splitlines()
    assert [e["raw"] for e in json.loads(encoded)["events"]] == originals


def test_control_rich_field_roundtrip(data_dir, run_json):
    """The JSON record and attribution retain the original printable and control characters."""
    directory = data_dir / "regressions/display"
    raw = (directory / "api.log").read_bytes().decode().removesuffix("\n")
    route = raw.split('"POST ')[1].split(" HTTP/")[0]
    report = run_json(directory, "--config", "config.json", "api.log")
    assert report["events"][0]["raw"] == raw and report["local"][0]["key"]["route"] == route


@pytest.mark.parametrize("detail,count", [("results", 0), ("summary", 1), ("full", 1)])
def test_control_rich_text(data_dir, run_text, detail, count):
    """A control-rich route cannot add physical finding headings in any view."""
    text = run_text(data_dir / "regressions/display", "--detail", detail, "--config", "config.json", "api.log")
    assert_printable(text)
    assert len(headings(text)) == count


@pytest.mark.parametrize("detail,truncated", [("summary", True), ("full", False)])
def test_attribution_escaping_and_length(data_dir, run_text, detail, truncated):
    """Distinguish literal escapes, keep printable Unicode and truncate only the summary."""
    text = run_text(data_dir / "regressions/display", "--detail", detail, "--config", "config.json", "api.log")
    line, = headings(text)
    assert r"café\tunit\\t\r\x7f\x85\u2028\u2029\u2066" in line
    assert ("..." in line) == truncated
    assert ("z" * 90 in line) != truncated
