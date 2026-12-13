# Proposal for maintainable CLI tests

The application has been accepted. The proposed deliverable is a pytest suite with checked-in inputs and independently specified expected results, one shared CLI runner, and instructions for maintaining a case. Implementation awaits approval.

## What makes a case hard to change today

Pytest collects 191 tests. Of these, 167 load the checked-in expectations from `oracle.jsonl`, but their session fixture also loads the 634-line `functional.py`, calls `build()`, and stages generated input bytes for every case. The general test branches by case name to check error handling, text output, parsed fields and clock details. The manual-review tests use a second runner. Eight cases skip when the local scratch files are absent.

I checked the generator's in-memory output against the frozen data. The 167 cases declare 251 log-file instances totaling 152,067 bytes, including repeated content. Two denied-read setups also stage a placeholder. The two benchmark pairs together occupy 942,917 bytes. Storing independent copies is inexpensive here and lets a reviewer understand a case by opening its folder.

## Proposed layout and daily workflow

```text
work/test-data/cases/
  rules/B2-at/                  web.log, expected.json
  correlations/C4-base/         web.log, auth.log, config.json, expected.json
  manual/08-long-number-then-finding/   08-long-number-then-finding.log, expected.json
work/test-data/performance/
  1000/                         webserver.log, auth.log, config.json
  10000/                        webserver.log, auth.log, config.json
work/tests/
  conftest.py
  test_cases.py
  test_reporting.py
  test_input_errors.py
  test_paths_and_clocks.py
```

The tree illustrates representative folders. Keep the existing case IDs and group the remaining cases by behavior, including parsing, clocks, input errors, ordering and rule boundaries. Preserve original argument spellings and physical filenames wherever they are part of an assertion. For example, B2-at has three qualifying admin requests. A maintainer can open its one log and check the three cited physical lines directly in its expectation.

- **Static inputs.** Export each functional case once. Place its real logs and a readable `expected.json` together. Include the ordered input arguments in the case data. Add a CLI-ready `config.json` when the case needs one. Translate existing row labels to exact file/line references once against the frozen occurrence maps. Preserve filenames, ordering, duplicates, zero-byte files, invalid bytes, controls, line endings and missing final newlines. Use scoped Git attributes for byte-exact logs and verify bytes after checkout.
- **Manual regressions.** Inventory the 23 supplied logs, both configs and the documented multi-file/error invocations. Bring the reviewed regression data into the repository fixture tree, reconcile each scenario with its expected outcome, and exercise them in the default suite. Preserve the log bytes and filenames. Rebase scratch-relative config keys to the new working directory and check that the same auth rows resolve to the same times. Map the eight current scratch-dependent tests explicitly. Preserve all remaining manual-review assertions, including numeric boundaries and rendering checks. Convert their generated log content to static files too.
- **Small tests.** Put case loading, shared paths/configuration and a `run_cli` fixture in `conftest.py`. The runner owns the interpreter, CLI path, working directory, timeout and captured stdout/stderr. Tests may pass interpreter options and can assert success or failure. Keep the raw bytes available for exact output checks. Use pytest parameters for input order, detail level and boundary values. Use separate named tests for distinct behaviors such as ambiguous time, text guidance and invalid JSON/detail combinations. Give tests, fixtures and helpers short docstrings explaining their purpose or relevant edge condition.
- **Readable comparisons.** Use ordinary assertions for exit codes, diagnostics and parsed fields. Keep a small, named comparison helper for local findings and cross-file windows where order can legitimately vary. Preserve multiplicity, pair identity, each individual window, UTC bounds, attribution and uncited rows. Report the case ID and differing field or window on failure. Keep detection rules in the analyzer and independently justified expectations in the case files.
- **Real filesystem conditions.** Ordinary cases can run with their fixture directory as the working directory. Fixtures for denied reads, links, directories and absolute aliases use `tmp_path`, copy the checked-in bytes as needed and create only the required filesystem state. A missing input stays absent. A checkout-dependent absolute clock key can be written to a temporary config. Missing repository data must fail. Report any genuine host capability skip separately.
- **Performance.** Store both benchmark input pairs once. Include their existing correctness assertions in the normal pytest run. Keep the GNU/Linux elapsed-time and peak-memory command as a separate documented measurement using those same files. Once parity is demonstrated, retire the generators from the active workflow and update every run instruction that invokes them.

The root README will show the directory layout, how pytest discovers a case, the commands to run everything or select a case/family, and a worked example of adding a case. The example will show how to copy a small case, change one observation, derive the expected result from the rule and physical lines, and run it by ID. An ordinary new input/expected-output case should require editing only its case folder.

After parity is verified, each checked-in case owns its expected result. The old JSONL oracle and hash inventory remain traceable at their reviewed revision for historical comparisons. Routine edits use the local case files directly, with no global freeze or second editable copy of the expectation.

For example, the compact-view check for a three-line rejected input could read:

```python
def test_rejected_locations_in_results(run_cli, cases_dir):
    """Keep the exact rejected range visible in the shortest report."""
    run = run_cli(cases_dir / "input-errors/three-rejected", "--detail", "results", "bad.log")
    assert run.returncode == 1
    assert b"Rejected: bad.log:1-3" in run.stdout
```

## How to prove coverage survives the migration

1. Capture the old collected IDs, fixture hashes and assertion coverage. Map all **167 frozen cases, two supplemental cases and 22 manual-review cases** to their new tests, including the branches inside each old test. Inventory extra operator scenarios and both benchmark sizes separately.
2. Verify each exported input against its frozen SHA-256, with explicit checks for special filesystem inputs. Transfer expectations from the accepted oracle and supplemental inspections. Compare the transformed expectations back to those sources. The accepted CLI is a differential check, never the source of a new expected result.
3. Run old and new checks against the same application revision. Demonstrate assertion sensitivity by changing a copy of an expected member in a correlation window and observing a failure identifying the case and mismatch. Then run the proposed suite from a clean source checkout or isolated exact-file copy with the generators and scratch directory absent. Check all mapped assertions, the manual cases, and both benchmark oracles. Reconcile differences in pytest item count caused by splitting or parameterizing tests.
4. Have a fresh reviewer verify the coverage map and file inventory, replay the README commands, and trace representative negative, numeric, denied-read and multi-window cases to their source evidence. Record any unavailable OS capability and verify it on a capable host before claiming that check passed.

**Acceptance for this step** requires a clean-source run with all regression data present, preserved coverage of each mapped assertion, a usable README example, short docstrings, and independent verification. The accepted application revision provides the baseline for the comparison.
