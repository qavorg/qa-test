"""Verify the finite workload outputs as ordinary CLI correctness checks."""
import hashlib
import json

import pytest

from workload_checks import check_output


@pytest.mark.parametrize("size", ["1000", "10000"])
def test_workload_evidence(data_dir, run_json, size):
    """Check the accepted bytes and four findings without measuring runtime or memory."""
    fixture = data_dir / "performance"
    oracle = json.loads((fixture / "oracle.json").read_bytes())
    directory = fixture / size
    for name, digest in oracle["sizes"][size]["sha256"].items():
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest
    result = run_json(directory, "--config", "config.json", "webserver.log", "auth.log")
    assert result["skipped_inputs"] == []
    check_output(result, oracle, size)
