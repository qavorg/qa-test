"""Shared correctness checks for the two static workload sizes."""


def check_output(result, oracle, size):
    """Compare every event reference, local finding and shared window with the accepted workload oracle."""
    wanted = oracle["expected_at_each_size"]
    spec = oracle["sizes"][size]
    assert result["disposition"] == "complete"
    assert result["event_count"] == len(result["events"]) == result["lines"] == spec["recognizable_events"]
    assert result["malformed"] == result["unresolved"] == 0
    assert result["row_diagnostics"] == result["run_diagnostics"] == wanted["diagnostics"]
    assert result["finding_count"] == wanted["logical_findings"]
    serials = {(path, line): f"{tag}{line}" for tag, path in oracle["occurrences"].items()
               if tag in {"A", "W"} for line in range(1, spec["rows_per_file"] + 1)}
    assert {tuple(e["ref"]) for e in result["events"]} == serials.keys()
    times = {tuple(e["ref"]): e["utc"] for e in result["events"]}
    assert all(times.values())

    def check_members(item, expected):
        """Verify membership multiplicity and bounds for one evidence set."""
        refs = [tuple(ref) for ref in item["members"]]
        assert sorted(serials[r] for r in refs) == sorted(expected)
        assert item["bounds_utc"] == [min(times[r] for r in refs), max(times[r] for r in refs)]

    ids = {}
    local = {item["rule"]: item for item in result["local"]}
    assert len(result["local"]) == len(local) == len(wanted["local_findings"])
    for item in wanted["local_findings"]:
        actual = local[item["rule"]]
        ids[item["id"]] = actual["id"]
        assert actual["key"] == {k: item[k] for k in ("account", "source") if k in item}
        members = item.get("evidence") or spec[item["evidence_key_in_each_size"]]
        check_members(actual, members)
    assert len(result["cross"]) == len(wanted["cross_file_findings"]) == 1
    link = result["cross"][0]
    expected = wanted["cross_file_findings"][0]
    assert link["rule"] == expected["rule"] and link["key"] == {"source": expected["source"]}
    assert link["local_pair"] == [ids[i] for i in expected["pair"]]
    assert len(link["windows"]) == len(expected["maximal_windows"]) == 1
    check_members(link["windows"][0], expected["maximal_windows"][0])
