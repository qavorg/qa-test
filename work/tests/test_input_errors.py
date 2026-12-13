"""Operator-visible outcomes for partial, wholly rejected and invalid invocations."""
import shutil

import pytest


LEVELS = ("results", "summary", "full")


def test_missing_config_stops_before_scan(tmp_path, run_json):
    """An unavailable config prevents scanning even if an input is offered."""
    r = run_json(tmp_path, "--config", "config.json", "offered.log", status=2)
    assert (r["disposition"], r["lines"]) == ("configuration_error", 0)
    assert r["run_diagnostics"] == [{"setting": "config", "value": "config.json"}]


def test_operator_invalid_config(cases_dir, run_json):
    """Reject the operator's negative window before the valid input is read."""
    directory = cases_dir / "manual/04-valid-no-newline"
    r = run_json(directory, "--config", "invalid-config.json", "04-valid-no-newline.log", status=2)
    assert (r["disposition"], r["lines"]) == ("configuration_error", 0)
    assert r["run_diagnostics"] == [{"setting": "seconds", "value": -1}]


def test_nonexistent_operator_input(tmp_path, run_json):
    """A missing file is identified before any physical rows can be counted."""
    r = run_json(tmp_path, "not-present.log", status=1)
    assert (r["disposition"], r["lines"]) == ("input_error", 0)
    assert r["run_diagnostics"] == [{"path": "not-present.log", "cause": "nonexistent"}]


def test_operator_partial_with_finding(cases_dir, run_json):
    """Keep the supplied valid finding and rejected row when another input is absent."""
    directory = cases_dir / "manual/06-malformed-then-finding"
    r = run_json(directory, "06-malformed-then-finding.log", "not-present.log", status=1)
    assert (r["disposition"], r["lines"], r["event_count"], r["malformed"], r["finding_count"]) == ("partial", 2, 1, 1, 1)
    assert r["local"][0]["members"] == [["06-malformed-then-finding.log", 2]]


@pytest.mark.parametrize("detail", LEVELS)
def test_empty_input_completes(data_dir, run_text, detail):
    """A zero-byte file is a complete zero-finding scan in each view."""
    text = run_text(data_dir / "regressions/bad-rows", "--detail", detail, "empty.log")
    assert "Scan complete | 0 lines | 0 events | 0 findings" in text


@pytest.mark.parametrize("detail", LEVELS)
def test_partial_zero_findings_stays_partial(data_dir, run_text, detail):
    """An empty readable file plus a missing input gives partial status at all levels."""
    text = run_text(data_dir / "regressions/bad-rows", "--detail", detail, "empty.log", "absent.log", status=1)
    assert "Scan partial" in text and "0 findings" in text and "absent.log (nonexistent)" in text


@pytest.mark.parametrize("detail", ["results", "summary"])
def test_compact_rejected_ranges(data_dir, run_text, detail):
    """All rejected physical rows appear as exact per-file ranges in compact views."""
    text = run_text(data_dir / "regressions/bad-rows", "--detail", detail, "bad.log", "other.log", status=1)
    assert "Scan no_recognizable_input | 4 lines | 0 events" in text and "4 malformed" in text
    assert "bad.log:1-3" in text and "other.log:1" in text


def test_full_rejected_locations(data_dir, run_text):
    """Full output identifies each rejected row individually."""
    text = run_text(data_dir / "regressions/bad-rows", "bad.log", "other.log", status=1)
    assert "Scan no_recognizable_input | 4 lines | 0 events" in text and "4 malformed" in text
    assert all(f"bad.log:{n} malformed" in text for n in (1, 2, 3)) and "other.log:1" in text


@pytest.mark.parametrize("detail", LEVELS)
def test_input_path_display(data_dir, run_text, detail):
    """A tab in a missing input name is printable in every error view."""
    text = run_text(data_dir / "regressions/display", "--detail", detail, "missing\tname", status=1)
    assert r"missing\tname" in text
    assert all(c == "\n" or c.isprintable() for c in text)


@pytest.mark.parametrize("detail", LEVELS)
def test_config_display(data_dir, run_text, detail):
    """Escape controls in both an unknown setting name and its supplied value."""
    text = run_text(data_dir / "regressions/display", "--detail", detail, "--config", "invalid.json", "api.log", status=2)
    assert r"unknown\tkey" in text and r"value\u2028end" in text
    assert all(c == "\n" or c.isprintable() for c in text)


def test_partial_denied_text(cases_dir, tmp_path, read_denied, run_text):
    """A real denied read is visible alongside the three findings from readable auth input."""
    shutil.copytree(cases_dir / "input-errors/E3", tmp_path, dirs_exist_ok=True)
    with read_denied(tmp_path / "denied.log"):
        text = run_text(tmp_path, "--config", "config.json", "auth.log", "denied.log", status=1)
    assert all(term in text for term in ("Scan partial", "3 findings", "denied.log", "unreadable"))


def test_routine_controls_text(cases_dir, run_text):
    """The P2 human report distinguishes a complete scan with zero findings."""
    directory = cases_dir / "parsing/P2"
    text = run_text(directory, "--config", "config.json", "web.log", "auth.log")
    assert "Scan complete" in text and "0 findings" in text
