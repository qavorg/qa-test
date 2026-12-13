"""Parse supported access, SSH and sudo records while preserving physical provenance."""
import re
from dataclasses import dataclass
from datetime import datetime, timezone

from log_config import fixed_offset


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WEB = re.compile(r'(?P<source>\S+) \S+ \S+\s+(?:\[(?P<stamp>[^]]*)\]\s+)?'
                 r'"(?P<method>\S+) (?P<target>.+) HTTP/[\d.]+" (?P<status>\d{3}) (?P<size>\d+|-)')
AUTH = re.compile(r"(?:(?P<stamp>.*?)\s+)?(?P<host>\S+) (?:sshd\[(?P<pid>\d+)\]|sudo):\s*(?P<body>.*)")
LOGIN = re.compile(r"(Failed|Accepted) (\S+) for (invalid user )?(\S+) from (\S+) port (\d+) ssh2")
CLOSE = re.compile(r"Connection closed by (\S+) port (\d+) \[preauth\]")
SUDO = re.compile(r"(\S+)\s*:\s*TTY=(.*?)\s*;\s*PWD=(.*?)\s*;\s*USER=(.*?)\s*;\s*COMMAND=(.+)")


@dataclass(eq=False)
class Event:
    file: str
    line: int
    raw: str
    at: datetime | None
    fields: dict
    clock: dict

    @property
    def ref(self):
        """Identify the physical row using the input's first supplied spelling."""
        return (self.file, self.line)


def utc_text(at):
    """Render a resolved UTC instant to seconds, or return None for unknown time."""
    return at.isoformat(timespec="seconds").replace("+00:00", "Z") if at else None


def resolve_time(stamp, web, context, line):
    """Resolve offsets or source clocks, keeping ambiguous or missing times explicit."""
    clock = {"raw": stamp}
    if not web:
        clock.update({k: context[k] for k in ("year", "zone") if k in context})
    if not stamp:
        return None, clock, "missing_time"
    try:
        if web:
            parts = re.fullmatch(r"(\d{1,2})/([A-Za-z]{3})/(\d{4}):(\d\d):(\d\d):(\d\d) ([+-]\d{4})", stamp)
            if not parts:
                raise ValueError
            day, month, year, hour, minute, second, offset = parts.groups()
            wall = datetime(int(year), MONTHS.index(month)+1, int(day), int(hour), int(minute), int(second))
            clock["offset"] = offset
            return wall.replace(tzinfo=fixed_offset(offset)).astimezone(timezone.utc), clock, None
        parts = re.fullmatch(r"([A-Za-z]{3})\s+(\d{1,2}) (\d\d):(\d\d):(\d\d)", stamp)
        if not parts:
            raise ValueError
        month, day, hour, minute, second = parts.groups()
        # A leap year allows a yearless Feb 29 to await source context.
        wall = datetime(context.get("year", 2000), MONTHS.index(month)+1, int(day), int(hour), int(minute), int(second))
        if "year" not in context or "tz" not in context:
            return None, clock, "missing_context"
        zone = context["tz"]
        candidates = set()
        for fold in (0, 1):
            instant = wall.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
            if instant.astimezone(zone).replace(tzinfo=None) == wall:
                candidates.add(instant)
        offset = context.get("authoritative_offset_by_line", {}).get(str(line))
        if offset:
            clock["offset"] = offset
            candidates &= {wall.replace(tzinfo=fixed_offset(offset)).astimezone(timezone.utc)}
        if not candidates:
            raise ValueError
        if len(candidates) > 1:
            clock["utc_candidates"] = sorted(map(utc_text, candidates))
            return None, clock, "ambiguous_time"
        return candidates.pop(), clock, None
    except (ValueError, OverflowError):
        return None, clock, "invalid_time"


def auth_fields(match):
    """Extract SSH or sudo fields, leaving numeric tokens for row-level validation."""
    body, pid = match["body"], match["pid"]
    base = {"host": match["host"], "format": "auth"}
    if pid:
        fields = dict(base, pid=pid, account=None, source=None, method=None, invalid_user=False)
        login = LOGIN.fullmatch(body)
        if login:
            action, method, invalid, account, source, port = login.groups()
            return dict(fields, kind="failure" if action == "Failed" else "acceptance", method=method,
                        invalid_user=bool(invalid), account=account, source=source, port=port)
        closed = CLOSE.fullmatch(body)
        if closed:
            return dict(fields, kind="preauth_close", invalid_user=None, source=closed[1], port=closed[2])
    else:
        sudo = SUDO.fullmatch(body)
        if sudo:
            actor, tty, pwd, target_user, command = sudo.groups()
            return dict(base, kind="sudo", source=None, actor=actor, tty=tty, pwd=pwd,
                        target_user=target_user, command=command)
    return None


def parse_line(file, line, raw, context):
    """Parse a whole row, rejecting invalid integers while retaining untimed events."""
    match = WEB.fullmatch(raw)
    if match:
        fields = dict(format="web", kind="request", source=match["source"], method=match["method"],
                      target=match["target"], route=match["target"].partition("?")[0],
                      status=int(match["status"]), size=None if match["size"] == "-" else match["size"])
    else:
        match = AUTH.fullmatch(raw)
        fields = auth_fields(match) if match else None
    if fields is None:
        return None, {"category": "malformed"}
    for field in ("size", "pid", "port"):
        if fields.get(field) is not None:
            try:
                fields[field] = int(fields[field])
            except ValueError:
                return None, {"category": "malformed", "reason": "invalid_integer", "field": field}
    at, clock, problem = resolve_time(match["stamp"], fields["format"] == "web", context, line)
    return Event(file, line, raw, at, fields, clock), {"category": problem} if problem else None
