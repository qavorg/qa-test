"""Evaluate the fixed rule families using the operator's settings."""
import re
import shlex
from collections import defaultdict
from dataclasses import dataclass

from log_records import Event


GROUP_KEYS = {
    "W-LOGIN": ("source",), "W-ADMIN": ("source",), "W-PATHS": ("source",),
    "W-API": ("source", "route"), "A-LOGIN": ("source", "account"), "A-USERS": ("source",),
}
JOINS = {"X-LOGIN": ("W-LOGIN", "A-LOGIN"), "X-PROBE": ("W-ADMIN", "A-USERS")}


@dataclass
class Finding:
    rule: str
    key: dict
    triggers: set[Event]
    members: set[Event]


@dataclass
class Relationship:
    rule: str
    left: Finding
    right: Finding
    windows: list


def timed_role(rule, fields, cfg):
    """Select grouping candidates and distinguish triggers from optional evidence."""
    kind = fields["kind"]
    if rule == "A-LOGIN":
        return {"failure": "trigger", "acceptance": "follow"}.get(kind)
    if rule == "A-USERS":
        if kind == "failure" and fields["invalid_user"]:
            return "trigger"
        return None
    if kind != "request":
        return None
    route, status = fields["route"], fields["status"]
    if rule == "W-LOGIN" and fields["method"] == cfg["method"] and route == cfg["route"]:
        if status == cfg["status"]:
            return "trigger"
        if status == cfg["optional_later_status"]:
            return "follow"
    if rule == "W-ADMIN" and status == cfg["status"]:
        prefix = cfg["path_or_descendants"].rstrip("/")
        if route == prefix or route.startswith(prefix + "/"):
            return "trigger"
    if rule == "W-PATHS":
        return "trigger"
    if rule == "W-API" and fields["method"] == cfg["method"] and route.startswith(cfg["route_prefix"]):
        return "trigger"
    return None


def intervals(rows, seconds):
    """Yield the largest inclusive interval beginning at each distinct event time."""
    ordered = sorted(rows, key=lambda e: (e.at, e.ref))
    end = 0
    for start, first in enumerate(ordered):
        if start and first.at == ordered[start - 1].at:
            continue
        while end < len(ordered) and (ordered[end].at - first.at).total_seconds() <= seconds:
            end += 1
        yield ordered[start:end]


def qualifying_windows(rule, rows, triggers, cfg):
    """Yield threshold-matching triggers and follow-ups strictly after the threshold."""
    for window in intervals(rows, cfg["seconds"]):
        contributing = [e for e in window if e in triggers]
        minimum = cfg["minimum"]
        if len(contributing) < minimum:
            continue
        if rule == "W-PATHS" and len({e.fields["route"] for e in contributing}) < minimum:
            continue
        if rule == "A-USERS" and len({e.fields["account"] for e in contributing}) < minimum:
            continue
        if rule == "W-API" and not any(e.fields["status"] == cfg["includes_status"] for e in contributing):
            continue
        required_at = contributing[minimum - 1].at
        evidence = {e for e in window if e in triggers or e.at > required_at}
        yield set(contributing), evidence


def timed_findings(rule, events, cfg):
    """Group resolved events by rule key and merge windows sharing a trigger."""
    keys = GROUP_KEYS[rule]
    groups = defaultdict(list)
    triggers = set()
    for event in events:
        if event.at is None:
            continue
        role = timed_role(rule, event.fields, cfg)
        if role:
            groups[tuple(event.fields[k] for k in keys)].append(event)
            if role == "trigger":
                triggers.add(event)
    for values, rows in groups.items():
        current = None
        for hits, evidence in qualifying_windows(rule, rows, triggers, cfg):
            # In start-time order, a shared trigger can connect only the last open group.
            if current is None or current.triggers.isdisjoint(hits):
                if current:
                    yield current
                current = Finding(rule, dict(zip(keys, values)), hits, evidence)
            else:
                current.triggers.update(hits)
                current.members.update(evidence)
        if current:
            yield current


def record_findings(events, rules):
    """Check individual web targets and sudo arguments even when time is unresolved."""
    sql = rules["W-SQL"]
    patterns = [re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, s.split())) + r"(?!\w)",
                           0 if sql["case_sensitive"] else re.IGNORECASE) for s in sql["sequences"]]
    for event in events:
        fields = event.fields
        if fields["kind"] == "request":
            key = {"source": fields["source"]}
            if rules["W-TRAVERSAL"]["enabled"] and ".." in fields["route"].split("/"):
                yield Finding("W-TRAVERSAL", key, {event}, {event})
            if sql["enabled"] and any(p.search(fields["target"]) for p in patterns):
                yield Finding("W-SQL", key, {event}, {event})
        if fields["kind"] == "sudo" and rules["A-SUDO"]["enabled"]:
            try:
                arguments = shlex.split(fields["command"])
            except ValueError:
                arguments = fields["command"].split()
            if rules["A-SUDO"]["file_argument"] in arguments[1:]:
                yield Finding("A-SUDO", {"actor": fields["actor"]}, {event}, {event})


def eligible_members(group, window, settings):
    """Keep local evidence only where its predicate still holds inside the shared window."""
    rows = group.members & window
    eligible = set()
    if len(group.triggers & rows) >= settings["minimum"]:
        for _, evidence in qualifying_windows(group.rule, rows, group.triggers, settings):
            eligible.update(evidence)
    return eligible


def common_windows(left, right, optional, seconds, rules):
    """Keep maximal shared evidence sets where both local rules qualify independently."""
    maximal = []
    pool = left.members | right.members | optional
    for rows in intervals(pool, seconds):
        window = set(rows)
        lhs = eligible_members(left, window, rules[left.rule])
        if not lhs:
            continue
        rhs = eligible_members(right, window, rules[right.rule])
        if rhs:
            evidence = lhs | rhs | (optional & window)
            if any(evidence <= known for known in maximal):
                continue
            maximal = [known for known in maximal if not known < evidence]
            maximal.append(evidence)
    return maximal


def detect(events, rules):
    """Evaluate enabled rules and join compatible web and auth findings by source."""
    local = list(record_findings(events, rules))
    for rule in GROUP_KEYS:
        if rules[rule]["enabled"]:
            local.extend(timed_findings(rule, events, rules[rule]))
    by_source = defaultdict(lambda: defaultdict(list))
    for finding in local:
        if "source" in finding.key:
            by_source[finding.key["source"]][finding.rule].append(finding)

    related = []
    for groups in by_source.values():
        for rule, (web, auth) in JOINS.items():
            if not rules[rule]["enabled"]:
                continue
            optional = set()
            if rule == "X-PROBE":
                optional = {e for f in groups["W-TRAVERSAL"] for e in f.members if e.at}
            for left in groups[web]:
                for right in groups[auth]:
                    windows = common_windows(left, right, optional, rules[rule]["seconds"], rules)
                    if windows:
                        related.append(Relationship(rule, left, right, windows))
    return local, related
