# Manual application review

The same physical inputs produced 12 or 8 findings depending on the spelling of one path. A second spelling also turned two failed requests into an apparent four-request burst. These are detection errors. The other two findings affect scan continuity and whether the terminal can display evidence faithfully.

## What the current application does

| Observation | Result on the current code |
| --- | --- |
| Oversized decimal fields | The interpreter rejected a 5,000-digit decimal with its 4,300-digit limit. In an isolated scan of two ordinary rows, substituting that conversion at the selected field stopped the scanner on row one. This held for web size, SSH PID, failed and accepted login ports, and the pre-auth closure port. The field substitution tests error propagation. The log files in this check contained ordinary numbers. |
| Control characters | A web route containing one horizontal tab produced one W-API finding. The text heading contained the literal tab byte. The JSON output contained an escaped tab and its decoded route matched the input. The check captured bytes without displaying the raw field. |
| False positive from duplicate input | Two baseline web failures on physical lines 3 and 4 produced zero findings. Passing that two-line file twice under the same name still produced zero. Passing its relative and absolute names, in either order, produced four events and one W-LOGIN. |
| False negatives from the clock lookup | The combined baseline had 45 lines, 44 events, 12 findings and two cross-file relationships. Changing only the auth argument to an absolute path left all 12 auth times unresolved and gave eight findings and zero relationships. Absolute clock key plus relative argument produced the same loss. Matching absolute spellings restored the baseline. All runs exited 0. |
| Report size | The current combined text report occupies 62 lines including separators for 12 findings. Every window prints all of its file and line references. |

## Proposed changes for approval

### Contain decimal conversion errors at the field

Catch a rejected integer conversion where the web size, SSH PID and both SSH port branches parse the field. Return the existing `malformed` row diagnostic with an optional bounded reason such as `invalid_integer` and the field name. Count the row once, omit the unusable event and continue with the next physical line and file. Preserve the interpreter's configured limit, the existing `-` size sentinel and current acceptance of numbers within that limit. The current rules for mixed and entirely malformed input already specify the disposition and exit status.

**Acceptance check.** Place an affected row between two valid rows. For each field and SSH form, expect three physical lines, two events, one diagnostic at line 2 and exit 0. An all-malformed file still exits 1. Check numbers at the active conversion boundary and one past it. Diagnostic text identifies the field without echoing thousands of digits.

### Escape untrusted fields when rendering text

Make nonprinting characters visible in every input-derived text field, including attribution, text interpolated into reasons, evidence paths, and configuration and input diagnostics. Use printable escapes for controls such as tab, carriage return, escape and DEL, including C1 controls, Unicode line/paragraph separators and directional formatting characters. Distinguish literal escape text from escaped characters. Keep printable Unicode readable. The renderer owns paragraph breaks and indentation. The parser, detection keys, evidence and decoded JSON values retain their original contents.

**Acceptance check.** Capture output bytes. A tab in a route is visible as an escape in text, yields one physical finding-summary line, and round-trips exactly through JSON. Check representative control categories at the renderer boundary, ordinary Unicode, a literal backslash followed by `t`, and the same value in a path or error setting. A matching input still produces the same rule and references.

### Use one file identity for scanning and clocks

Use the same path-key function in `read_config` and `scan`. Resolve relative names against the invocation directory, as documented today, and use the platform's resolved absolute path as the internal key. Use that key for the seen set and the clock lookup. Keep the first input spelling for report references and report original spellings for errors. Preserve existing file-error dispositions if resolution or opening fails. Distinct files with identical bytes remain separate inputs.

Coalesce equivalent clock declarations for an identity. If their validated settings conflict, report a configuration error identifying both supplied keys before scanning. This avoids silently choosing a year, zone or per-line offset by JSON key order. The proposed identity covers ordinary relative, absolute, dot-component and resolvable symbolic-link aliases. Separate hard-link names are outside this proposed path-based guarantee.

**Acceptance check.** Run each input spelling alone, then both orders together, with relative and absolute clock keys. Expect the same physical counts, decisions, UTC instants and evidence after mapping the displayed filename back to the source. The two-row example must have zero findings. On the combined baseline expect 12 findings, both joins and zero unresolved times. Also check two distinct inputs, repeated identical clock settings, conflicting settings and a missing input.

### Let the reader select text detail

Add `--detail results|summary|full` to the text renderer. Compute detections once and keep totals, rule decisions, finding order, local IDs and pair labels consistent across views for a given run.

| Text view | What the reader sees |
| --- | --- |
| `results` · level 1 | Scan disposition, lines, events, malformed rows, unresolved times, and findings split into local and cross-file counts. Include compact counts by matched rule. Zero findings is explicit. |
| `summary` · level 2 | Level 1 plus one physical line per finding. Include the rule, ID or local pair, attribution and a short observation. Bound long display fields with a visible truncation mark. A cross-file line names both local IDs. |
| `full` · level 3 | Level 2 information with full attribution, reason, UTC bounds or unresolved time, physical evidence per window, investigation step and individual diagnostics. Keep the existing detailed layout and complete values, with safe text escaping. |

For example, a summary line could read `A-LOGIN L1 | source=198.51.100.8 account=demo | 4 SSH failures`. The two shorter views aggregate row diagnostics by category. If every row is unrecognized, all three views give the exact rejected count and locations. Compact views can group consecutive lines by file, such as `sample.log:1–40`. Show run-level problems and their cause at every level, including usage and configuration errors. A partial scan with zero findings must be visibly partial.

