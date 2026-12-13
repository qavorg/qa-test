"""Build a single analyst report and render its human-readable view."""
from collections import Counter

from log_records import utc_text


ADVICE = {
    "W-LOGIN": ("Web login requests matched the configured failure status.", "Check the application authentication audit for the login outcome."),
    "W-ADMIN": ("Admin-path requests matched the configured response status.", "Check whether this source needs administrative access."),
    "W-PATHS": ("The source requested distinct paths inside the configured window.", "Compare the path sequence with expected monitoring traffic."),
    "W-API": ("An API request burst includes the configured response status.", "Check the caller and the rate-limit policy for this route."),
    "W-TRAVERSAL": ("The request path contains a parent-directory segment.", "Inspect the route and application response logs for the disposition."),
    "W-SQL": ("The request target contains a configured SQL word sequence.", "Inspect the application's handling of this request."),
    "A-LOGIN": ("Repeated SSH failures for the same source and account.", "Verify the authentication activity with the account owner."),
    "A-USERS": ("SSH failures cite distinct invalid accounts within the window.", "Check further authentication activity from this source."),
    "A-SUDO": ("The sudo command references the configured sensitive file.", "Verify the operator's authorization to access the file."),
    "X-LOGIN": ("The source meets both web and SSH login failure thresholds in a shared interval.", "Reconcile the SSH authentication log with the application login audit."),
    "X-PROBE": ("Matching admin-path requests and distinct invalid SSH accounts share a source and interval.", "Review admin access together with the invalid-account attempts."),
}


def evidence(members):
    """Sort physical references and bound the resolved times, if any."""
    times = [e.at for e in members if e.at]
    return {"members": sorted(e.ref for e in members),
            "bounds_utc": [utc_text(min(times)), utc_text(max(times))] if times else [None, None]}


def login_details(events):
    """Describe later HTTP responses and observed SSH acceptance separately."""
    details = []
    statuses = sorted({e.fields["status"] for e in events if e.fields["kind"] == "request"})
    if statuses:
        details.append("Later web response: HTTP " + ", ".join(map(str, statuses)) + ".")
    methods = sorted({e.fields["method"] for e in events if e.fields["kind"] == "acceptance"})
    if methods:
        details.append("SSH accepted " + ", ".join(methods) + " authentication.")
    return " ".join(details)


def finding_record(rule, key, followups):
    """Attach the rule's reason and investigation step, including observed follow-ups."""
    reason, follow_up = ADVICE[rule]
    detail = login_details(followups)
    return dict(rule=rule, key=key, reason=" ".join(filter(None, (reason, detail))), follow_up=follow_up)


def report(events, lines, diagnostics, problems, disposition, local, related, skipped=()):
    """Build the complete result and assign local IDs before naming linked pairs."""
    output = {"disposition": disposition, "lines": lines, "event_count": len(events),
              "malformed": sum(d["category"] == "malformed" for d in diagnostics),
              "unresolved": sum(e.at is None for e in events),
              "finding_count": len(local) + len(related), "row_diagnostics": diagnostics,
              "run_diagnostics": problems, "skipped_inputs": list(skipped), "events": [], "local": [], "cross": []}
    for e in events:
        output["events"].append(dict(ref=e.ref, raw=e.raw, utc=utc_text(e.at), clock=e.clock, **e.fields))
    ids = {}
    local = sorted(local, key=lambda g: (g.rule, min(e.ref for e in g.members)))
    for index, group in enumerate(local, start=1):
        ids[id(group)] = f"L{index}"
        item = finding_record(group.rule, group.key, group.members - group.triggers)
        output["local"].append(dict(item, id=ids[id(group)], **evidence(group.members)))
    for link in related:
        members = set.union(*link.windows)
        follows = members & ((link.left.members - link.left.triggers) | (link.right.members - link.right.triggers))
        item = finding_record(link.rule, {"source": link.left.key["source"]}, follows)
        output["cross"].append(dict(item, local_pair=[ids[id(link.left)], ids[id(link.right)]],
                                    windows=[evidence(window) for window in link.windows]))
    output["cross"].sort(key=lambda link: (link["rule"], link["local_pair"]))
    return output


