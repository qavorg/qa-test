"""Compare static cases with physical evidence and independent expected outcomes."""
import hashlib
import json


def physical_ref(pair):
    """Represent one 1-based report reference as the file:line used in a case."""
    filename, line = pair
    assert type(line) is int and line >= 1
    return f"{filename}:{line}"


def ordered(items):
    """Ignore presentation order while retaining every occurrence for pytest diffs."""
    return sorted(items, key=lambda item: json.dumps(item, sort_keys=True))


def window(record):
    """Compare exact membership and UTC bounds for one local or shared window."""
    return {"members": sorted(record["members"]), "bounds_utc": record["bounds_utc"]}


def local_findings(records):
    """Resolve report-local IDs to comparable finding content."""
    indexed = {f["id"]: {"rule": f["rule"], "key": f["key"], **window(f)} for f in records}
    assert len(indexed) == len(records)
    return indexed


def relationships(records, locals_by_id):
    """Identify both local endpoints and keep each distinct evidence window intact."""
    result = []
    for link in records:
        left, right = [locals_by_id[key] for key in link["local_pair"]]
        assert left["key"]["source"] == right["key"]["source"]
        result.append({"rule": link["rule"], "local_pair": [left, right],
                       "windows": ordered([window(w) for w in link["windows"]])})
    return ordered(result)


def assert_findings(report, expected):
    """Compare logical findings independently of their display order and assigned IDs."""
    for finding in report["local"] + report["cross"]:
        assert finding["key"] and finding["reason"].strip() and finding["follow_up"].strip()
    local = [dict(f, members=list(map(physical_ref, f["members"]))) for f in report["local"]]
    actual_ids = local_findings(local)
    wanted_ids = local_findings(expected["local"])
    assert ordered(actual_ids.values()) == ordered(wanted_ids.values())
    links = []
    for link in report["cross"]:
        left = actual_ids[link["local_pair"][0]]
        assert link["key"] == {"source": left["key"]["source"]}
        windows = [dict(w, members=list(map(physical_ref, w["members"]))) for w in link["windows"]]
        links.append(dict(link, windows=windows))
    assert relationships(links, actual_ids) == relationships(expected["cross"], wanted_ids)
    cited = {r for f in local for r in f["members"]}
    cited.update(r for link in links for w in link["windows"] for r in w["members"])
    return cited


def assert_physical_rows(case_path, report, expected, cited):
    """Trace raw event text and all cited, rejected and uncited rows to original bytes."""
    events = {physical_ref(e["ref"]): e for e in report["events"]}
    assert len(events) == len(report["events"]) == report["event_count"]
    assert {ref: e["utc"] for ref, e in events.items()} == expected["event_utc"]
    diagnostics = [dict(d, ref=physical_ref(d["ref"])) for d in report["row_diagnostics"]]
    assert ordered(diagnostics) == ordered(expected["row_diagnostics"])
    observed = events.keys() | {d["ref"] for d in diagnostics}
    assert len(observed) == report["lines"]
    assert cited <= events.keys()
    assert sorted(observed - cited) == sorted(expected["uncited"])
    physical = set()
    for filename, digest in expected["sha256"].items():
        path = case_path / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, filename
        with path.open("rb") as stream:
            for number, line in enumerate(stream, 1):
                ref = f"{filename}:{number}"
                physical.add(ref)
                if ref in events:
                    content = line[:-2] if line.endswith(b"\r\n") else line.removesuffix(b"\n")
                    assert events[ref]["raw"] == content.decode("utf-8-sig" if number == 1 else "utf-8"), ref
    assert observed <= physical


def test_case(case_path, case_cwd, expected, run_json):
    """Run the case once and compare its outcome, evidence and physical records."""
    report = run_json(case_cwd, *expected["args"], status=expected["exit_code"])
    assert {key: report[key] for key in expected["summary"]} == expected["summary"]
    assert report["run_diagnostics"] == expected["run_diagnostics"]
    assert report["skipped_inputs"] == []
    cited = assert_findings(report, expected)
    assert_physical_rows(case_path, report, expected, cited)


def test_required_case_inventory(data_dir, cases_dir):
    """Keep the original and operator scenarios discoverable as new cases are added."""
    required = set((data_dir / "required-cases.txt").read_text(encoding="utf-8").splitlines())
    folders = [p for p in cases_dir.glob("*/*") if p.is_dir()]
    present = {p.relative_to(cases_dir).as_posix() for p in folders}
    assert required <= present, sorted(required - present)
    assert len({p.name for p in folders}) == len(folders), "Each case needs a unique pytest ID"
