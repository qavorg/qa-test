# Security log analyzer

Scan one or more UTF-8 web access and authentication logs for evidence of the 11 rules in the [acceptance matrix](work/acceptance-matrix.md#2-detection-rules-for-the-acceptance-tests). Each finding cites physical input lines, explains the observation and suggests an investigation step.

## Run from the repository root

The Windows commands below use PowerShell and Python 3.13 (verified with 3.13.5). From the repository root, create a virtual environment and install the test dependencies and time-zone data:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r work/requirements-test.txt
```

Use the virtual environment directly. Keep the input filenames together after the options. These examples run the supplied files separately and together:

```powershell
$py = '.\.venv\Scripts\python'
$web = 'work/test-data/baseline/webserver.log'
$auth = 'work/test-data/baseline/auth.log'
& $py work/analyze_logs.py $web
& $py work/analyze_logs.py --config work/sample-config.json $auth
& $py work/analyze_logs.py --config work/sample-config.json $web $auth
```

Expect 7 web findings, 3 auth findings and 12 on the combined run. The two additional findings link activity across the files. The combined summary has 45 physical lines, 44 recognizable events, one malformed row at web line 26 and zero unresolved times. All three commands exit 0.

```powershell
& $py work/analyze_logs.py --format json --config work/sample-config.json $web $auth
& $py -m pytest -q work/tests
```

The first command includes parsed records, clock context, diagnostics and the evidence in each correlation window. The second runs the static functional cases and focused regressions. If web and auth records are combined into one physical file, the report still labels their associations “cross-file”. Inspect the cited input names to establish how many files supplied the evidence.

On GNU/Linux, use Python 3.13 or 3.14 with venv support and system IANA time-zone data for named zones. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r work/requirements-test.txt
.venv/bin/python work/analyze_logs.py --config work/sample-config.json work/test-data/baseline/webserver.log work/test-data/baseline/auth.log
.venv/bin/python -m pytest -q work/tests
```

## Choose a text report

| Option | Output |
| --- | --- |
| `--detail results` | Scan status, totals, matched-rule counts and diagnostic counts. |
| `--detail summary` | Adds one line per finding with attribution, a short observation and an evidence count. |
| `--detail full` (default) | Full attribution, reasons, investigation steps, physical references, UTC bounds for each window and individual diagnostics. |

All levels identify skipped duplicates and input failures. When every row is rejected, compact views give exact line ranges by file. Text escapes input controls and literal backslashes. JSON always contains full details and preserves the decoded evidence. Only the full detail setting is compatible with JSON.

## Configuration and exit status

The [sample JSON config](work/sample-config.json) supplies 2025 and UTC for the supplied yearless auth log. Clock keys and input arguments share a resolved path, relative to the invocation directory or absolute. The first input spelling labels the evidence. Repeated names and resolvable symbolic-link aliases generate a skip notice, also available in JSON under `skipped_inputs`. Conflicting clock declarations for one path produce a configuration error. Distinct hard-link names are separate inputs.

An explicit offset in a web record sets its time. Missing source context or an ambiguous time yields a row diagnostic. Recognizable records still participate in rules that require no time. File format is determined by content. A size, PID or port that exceeds Python's integer conversion limit gives one malformed-row diagnostic with the field name. Scanning continues.

Set `rules` to an object keyed by rule ID. For example, `{"rules":{"A-LOGIN":{"enabled":false},"W-PATHS":{"minimum":8}}}` overrides just those two defaults. All rules support `enabled`. Each timed rule exposes `seconds`, and the six local timed rules also expose `minimum`. With `A-LOGIN.minimum` set to 1, check the cited rows for the actual failure count. The reason uses the word “Repeated” even for a single failure. The [settings table in code](work/log_config.py) lists the supported method, route, status, SQL word-sequence and sensitive-file options. The [manual guide](work/verification-guide.md) shows a complete override retaining the sample clock.

| Exit | Meaning |
| --- | --- |
| 0 | Scan complete. Findings and individual row diagnostics are reported independently. An empty input can complete with zero findings. |
| 1 | Input could not be fully analyzed. Inspect the disposition and diagnostic. A partial scan retains findings from readable data. An entirely unrecognized input reports its rejected lines. |
| 2 | Usage or configuration error. Check `--help` or the setting identified in the diagnostic. |

## Run and maintain the tests

From the repository root, use the same local Python environment as the CLI.

```powershell
$py = '.\.venv\Scripts\python'
& $py -m pytest -q work/tests
& $py -m pytest -q 'work/tests/test_cases.py::test_case[C4-base]'
& $py -m pytest -q work/tests/test_reporting.py
```

The first command runs all functional and regression checks, including the operator's 23 sample logs and output correctness at 1,000 and 10,000 rows. The last command exercises `results`, `summary` and `full` directly. Elapsed-time and memory measurement has its own [GNU/Linux command](work/test-data/performance/README.md).

| Location | What to edit |
| --- | --- |
| [Case folders](work/test-data/cases/) | One folder per scenario, grouped by behavior. Open its logs, `expected.json` and any CLI config together. Pytest discovers each folder one level below a group. |
| [Shared pytest fixtures](work/tests/conftest.py) | One process runner captures the CLI exit code and raw output. The JSON and text fixtures check the requested exit and stderr. Filesystem fixtures stage temporary inputs for denied reads and linked paths. |
| [Case comparisons](work/tests/test_cases.py) | Physical event times, diagnostics, raw rows, complete finding membership, linked pairs and each window's bounds. A finding's local label identifies it within the expectation. |
| [Focused tests](work/tests/) | Named checks for parsing, report layout, path identity, clock configuration, input errors and workload correctness. |

### Add a case

For a worked example, open [B2-below](work/test-data/cases/rules/B2-below/) and [B2-at](work/test-data/cases/rules/B2-at/). Both have denied admin requests from one source at the same instant. Two requests are below the default threshold. A third physical occurrence qualifies all three rows for one W-ADMIN finding.

1. Copy the closest case folder to a new, unique ID under the appropriate group. Keep `args` in invocation order. For a clock or rule override, include `config.json` and pass `--config config.json` in `args`.
2. Edit the log bytes and derive the expected result from the rule and physical lines. In the B2 example, adding the third row changes the line and event counts to 3 and the finding count to 1. Add its UTC time, list `web.log:1` through `web.log:3` as members of the local finding, give both bounds as `2028-02-28T23:59:58Z`, and leave `uncited` empty.
3. Update the changed input's `sha256` in that case. From its folder, `(Get-FileHash -LiteralPath web.log -Algorithm SHA256).Hash.ToLowerInvariant()` gives the digest. Preserve meaningful line endings and invalid bytes. Other cases keep their own copies.
4. Run the new case by ID, using the C4 command above with your ID substituted. Then run the suite. The inventory guards against accidentally removing the migrated cases. Pytest discovers additional folders automatically. A report-layout or filesystem behavior can have its own short named test using the shared runner.

## Verification

Use the [manual verification and design guide](work/verification-guide.md) for a focused test, a rule change, an exact correlation-window check, benchmark reproduction and the rationale for the design. The [final verification record](evidence/final-assessment-verification.md) gives the observed results for the reviewed candidate.

## Project completion and verification

The application, automated tests, documentation and final assessment review have been completed, reviewed and accepted.

The reviewed solution was published on 2026-12-13:

- Repository: https://github.com/qavorg/qa-test
- Branch: `master`
- Published implementation commit: `3ed59f8`
- Technology: Python, pytest and in-memory file processing
- Automated verification: 311 tests passed on Windows and GNU/Linux
- Independent review: completed

The [final assessment review](work/final-assessment-review.md) summarizes the assessment requirements, verified results, known limitations and internal project evaluation.

The [final verification record](evidence/final-assessment-verification.md) provides the clean-checkout commands, observed results and independent findings.

### Quality engineering and AI collaboration

The [acceptance matrix](work/acceptance-matrix.md) defines the expected application behavior. Independent test data and expected results were prepared and reviewed before implementation.

The final automated test suite includes:

- 167 original functional scenarios
- 23 additional manual regression scenarios
- Focused parsing, configuration, path handling and reporting tests
- Correctness checks for 1,000 and 10,000 log records
- 311 collected and successfully executed tests in total

The [functional fixtures](work/test-data/FUNCTIONAL.md) document the test data and expected results. The [migration verification](evidence/test-refactor-verification.md) traces the refactored tests to their original cases and expectations.

AI collaboration was organized around approved requirements, independent reviews, manual verification, regression testing and explicit scope decisions.

The [Codex conversation transcript](TRANSCRIPT.txt) preserves the recorded project dialogue through exchange 24, including original prompts, responses and independent reviewer findings, with disclosed privacy redactions and omissions.

The [decision and verification log](COLLABORATION.md) records important decisions, assumptions, corrections and verification results.

### Performance and production scope

The [benchmark](work/test-data/performance/README.md) measures elapsed time and peak resident memory for 1,000 and 10,000 log records while verifying the expected findings.

Both workloads produced four expected findings with exact evidence and zero diagnostics.

Heavy-load testing, advanced performance optimization and production-ready continuous processing were intentionally excluded from the current implementation scope.

The application uses in-memory finite-file processing. Production considerations, including sustained ingestion, late events, memory growth, eviction and replay, are discussed in the [verification and design guide](work/verification-guide.md).

### Project documentation

| File or directory | Purpose |
| --- | --- |
| [Assessment brief](brief/qa-assessment.md) | Original requirements and supplied log examples. |
| [Project instructions](AGENTS.md) | AI collaboration workflow, approvals, independent verification and privacy rules. |
| [Acceptance matrix](work/acceptance-matrix.md) | Functional requirements and acceptance criteria. |
| [Implementation plan](work/implementation-plan.md) | Accepted technology, architecture and implementation approach. |
| [Conversation transcript](TRANSCRIPT.txt) | Recorded Codex project dialogue and independent reviewer responses. |
| [Decision and verification log](COLLABORATION.md) | Project decisions, assumptions, corrections and verification results. |
| [Final assessment review](work/final-assessment-review.md) | Assessment coverage, evaluation and known limitations. |
| [work/](work/) | Application, automated tests and test data. |
| [evidence/](evidence/) | Independent review records and supporting evidence. |
