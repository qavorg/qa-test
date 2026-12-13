# Implementation plan for review

The proposed step delivers a finite-file Python CLI, its pytest suite, README run instructions and verification evidence. The [brief](../brief/qa-assessment.md), [acceptance matrix](acceptance-matrix.md), [167 frozen cases](test-data/FUNCTIONAL.md) and [two-size benchmark](test-data/performance/README.md) define success. The user will review this plan before coding and decide separately on dependency setup.

## What the operator will run

Proposed invocation from the repository root, with one or more positional input files:

```text
python work/analyze_logs.py [--config FILE] [--format text|json] FILE [FILE ...]
```

Default text output gives the rule, observed source or actor, time or unresolved status, physical file and lines, reason and a concrete investigation step. A summary distinguishes findings, row diagnostics and scan coverage. JSON exposes the same analysis, including parsed event details, clock provenance and the exact rows in each correlation window. Both renderers use one result object.

Use built-in rule defaults matching the approved assessment settings. One optional JSON configuration supplies rule overrides and clock metadata keyed by the input path, including an authoritative offset for a particular line when available. Validate configuration before opening logs. The README will include a working example for the sample auth year 2025 and UTC. Recognize log formats from their contents so renaming a file preserves its interpretation.

## Implementation order

1. **Read and normalize.** Start with a thin `argparse` entry point, two format parsers and small records for events, diagnostics and findings. Keep a physical file/line identity for each occurrence, including duplicate text. Preserve fields such as the complete web request target and the sudo actor. Resolve explicit offsets and per-source clock settings using `datetime` and `zoneinfo`. Keep recognizable events with missing, invalid or ambiguous times available to content rules. Report malformed lines separately and continue where the input permits.
2. **Detect and correlate.** Keep events in memory. Apply the per-record rules directly and sort resolved events by time within the relevant groups. Implement the nine local rules with ordinary functions and a shared inclusive-window routine where their semantics agree. Merge qualifying local windows through shared trigger rows. Enrichment must satisfy its own ordering and time constraints. For each of the two cross-file rules, check both predicates inside the same interval for the candidate local pair. Retain every distinct maximal evidence set, including matches in the interior of a long group. Report the pair once, with its windows. Use the same rule settings for local detection and join eligibility.
3. **Report and document.** Implement text and JSON rendering, useful usage errors and the approved complete, partial and failed run outcomes. Keep thresholds, windows, rule switches and supported match settings configurable. Ship one example config and README commands for web only, auth only and both files. Explain memory growth from retained events and evidence. Describe what continuous operation would require for late arrivals, rotated files, long-lived groups, eviction and rule changes. Runtime measurements cover the agreed finite files.

Use a thin script under `work/` with adjacent modules for parsing, analysis and reporting as needed. The proposed runtime uses Python's standard library and an IANA time-zone database. The test runner lives under `work/tests/`. The CLI reads only operator inputs and configuration. It has no dependency on the fixture generator or expected answers.

## Automated checks and acceptance

| Check | Method and pass condition |
| --- | --- |
| Frozen functional suite | Use one parametrized pytest runner for all 167 cases. Verify the [15 fixture hashes](../evidence/test-data-approved-sha256.txt), materialize each case in a temporary directory, pass only its log arguments and configured settings to the public CLI, and capture exit status and output. Read expectations from the frozen JSONL. Map reported file/line references to that case's occurrence IDs. Compare parsed times, diagnostic categories and causes, coverage, disposition, local rule/key/evidence/bounds, linked pairs, every window's members and bounds, multiplicities and uncited rows. Ignore display order. Report a case and the expected/actual difference for every mismatch. |
| Baseline and configuration | The supplied pair must yield 45 physical lines, 44 recognizable events, one malformed diagnostic at web line 26, and 12 findings (7 web, 3 auth, 2 cross-file). Neutral filenames must preserve these results and update references. Disabling only A-LOGIN must leave 10 findings and preserve X-PROBE. Single-file examples must yield 7 web or 3 auth findings. |
| Parsing, time and error paths | Apply the [supplemental inspections](test-data/inspection.json) for exact parsed fields, clock provenance, daylight-saving ambiguity, summary counts and investigative wording. Exercise missing and invalid config, malformed rows, empty inputs and partial scans according to the matrix. For E2/E3 denied reads, prove that opening the existing staged file fails for the same identity that runs the CLI. If OS permissions cannot reproduce denial, label a controlled injected open failure and record the real permission case as unverified. |
| Detection and actionable output | The frozen cases exercise all 11 rules, thresholds, boundaries, shuffled records, duplicates, interior joins, distinct maximal windows and controls. Assert the required attribution, evidence, time, reason and follow-up fields for every reported finding. Check the default text on the baseline, the zero-finding control and a partial scan. Inspect all 12 baseline findings for relevant follow-up and for claims justified by the observed records. Add focused unit tests only for a specific behavior the CLI assertions cannot isolate adequately. |
| Performance | Generate the 1,000- and 10,000-line inputs in scratch space and check their hashes. Run each size once with the same Linux Python, CLI revision, config (2024 UTC for auth), output format and storage. Measure the foreground CLI with GNU time, excluding generation and result comparison. Record elapsed seconds and peak resident memory in KiB. Check the full event count, exact evidence for three local findings and one cross-file login finding, and zero diagnostics at each size. Both measurements are observations with no pass/fail speed target. |

## Independent verification and handoff

After the author's self-check, give a fresh, read-only reviewer the exact implementation revision or file hashes, the agreed criteria, approved inputs and the run evidence. Have the reviewer repeat the suite where available and independently trace representative results from physical lines, including a single-file run, both joins, an interior or overlapping window, unresolved time and a partial failure. Re-run the README examples from a clean copy of the proposed submission and verify both benchmark oracles and measurement commands. Report method, expected and actual result and a pass/fail/unverified verdict per criterion. Preserve findings, fix discrepancies and recheck the changed revision. Record the author's result, independent verdict and user's acceptance separately. Publishing requires its own approval.

## Tool readiness and choices for approval

| Choice | Reason and dependency | How to check |
| --- | --- | --- |
| Use the existing Windows `python` (3.13.5) for development and pytest. | Required standard modules, pip, venv and working New York zone data are available. Pytest is missing. Use an isolated project environment after setup approval. A fresh Windows environment also needs access to `tzdata` for named zones. | Run `python -m pytest --version` and the T7 clock check in the selected environment after setup. |
| Use existing Ubuntu Python 3.14.4 and GNU time for both benchmark sizes. | The agreed metric is peak resident memory. The timer emitted elapsed seconds and peak RSS for a Python probe. Benchmark execution needs only Python, zone data and GNU time. | Run the documented benchmark on the exact CLI revision and verify the saved measurements and findings. |
| Use content recognition, one JSON config and two report formats. | These reversible interface choices keep the normal command short and let a test compare exact evidence. CLI syntax, display wording and numeric error codes were left open in the matrix. | Check renamed inputs, config overrides, both report formats and the documented zero/nonzero exit classes through the public entry point. |

The [local checks](../evidence/implementation-plan-verification.md) identified no required tool upgrade. The plan awaits user approval. CLI behavior and benchmark values await implementation.
