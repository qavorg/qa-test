"""Focused field, clock provenance and boundary checks supplement static scan cases."""
import json
from collections import Counter

import pytest


BASE_ARGS = ("--config", "config.json", "webserver.log", "auth.log")


def test_baseline_parsed_fields(baseline_dir, run_json):
    """Match observed HTTP counts, complete request targets and all labeled auth fields."""
    expected = json.loads((baseline_dir / "expected.json").read_bytes())["parsed_fields"]
    events = run_json(baseline_dir, *BASE_ARGS)["events"]
    web = [event for event in events if event["format"] == "web"]
    auth = [event for event in events if event["format"] == "auth"]
    assert len({e["source"] for e in web}) == expected["web"]["distinct_sources"]
    assert Counter(e["method"] for e in web) == expected["web"]["method_counts"]
    assert Counter(str(e["status"]) for e in web) == expected["web"]["status_counts"]
    targets = {str(e["ref"][1]): e["target"] for e in web}
    for line, target in expected["web"]["complete_request_targets"].items():
        assert targets[line] == target
    assert {e["host"] for e in auth} == {expected["auth"]["host_for_all"]}
    assert len({e["source"] for e in auth if e["source"]}) == expected["auth"]["distinct_sources"]
    by_line = {e["ref"][1]: e for e in auth}
    for kind in ("ssh", "sudo"):
        fields = expected["auth"][kind + "_columns"][1:]
        for line, *values in expected["auth"][kind + "_rows"]:
            assert [by_line[line][field] for field in fields] == values


@pytest.mark.parametrize("name", ["T1-2024", "T1-2025"])
def test_auth_clock_provenance(cases_dir, run_json, name):
    """Each auth event retains the source-supplied year and zone."""
    directory = cases_dir / "clocks" / name
    clocks = json.loads((directory / "config.json").read_bytes())["auth_clocks"]
    for event in run_json(directory, "--config", "config.json", "auth.log")["events"]:
        assert {k: event["clock"][k] for k in ("year", "zone")} == clocks[event["ref"][0]]


def test_ambiguous_time_candidates(cases_dir, run_json):
    """A repeated wall time exposes both UTC candidates."""
    directory = cases_dir / "clocks/T7-ambiguous"
    expected = json.loads((directory / "expected.json").read_bytes())
    report = run_json(directory, "--config", "config.json", "auth.log")
    assert report["events"][0]["clock"]["utc_candidates"] == expected["utc_candidates"]["auth.log:1"]


def test_explicit_offset_resolves_fold(cases_dir, run_json):
    """A per-row offset selects the later UTC candidate."""
    directory = cases_dir / "clocks/T7-offset"
    expected = json.loads((directory / "expected.json").read_bytes())
    report = run_json(directory, "--config", "config.json", "auth.log")
    assert report["events"][0]["utc"] == expected["event_utc"]["auth.log:1"]


def test_wider_join_window(cases_dir, run_json):
    """An eleven-second common window includes both qualifying C5 sequences."""
    report = run_json(cases_dir / "correlations/C5", "--config", "wide.json", "web.log", "auth.log")
    link, = report["cross"]
    evidence, = link["windows"]
    assert sorted(evidence["members"]) == sorted(e["ref"] for e in report["events"])


DECIMALS = [("web-size", "size"), ("ssh-pid", "pid"), ("failed-port", "port"),
            ("accepted-port", "port"), ("closed-port", "port")]


@pytest.mark.parametrize("case,field", DECIMALS)
def test_decimal_boundary_files(data_dir, run_json, case, field):
    """A 640-digit field survives and a 641-digit field rejects only its physical row."""
    directory = data_dir / "regressions/decimal" / case
    result = run_json(directory, "--config", "../config.json", "input.log", "next.log",
                      python_options=("-X", "int_max_str_digits=640"))
    assert result["disposition"] == "complete"
    assert (result["lines"], result["event_count"], result["malformed"]) == (4, 3, 1)
    assert [e["ref"] for e in result["events"]] == [["input.log", 1], ["input.log", 3], ["next.log", 1]]
    assert str(result["events"][0][field]) == "1" * 640
    assert result["row_diagnostics"] == [
        {"ref": ["input.log", 2], "category": "malformed", "reason": "invalid_integer", "field": field}
    ]


@pytest.mark.parametrize("case,field", DECIMALS)
@pytest.mark.parametrize("detail", ["results", "summary", "full"])
def test_bounded_numeric_diagnostic(data_dir, run_text, case, field, detail):
    """Every view names the rejected field without echoing the large numeric token."""
    text = run_text(data_dir / "regressions/decimal" / case, "--config", "../config.json",
                    "--detail", detail, "input.log", python_options=("-X", "int_max_str_digits=640"))
    assert f"invalid_integer: {field}" in text and "1" * 50 not in text


def test_data_carriage_return_survives(data_dir, run_json):
    """Preserve a data carriage return before a CRLF terminator and at end of file."""
    events = run_json(data_dir / "regressions/display", "auth.log")["events"]
    raw = b"Jul  3 10:00:00 host sudo: reviewer : TTY=tty ; PWD=/ ; USER=root ; COMMAND=echo review\r"
    assert [e["raw"] for e in events] == [raw.decode()] * 2
    assert all(e["command"] == "echo review\r" for e in events)