def display_text(value, limit=None):
    """Escape controls and literal backslashes, optionally bounding a summary field."""
    parts = []
    length = 0
    for char in value:
        if char == "\\":
            piece = "\\\\"
        elif char.isprintable():
            piece = char
        else:
            piece = ascii(char)[1:-1]
        if limit is not None and length + len(piece) > limit:
            return "".join(parts) + "..."
        parts.append(piece)
        length += len(piece)
    return "".join(parts)


def diagnostic_label(diagnostic):
    """Include the field for numeric errors while keeping ordinary categories short."""
    if diagnostic.get("reason") == "invalid_integer":
        return f"malformed (invalid_integer: {diagnostic['field']})"
    return diagnostic["category"]


def diagnostic_lines(result, detail):
    """Summarize row errors in compact views and always identify skipped or failed inputs."""
    rows = result["row_diagnostics"]
    if detail == "full":
        for row in rows:
            name, number = row["ref"]
            yield f"Diagnostic: {display_text(name)}:{number} {diagnostic_label(row)}"
    elif rows:
        counts = Counter(map(diagnostic_label, rows))
        yield "Row diagnostics: " + ", ".join(f"{key}={counts[key]}" for key in sorted(counts))
        if result["event_count"] == 0:
            # Every observed row was rejected, so each file contributes one contiguous prefix.
            for name, count in Counter(row["ref"][0] for row in rows).items():
                span = "1" if count == 1 else f"1-{count}"
                yield f"Rejected: {display_text(name)}:{span}"
    for duplicate in result["skipped_inputs"]:
        yield f"Skipped duplicate input: {display_text(duplicate['path'])} (first input: {display_text(duplicate['first_path'])})"
    for d in result["run_diagnostics"]:
        if d == "at_least_one_input_required":
            yield "Usage: supply at least one input file. See --help."
        elif "setting" in d:
            # repr escapes controls and backslashes recursively for JSON-compatible values.
            yield f"Configuration error: {display_text(d['setting'])} = {d['value']!r}"
        else:
            yield f"Input error: {display_text(d['path'])} ({d['cause']})"


def finding_lines(item, detail):
    """Render bounded one-line attribution or every evidence window for one finding."""
    limit = 64 if detail == "summary" else None
    attribution = " ".join(f"{key}={display_text(value, limit)}" for key, value in item["key"].items())
    label = item.get("id") or " + ".join(item["local_pair"])
    heading = f"{item['rule']} ({label}) {attribution}"
    if detail == "summary":
        if "windows" in item:
            extent = f"shared windows={len(item['windows'])}"
        else:
            extent = f"evidence rows={len(item['members'])}"
        yield f"{heading} | {ADVICE[item['rule']][0]} | {extent}"
        return
    yield "\n" + heading
    yield display_text(item["reason"])
    for window in item.get("windows", [item]):
        begin, end = window["bounds_utc"]
        span = f"{begin} to {end}" if begin else "unresolved time"
        refs = ", ".join(f"{display_text(file)}:{line}" for file, line in window["members"])
        yield f"  {span} | {refs}"
    yield f"Investigate: {item['follow_up']}"


def text_report(result, detail="full"):
    """Render totals, one line per finding, or complete evidence from the same result."""
    yield (f"Scan {result['disposition']} | {result['lines']} lines | {result['event_count']} events | "
           f"{result['finding_count']} findings ({len(result['local'])} local, {len(result['cross'])} cross-file) | "
           f"{result['malformed']} malformed | {result['unresolved']} unresolved")
    findings = result["local"] + result["cross"]
    if findings:
        counts = Counter(item["rule"] for item in findings)
        yield "By rule: " + ", ".join(f"{rule}={counts[rule]}" for rule in sorted(counts))
    if detail != "results":
        for item in findings:
            yield from finding_lines(item, detail)
    yield from diagnostic_lines(result, detail)
