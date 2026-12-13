"""Measure the foreground CLI on GNU/Linux and compare evidence with the frozen benchmark oracle."""
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

from workload_checks import check_output


WORK = Path(__file__).resolve().parents[1]
FIXTURE = WORK / "test-data/performance"


def main():
    """Measure only the foreground CLI on the two static, hash-verified workloads."""
    if not sys.platform.startswith("linux") or not Path("/usr/bin/time").is_file():
        raise SystemExit("Run under GNU/Linux with GNU time at /usr/bin/time.")
    oracle = json.loads((FIXTURE / "oracle.json").read_text())
    print(f"Linux {platform.release()}, Python {platform.python_version()}, JSON output")
    with tempfile.TemporaryDirectory() as temp:
        for size, spec in oracle["sizes"].items():
            folder = FIXTURE / size
            for name, digest in spec["sha256"].items():
                assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest
            timing = Path(temp) / "timing.txt"
            report = Path(temp) / "report.json"
            command = ["/usr/bin/time", "-f", "elapsed_seconds=%e peak_rss_KiB=%M", "-o", str(timing),
                       sys.executable, "-B", str(WORK / "analyze_logs.py"), "--config", "config.json", "--format", "json",
                       "webserver.log", "auth.log"]
            with report.open("wb") as stream:
                subprocess.run(command, cwd=folder, stdout=stream, check=True)
            result = json.loads(report.read_bytes())
            check_output(result, oracle, size)
            print(f"{size} lines | {result['event_count']} events | 4 verified findings | "
                  f"0 diagnostics | {timing.read_text().strip()}")


if __name__ == "__main__":
    main()
