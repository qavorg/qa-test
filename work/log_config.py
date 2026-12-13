"""Operator settings. Validate the entire configuration before scanning input."""
import json
import re
from datetime import timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


DEFAULTS = {
    "W-LOGIN": dict(method="POST", route="/login", status=401, optional_later_status=200, minimum=4, seconds=5),
    "W-ADMIN": dict(path_or_descendants="/admin", status=403, minimum=3, seconds=5),
    "W-PATHS": dict(minimum=7, seconds=1),
    "W-API": dict(method="POST", route_prefix="/api/", includes_status=429, minimum=5, seconds=1),
    "W-TRAVERSAL": {},
    "W-SQL": dict(sequences=["UNION SELECT", "DROP TABLE"], case_sensitive=False),
    "A-LOGIN": dict(minimum=4, seconds=5),
    "A-USERS": dict(minimum=3, seconds=5),
    "A-SUDO": dict(file_argument="/etc/shadow"),
    "X-LOGIN": dict(seconds=5),
    "X-PROBE": dict(seconds=5),
}


class ConfigurationError(ValueError):
    def __init__(self, setting, value):
        """Keep the original setting and value for the structured diagnostic."""
        self.detail = {"setting": setting, "value": value}
        super().__init__(f"Invalid configuration setting {setting}: {value!r}")


def fixed_offset(value):
    """Parse a signed HHMM or HH:MM offset with hours below 24."""
    match = re.fullmatch(r"([+-])(\d{2}):?(\d{2})", value)
    if not match:
        raise ValueError("expected a signed offset")
    sign, hours, minutes = match.groups()
    if int(hours) > 23 or int(minutes) >= 60:
        raise ValueError("offset out of range")
    delta = timedelta(hours=int(hours), minutes=int(minutes))
    return timezone(delta if sign == "+" else -delta)


def parse_zone(value):
    """Resolve UTC, a fixed offset or an IANA zone with its transition history."""
    if value == "UTC":
        return timezone.utc
    if isinstance(value, str) and value.startswith(("+", "-")):
        return fixed_offset(value)
    return ZoneInfo(value)


def mapping(name, value, allowed=None):
    """Require an object and report the first key outside the optional allowlist."""
    if not isinstance(value, dict):
        raise ConfigurationError(name, value)
    if allowed is not None:
        for key in value:
            if key not in allowed:
                raise ConfigurationError(key, value[key])
    return value


def validate_clock(clock):
    """Validate supplied clock fields, allowing missing year or zone context."""
    mapping("clock", clock, {"year", "zone", "authoritative_offset_by_line"})
    if "year" in clock and (type(clock["year"]) is not int or not 1 <= clock["year"] <= 9999):
        raise ConfigurationError("year", clock["year"])
    result = dict(clock)
    if "zone" in clock:
        try:
            result["tz"] = parse_zone(clock["zone"])
        except (ValueError, TypeError, ZoneInfoNotFoundError):
            raise ConfigurationError("zone", clock["zone"]) from None
    offsets = mapping("authoritative_offset_by_line", clock.get("authoritative_offset_by_line", {}))
    for line, value in offsets.items():
        try:
            if not re.fullmatch(r"[1-9][0-9]*", line):
                raise ValueError("invalid physical line")
            fixed_offset(value)
        except (TypeError, ValueError):
            raise ConfigurationError("authoritative_offset_by_line", {line: value}) from None
    return result


def source_path(name, *, strict):
    """Resolve input and clock aliases from the invocation directory."""
    try:
        return Path(name).resolve(strict=strict)
    except (ValueError, RuntimeError) as exc:
        # Older Python versions report symlink loops as RuntimeError.
        raise OSError("Invalid input path") from exc


def clock_settings(clock):
    """Compare clock settings independently of fixed-offset punctuation."""
    offsets = {line: fixed_offset(value) for line, value in clock.get("authoritative_offset_by_line", {}).items()}
    return clock.get("year"), clock.get("tz"), offsets


def read_config(path):
    """Overlay validated rule defaults and reject conflicting clocks for one path."""
    data = {}
    if path:
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            raise ConfigurationError("config", path) from None
    mapping("config", data, {"rules", "auth_clocks"})
    rules = {name: dict(settings, enabled=True) for name, settings in DEFAULTS.items()}
    for name, changes in mapping("rules", data.get("rules", {}), rules).items():
        settings = rules[name]
        for key, value in mapping(name, changes, settings).items():
            valid = type(value) is type(settings[key])
            if valid and key == "sequences":
                valid = bool(value) and all(isinstance(s, str) and s.split() for s in value)
            if valid and isinstance(value, str):
                valid = bool(value.strip())
            if valid and key == "minimum":
                valid = value >= 1
            if valid and key == "seconds":
                valid = value >= 0
            if valid and key in {"status", "includes_status", "optional_later_status"}:
                valid = 100 <= value <= 599
            if not valid:
                raise ConfigurationError(key, value)
            settings[key] = value
    clocks = {}
    names = {}
    for name, raw_clock in mapping("auth_clocks", data.get("auth_clocks", {})).items():
        clock = validate_clock(raw_clock)
        try:
            key = source_path(name, strict=False)
        except OSError:
            raise ConfigurationError("auth_clocks", name) from None
        if key in clocks:
            if clock_settings(clocks[key]) != clock_settings(clock):
                raise ConfigurationError("auth_clocks", {"conflicting_paths": [names[key], name]})
        else:
            clocks[key] = clock
            names[key] = name
    return rules, clocks
