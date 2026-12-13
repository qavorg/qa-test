"""Regression cases for input identity, caller path spelling and per-file clocks."""
import json
import shutil

import pytest


SPELLINGS = [("relative", "relative"), ("relative", "absolute"), ("absolute", "relative"), ("relative", "dot")]


@pytest.fixture(params=SPELLINGS, ids=["repeat", "relative-first", "absolute-first", "dot-components"])
def repeated_input(request, tmp_path, data_dir):
    """Offer the same two physical rows under each supported pair of spellings."""
    path = tmp_path / "two.log"
    shutil.copyfile(data_dir / "regressions/aliases/two.log", path)
    (tmp_path / "sub").mkdir()
    names = {"relative": path.name, "absolute": str(path), "dot": "sub/../two.log"}
    first, later = request.param
    return tmp_path, names[first], names[later]


def test_duplicate_identity(repeated_input, run_json):
    """Two later arguments yield two notices, first-spelling evidence and zero findings."""
    cwd, first, later = repeated_input
    r = run_json(cwd, first, later, later)
    assert (r["lines"], r["event_count"], r["finding_count"]) == (2, 2, 0)
    assert r["skipped_inputs"] == [{"path": later, "first_path": first}] * 2
    assert r["run_diagnostics"] == []
    assert all(e["ref"][0] == first for e in r["events"])


@pytest.mark.parametrize("detail", ["results", "summary", "full"])
def test_duplicate_notice_in_every_view(repeated_input, run_text, detail):
    """Each text level identifies the first and skipped spellings."""
    cwd, first, later = repeated_input
    text = run_text(cwd, "--detail", detail, first, later)
    assert "Scan complete" in text and text.count("Skipped duplicate input:") == 1
    assert first.replace("\\", "\\\\") in text and later.replace("\\", "\\\\") in text


def test_identical_contents_in_distinct_files(tmp_path, data_dir, run_json):
    """Two distinct files with the same bytes legitimately reach the login threshold."""
    for name in ("two.log", "identical.log"):
        shutil.copyfile(data_dir / "regressions/aliases/two.log", tmp_path / name)
    r = run_json(tmp_path, "two.log", "identical.log")
    assert (r["lines"], r["finding_count"], r["skipped_inputs"]) == (4, 1, [])


@pytest.fixture
def auth_names(tmp_path, data_dir):
    """Stage baseline bytes and return relative and runtime-dependent absolute auth names."""
    for name in ("webserver.log", "auth.log"):
        shutil.copyfile(data_dir / "baseline" / name, tmp_path / name)
    return {"relative": "auth.log", "absolute": str(tmp_path / "auth.log")}


def write_clock_config(cwd, clocks):
    """Write configuration containing aliases tied to this temporary checkout."""
    (cwd / "config.json").write_text(json.dumps({"auth_clocks": clocks}), encoding="utf-8")


@pytest.mark.parametrize("declarations", [
    (("relative", "UTC"),),
    (("absolute", "UTC"),),
    (("relative", "UTC"), ("absolute", "+0000")),
], ids=["relative-UTC", "absolute-UTC", "equivalent-keys"])
@pytest.mark.parametrize("first_key,second_key", [("relative", "absolute"), ("absolute", "relative")])
def test_clock_spellings_preserve_joins(tmp_path, auth_names, run_json, declarations, first_key, second_key):
    """Equivalent fixed-offset and UTC declarations resolve both joins with either input order."""
    clocks = {auth_names[key]: {"year": 2025, "zone": zone} for key, zone in declarations}
    write_clock_config(tmp_path, clocks)
    first, second = auth_names[first_key], auth_names[second_key]
    r = run_json(tmp_path, "--config", "config.json", "webserver.log", first, second)
    assert (r["lines"], r["event_count"], r["finding_count"], r["unresolved"]) == (45, 44, 12, 0)
    assert {f["rule"] for f in r["cross"]} == {"X-LOGIN", "X-PROBE"}
    assert [e["utc"] for e in r["events"] if e["ref"] == [first, 1]] == ["2025-07-03T10:00:03Z"]
    assert r["skipped_inputs"] == [{"path": second, "first_path": first}]


@pytest.mark.parametrize("order", [("absolute", "relative"), ("relative", "absolute")])
def test_conflicting_clocks_fail_before_scanning(tmp_path, auth_names, run_json, order):
    """Both key orders must identify both conflicting path spellings before reading rows."""
    years = {"absolute": 2025, "relative": 2024}
    clocks = {auth_names[k]: {"year": years[k], "zone": "UTC"} for k in order}
    write_clock_config(tmp_path, clocks)
    r = run_json(tmp_path, "--config", "config.json", "auth.log", status=2)
    assert (r["disposition"], r["lines"]) == ("configuration_error", 0)
    assert set(r["run_diagnostics"][0]["value"]["conflicting_paths"]) == set(clocks)


def test_linked_directory_alias(linked_auth, data_dir, run_json):
    """Share the clock and scan through a directory alias while preserving the first name."""
    r = run_json(linked_auth, "--config", data_dir / "regressions/aliases/linked-clock.json",
                 "alias/auth.log", "real/auth.log")
    assert (r["lines"], r["unresolved"], r["finding_count"]) == (12, 0, 3)
    assert r["skipped_inputs"] == [{"path": "real/auth.log", "first_path": "alias/auth.log"}]
    assert all(e["ref"][0] == "alias/auth.log" for e in r["events"])


def test_operator_auth_clock(cases_dir, run_json):
    """The relocated operator config resolves all five auth events and the login finding."""
    directory = cases_dir / "manual/14-auth-only"
    r = run_json(directory, "--config", "auth-config.json", "14-auth-only.log")
    assert (r["event_count"], r["unresolved"]) == (5, 0)
    assert [e["utc"] for e in r["events"]] == [f"2025-07-03T10:00:0{i}Z" for i in range(1, 6)]
    assert [f["rule"] for f in r["local"]] == ["A-LOGIN"]


@pytest.mark.parametrize("spelling", ["relative", "absolute"])
def test_operator_two_failures_stay_below_threshold(cases_dir, run_json, spelling):
    """Repeating the supplied two-row file never fabricates a four-failure episode."""
    directory = cases_dir / "manual/15-two-login-failures"
    name = "15-two-login-failures.log"
    later = {"relative": name, "absolute": str(directory / name)}[spelling]
    r = run_json(directory, name, later)
    assert (r["lines"], r["event_count"], r["finding_count"]) == (2, 2, 0)
    assert r["skipped_inputs"] == [{"path": later, "first_path": name}]
