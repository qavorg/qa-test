"""Analyze web access and authentication logs from one or more files."""
import argparse
import json
import sys
from pathlib import Path

from log_config import ConfigurationError, read_config, source_path
from log_detection import detect
from log_records import parse_line
from log_report import display_text, report, text_report


class LogArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        """Escape untrusted argument text in usage errors written to stderr."""
        super().error(display_text(message))


def scan(files, clocks):
    """Scan each resolved input once, preserving its first name and row diagnostics."""
    events, diagnostics, problems = [], [], []
    lines = completed = 0
    seen = {}
    skipped = []
    for name in files:
        path = Path(name)
        try:
            key = source_path(name, strict=True)
            if key in seen:
                skipped.append({"path": name, "first_path": seen[key]})
                continue
            if path.is_dir():
                raise IsADirectoryError
            with path.open("rb") as stream:
                seen[key] = name
                context = clocks.get(key, {})
                for number, data in enumerate(stream, start=1):
                    lines += 1
                    try:
                        content = data[:-2] if data.endswith(b"\r\n") else data.removesuffix(b"\n")
                        raw = content.decode("utf-8-sig" if number == 1 else "utf-8")
                        event, problem = parse_line(name, number, raw, context)
                    except UnicodeDecodeError:
                        event, problem = None, {"category": "malformed"}
                    if event:
                        events.append(event)
                    if problem:
                        diagnostics.append({"ref": (name, number), **problem})
            completed += 1
        except OSError as exc:
            if isinstance(exc, IsADirectoryError):
                cause = "is_directory"
            elif isinstance(exc, FileNotFoundError):
                cause = "nonexistent"
            elif isinstance(exc, PermissionError):
                cause = "unreadable"
            else:
                cause = "read_error"
            problems.append({"path": name, "cause": cause})
    disposition = "complete"
    if problems:
        disposition = "partial" if completed or lines else "input_error"
    elif lines and not events:
        disposition = "no_recognizable_input"
    return events, lines, diagnostics, problems, disposition, skipped


def analyze(args):
    """Validate the invocation before scanning and detecting local and linked findings."""
    if not args.files:
        return report([], 0, [], ["at_least_one_input_required"], "usage_error", [], [])
    try:
        rules, clocks = read_config(args.config)
    except ConfigurationError as exc:
        return report([], 0, [], [exc.detail], "configuration_error", [], [])
    events, lines, diagnostics, problems, disposition, skipped = scan(args.files, clocks)
    local, related = detect(events, rules)
    return report(events, lines, diagnostics, problems, disposition, local, related, skipped)


def main():
    """Render the selected view and return the exit code for the scan disposition."""
    parser = LogArgumentParser(description=__doc__)
    parser.add_argument("files", metavar="FILE", nargs="*", help="one or more UTF-8 logs")
    parser.add_argument("--config", metavar="FILE", help="JSON with rules and per-input auth_clocks")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--detail", choices=("results", "summary", "full"), default="full",
                        help="text report detail (default: full). JSON always includes full details")
    args = parser.parse_args()
    if args.format == "json" and args.detail != "full":
        parser.error("--format json requires --detail full")
    result = analyze(args)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=True))
    else:
        for line in text_report(result, args.detail):
            print(line)
    if result["disposition"] == "complete":
        return 0
    return 2 if result["disposition"] in {"usage_error", "configuration_error"} else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