**Proposed defaults.** Keep `full` as the default so existing invocations provide the evidence and next step required by the assessment. Keep `--format json` as the complete machine-readable report. Accept `--detail full` with JSON and give a usage error for explicit compact JSON views. These views address human reading volume. The existing analyzer still holds events and findings in memory.

**Acceptance check.** On the combined baseline, level 1 shows 10 local and two cross-file findings, level 2 adds exactly 12 single-line entries and level 3 includes both joins' cited windows and investigation steps. Omitted `--detail` selects level 3. In each view, an empty file completes with zero lines, events and findings. An entirely unrecognized three-line file reports zero events, three rejected rows, their exact locations and exit 1 (matrix E4). Check a partial scan, a configuration error, long attribution, the JSON option combinations and identical analysis exit status across all three text views.

## Application method notes

Each entry describes the current implementation. These notes can become short docstrings alongside the functions when code changes are approved.

### CLI · [analyze_logs.py](analyze_logs.py)

| Function | Responsibility and edge case |
| --- | --- |
| `scan` | Reads binary lines in file order, decodes UTF-8 and tracks physical line numbers. Invalid UTF-8 affects one row. File errors can yield a partial run. Deduplication and clock lookup currently use the supplied path spelling. |
| `analyze` | Checks for inputs, validates configuration, scans, detects and builds the result. Missing input and invalid configuration return structured results before scanning. |
| `main` | Selects text or JSON and maps the disposition to an exit code. A completed scan can contain findings and row diagnostics and still exit 0. |

### Configuration · [log_config.py](log_config.py)

| Function or method | Responsibility and edge case |
| --- | --- |
| `ConfigurationError.__init__` | Preserves the offending setting and value as structured diagnostic data. Both can originate in the configuration file. |
| `fixed_offset` | Converts signed HHMM or HH:MM to a fixed time zone. Rejects hours above 23 and minutes above 59. |
| `parse_zone` | Selects UTC, a signed fixed offset or an IANA zone. Invalid zone names are handled by the clock validator. |
| `mapping` | Requires an object and optionally checks its keys against an allowlist. Reports the first unknown key and its value. |
| `validate_clock` | Validates year, zone and physical-line offsets. Incomplete clock context is allowed. A provided year must be an integer from 1 to 9999, and offset keys must be positive line numbers. |
| `read_config` | Overlays validated JSON settings on enabled defaults. Wrong types and unknown keys fail before scanning. Per-file clock keys currently use `Path(name)`. |

### Records · [log_records.py](log_records.py)

| Function or property | Responsibility and edge case |
| --- | --- |
| `Event.ref` | Returns the input's displayed filename and 1-based physical line. It identifies evidence even if the timestamp is unresolved. |
| `utc_text` | Formats the supplied UTC instant to seconds with a trailing Z. Missing time becomes null in JSON. |
| `resolve_time` | Uses the web offset or per-file auth year and zone. Distinguishes missing time/context, invalid times and ambiguous local times. A matching per-line offset can resolve an ambiguity. |
| `auth_fields` | Extracts SSH login, pre-auth closure or sudo fields. Closures have no account or invalid-user classification. SSH numeric conversions currently propagate errors. |
| `parse_line` | Full-matches a web or auth row and attaches the clock result. An unsupported row is malformed. A recognized row with unresolved time retains its event. Web size `-` means unknown. |

### Detection · [log_detection.py](log_detection.py)

| Function | Responsibility and edge case |
| --- | --- |
| `timed_role` | Classifies an event as a trigger, optional follow-up or irrelevant to a rule. An accepted SSH login can enrich A-LOGIN. It contributes no failure toward the threshold. |
| `intervals` | Sorts by time and reference, then yields one inclusive window per distinct start time. Events exactly at the right boundary qualify. |
| `qualifying_windows` | Checks minimum triggers, distinct paths/accounts or required API status as applicable. Optional evidence must be strictly later than the threshold trigger. |
| `timed_findings` | Groups timed events by the rule's keys and merges qualifying windows that share triggers. Events without resolved times are skipped. |
| `record_findings` | Evaluates traversal segments, SQL word sequences and sudo file arguments per record, including untimed records. Malformed shell quoting falls back to whitespace splitting. |
| `eligible_members` | Rechecks a local finding's predicate inside a candidate common window. Returns the eligible evidence, which can be a subset of the full finding. |
| `common_windows` | Requires both local predicates in the same inclusive interval, adds eligible optional evidence and retains maximal evidence sets. Enrichment alone cannot create a relationship. |
| `detect` | Runs enabled local rules and joins compatible local findings by source. An unavailable or disabled prerequisite prevents its corresponding cross-file relationship. |

### Reporting · [log_report.py](log_report.py)

| Function | Responsibility and edge case |
| --- | --- |
| `evidence` | Sorts physical references and calculates bounds from resolved times. With no resolved members, both UTC bounds are null. |
| `login_details` | Describes observed later HTTP statuses and explicit SSH acceptance methods. An HTTP 200 alone does not establish authentication. |
| `finding_record` | Combines attribution, rule-specific reason and investigation advice. Adds login follow-up wording only when the evidence supports it. |
| `report` | Builds the shared result, assigns local IDs and references each local pair from its relationship. Retains event data and individual windows for JSON. |
| `text_report` | Yields the scan header, finding details, evidence and diagnostics. It currently has one detail level and interpolates several input-derived values directly. |
