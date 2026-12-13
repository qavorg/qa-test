# Manual verification and design guide

Start in the repository root in PowerShell. Use the existing local environment.

```powershell
$py = '.\.venv\Scripts\python'
$web = 'work/test-data/baseline/webserver.log'
$auth = 'work/test-data/baseline/auth.log'
& $py -m pytest -q work/tests
& $py -m pytest -q work/tests -k 'C4 or T7 or E3'
```

The suite discovers the [static case folders](test-data/cases/) and uses [shared pytest fixtures](tests/conftest.py). The focused selection covers overlapping windows, an ambiguous clock and a partial scan. For one case run `& $py -m pytest -vv 'work/tests/test_cases.py::test_case[C4-base]'`. The [root README](../README.md#run-and-maintain-the-tests) shows how to add a case.

## Check the manual review changes

Use the variables defined above. Run the same files at each level, then repeat the auth input under its absolute name.

```powershell
foreach ($level in 'results', 'summary', 'full') {
    & $py work/analyze_logs.py --detail $level --config work/sample-config.json $web $auth
}
$absoluteAuth = (Resolve-Path -LiteralPath $auth).Path
& $py work/analyze_logs.py --detail results --config work/sample-config.json $web $auth $absoluteAuth
```

Expect 45 lines, 44 events, 10 local findings, two cross-file findings, one malformed row and zero unresolved times. Summary adds 12 single-line entries. Full gives the complete windows and investigation steps. The repeated argument adds one skip notice and preserves those counts.

```powershell
& $py work/analyze_logs.py work/test-data/cases/manual/08-long-number-then-finding/08-long-number-then-finding.log
& $py work/analyze_logs.py --detail summary work/test-data/cases/manual/22-api-route-bell/22-api-route-bell.log
& $py -m pytest -q work/tests/test_reporting.py
```

The first command reports an invalid size on line 1 and a finding on line 2. The second shows one W-API line with a visible `\x07` in the route. Both exit 0. The suite reads the operator files and the smaller numeric boundary inputs from the repository.

## Three manual checks

**1. Inspect the supplied examples.** Run the three [README commands](../README.md#run-from-the-repository-root). For the combined input, inspect the X-LOGIN and X-PROBE sections. X-LOGIN cites web lines 3–7 and auth lines 1–5. It distinguishes an accepted SSH password from an HTTP 200 on the web endpoint. X-PROBE cites web lines 9–12 and auth lines 6–8. Web line 26 has its own diagnostic. Check the same details in the JSON report:

```powershell
$r = & $py work/analyze_logs.py --format json --config work/sample-config.json $web $auth | ConvertFrom-Json
$r | Select-Object disposition,lines,event_count,finding_count,malformed,unresolved
$r.cross | ConvertTo-Json -Depth 10
```

**2. Disable the SSH login rule.** Make an operator config in the ignored scratch directory. Keep the sample clock. Run the same files again:

```powershell
New-Item -ItemType Directory -Force scratch | Out-Null
$cfg = Get-Content -Raw work/sample-config.json | ConvertFrom-Json
$cfg.rules = @{ 'A-LOGIN' = @{ enabled = $false } }
$cfg | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 scratch/disabled.json
& $py work/analyze_logs.py --config scratch/disabled.json $web $auth
```

Expect 10 findings. W-LOGIN and X-PROBE survive. Both A-LOGIN and its dependent X-LOGIN disappear. The run still parses 44 events and identifies the same malformed line. Remove the `--config` argument entirely in an auth-only run to see missing clock context. All 12 auth rows then have unresolved times, and the sensitive sudo command remains a standalone finding.

**3. Inspect the two overlapping windows.** Run inside the static case folder so that its relative input and clock paths use the same base.

```powershell
$python = (Get-Command $py).Source
$cli = (Resolve-Path work/analyze_logs.py).Path
Push-Location work/test-data/cases/correlations/C4-base
try {
    $r = & $python $cli --format json --config config.json web.log auth.log | ConvertFrom-Json
    $r.cross | ConvertTo-Json -Depth 10
} finally {
    Pop-Location
}
```

Expect two seven-row local findings and one X-LOGIN relationship. Its first window contains lines 1–6 from each file. Its second contains lines 2–7 from each. Each spans five seconds. The shared lines legitimately appear in both windows.

## How to read the specification and tests

The [brief](../brief/qa-assessment.md) sets the operator's task. The [matrix](acceptance-matrix.md) turns it into observable requirements. Each entry gives an ID, an input or change, and a pass condition. For example, B2 varies the number of denied admin requests around three and the elapsed time around five seconds. Two denials give zero findings. Three within exactly five seconds qualify; moving the last denial to second six prevents the match.

The [fixture guide](test-data/FUNCTIONAL.md) maps requirements to static cases. Each local expectation records the input arguments, file hashes, physical references, event times, diagnostics and the evidence for every finding and shared window. The [baseline field inspection](test-data/cases/inputs/I1-P1-O1-O2-E5/expected.json) specifies the expected parsed fields.

| Test design technique | How it was used and why |
| --- | --- |
| Equivalence classes and negative controls | Single and combined inputs, routine events, malformed rows, empty files, failures and ambiguous clocks exercise different outcomes. A legitimate apostrophe in a search tests an important false positive. |
| Boundary-value analysis | Counts immediately below, at and above each threshold, plus times just inside, on and outside a window, expose off-by-one errors. Equal timestamps test strictly later enrichment. |
| Relationship and transformation tests | Compare evidence across reorderings, repartitioning, neutral filenames, consistent time shifts and multiple eligible counterparts. A relationship must still point to the correct physical lines after each transformation. |
| Data-driven black-box tests | One pytest parameter per frozen case. A separate CLI process reads real files and config. Tests compare physical file/line references directly, including counts, multiplicities, fields, errors and exact window memberships. They also check default human-readable output and exit status. |
| Real file-access failures | Windows tests hold the staged file open with an exclusive OS handle and demonstrate a denied read under the same identity as the CLI. This exercises an actual sharing denial. On POSIX the fixture removes read permissions and verifies the denial. A privileged identity able to bypass it yields an explicit skip. |
| Supplemental regression checks | A missing config must stop before reading logs. A wider cross-file interval can contain two independently qualifying local sequences. These checks cover CLI and configuration choices beyond the frozen case list. |

## Implementation patterns and trade-offs

| Pattern | Where it appears and why |
| --- | --- |
| Processing pipeline | The [entry point](analyze_logs.py) validates config, reads physical lines, then calls [parsing](log_records.py), [detection](log_detection.py) and [reporting](log_report.py). Each stage has one responsibility and can be inspected with the same sample. |
| Shared event and finding records | An event carries its file, physical line, raw data, parsed fields and clock provenance. Distinct physical occurrences have distinct identities even when their text is identical. A finding keeps trigger rows separate from its full evidence so a follow-up cannot merge incidents. |
| Table-driven rules with ordinary functions | Small settings tables hold defaults, grouping keys and the two permitted joins. Functions implement the actual predicates. Enabling a rule or changing a threshold needs only JSON. Adding a new rule type requires code and an independently labeled case. |
| One report, two renderers | Text and JSON use the same findings, bounds and memberships. The text view supports investigation. JSON preserves the individual events, diagnostic categories, local IDs and per-window evidence for automation. |

Resolved events are ordered by event time inside each relevant group. The detector considers inclusive windows starting at each distinct event time. Windows sharing a trigger form a local finding. A cross-file match requires both local predicates to qualify in the common interval. The analyzer checks the underlying rows inside long findings, deduplicates equal evidence sets and retains all maximal sets. This preserves the C4 result even when a summary time range spans both windows.

## Benchmark and continuous operation

From the repository root in the verified Windows environment:

```powershell
wsl -d Ubuntu --exec python3 -B work/tests/benchmark.py
```

On GNU/Linux, run `python3 -B work/tests/benchmark.py`. The [benchmark runner](tests/benchmark.py) reads the two static workload pairs, verifies their hashes, measures the foreground CLI using GNU time, then checks the report against the [benchmark oracle](test-data/performance/oracle.json). It prints elapsed seconds and peak resident memory in KiB. Expect 1,000 or 10,000 parsed events, four findings with their exact evidence and zero diagnostics at each size. Timings and memory vary by run. See the [execution record](../evidence/implementation-verification.md) for the observed values.

The file analyzer retains parsed records, diagnostics and evidence until reporting. Memory grows with input size and reported evidence. Dense activity on one source can produce many candidate windows and eligible pairs, increasing work beyond the cost of sorting. These two routine-heavy workloads measure batch execution and establish no service capacity or accuracy target.

For continuous input, checkpoint a stable source identity and offset across file rotation. Define an allowed lateness interval and a watermark before finalizing a window. Keep pending events ordered by event time and record late arrivals that need replay. For long-lived groups, retain eligible trigger subwindows until all possible counterparts have expired, and store historical evidence durably by reference. Evict working state past the watermark plus the applicable rule horizon. Version rule settings with output so replay can reproduce a decision. A deployment needs representative rates, skew, alert density, late-event policy and a memory budget before setting operational limits.
