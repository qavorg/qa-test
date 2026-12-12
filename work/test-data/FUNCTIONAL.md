# Functional fixture pack

The [acceptance matrix](../acceptance-matrix.md) defines the detection rules. Each line in [oracle.jsonl](oracle.jsonl) is one complete expected run. The data author assigned stable row IDs and selected expected local groups and cross-file windows while constructing the inputs. The fixture generator writes offline log files and labels. It contains no CLI implementation or log analyzer.

## Reproduce an input

Use Python 3.10 or later, from the project root. Only the standard library is needed.

```text
python -B work/test-data/functional.py --verify
python -B work/test-data/functional.py --list
python -B work/test-data/functional.py --case C4-base --out scratch/c4
```

Choose a new or empty output directory. Read its `expected.json` for the argument order, per-file clock context, expected output and input hashes. Apply `rule_overrides` to the [base rules](rules.json) by replacing only the named settings. All base rules start enabled. The logical settings are independent of any future CLI flag syntax. Only paths in `inputs` are submitted to the analyzer. The sidecar files are for the evaluator. Generating data again does not exercise the future CLI.

The [baseline](baseline/) holds the two samples with their original characters, order, duplicate rows and malformed text. The [four-file composite](composite/) contains the bytes for `C1-base`. All files use UTF-8, LF, and one terminating newline per physical row. The empty fixture contains zero bytes. To inspect the supplemental parsing, investigative wording and clock expectations, use [inspection.json](inspection.json).

## Reading the oracle

- Each `files[path].ids_by_line` lists all physical occurrences in order. Array item 1 corresponds to file line 1. IDs stay stable under reordering, repartition, source renaming and clock shifts within a scenario. Resolve each reported file/line through **that run's** map. Different IDs can have identical text.
- `event_utc` gives the expected normalized time of each recognizable analyzed row. Null denotes an unresolved time. A malformed row has a row diagnostic and no event. A recognizable row with unresolved time has both an event and a diagnostic. Check that the original input fields and physical reference remain available in either case.
- Each local finding declares its rule, grouping or attribution fields, exact member IDs and inclusive first/last UTC evidence times. The label `id` is an oracle handle used by the expected relationships. Each cross entry identifies one pair of local findings. Its `windows` list contains each distinct maximal evidence set with its own start and end. Compare order-insensitively while preserving finding, window and physical-row multiplicities. A pair reporting the correct union in the wrong windows fails.
- `uncited` is the exact list of scanned occurrences excluded from **all** findings. For each individual local finding or cross window, all other supplied IDs are excluded from that particular set, even if they belong to another finding. For pre-analysis configuration failures `files` documents the offered input and `scanned_lines` is zero.
- Compare `row_diagnostics` by ID and category, and `run_diagnostics` by cause and implicated input/setting. The outcome and zero/nonzero exit class are fixed. The matrix leaves the numeric error code and diagnostic wording open. `inspection.json` gives O1 content comparisons allowing equivalent wording.
- Default synthetic data starts at 2028-02-28 23:59:58 UTC, using +05:30 in web timestamps and a configured 2028, −03:30 clock for auth. Several sequences cross the UTC leap-day boundary. T1–T9 declare separate settings. In T7 the single ambiguous physical row has an authoritative per-row offset only in the resolved run.

## Case index

| Oracle case prefix | Scope |
|---|---|
| I1–I4, P2 | Combined, reversed arguments, single source, split input and controls. I1 also covers P1, O1, O2 and E5. |
| I1-neutral-filenames | Original I1 rows in `part-01.log` (web) and `part-02.log` (auth). Use the CLI's documented format-selection method, supplying the `input_formats` mapping if it needs explicit formats. Apply the 2025 UTC clock to `part-02.log`. Expect 7 web, 3 auth and 2 cross-file findings, with every reference under the new filenames, including the diagnostic at `part-01.log` line 26. |
| D1–D3 | Thresholds, disabled content rule, source mismatch and time mismatch. |
| D2-disable-A-LOGIN | Original I1 inputs with only A-LOGIN disabled. Expect 7 web, 2 auth and 1 cross-file finding. W-LOGIN keeps W3–W7. X-PROBE keeps W9–W12 and A6–A8. A1–A5 are still parsed and are now uncited. The W26 diagnostic is unchanged. |
| T1–T9 | Explicit and absent clock context, impossible or absent record time, independent sources, DST fold, year boundary and unresolved enrichment. |
| E1–E4, E6 | Usage, input access, partial coverage, empty/rejected input and invalid configuration. |
| B1–B6 | Each timed rule below, at and above its count threshold, inside/on/outside its time boundary, plus a single-predicate near miss. |
| B7, B8 | Both joins at count and time boundaries. Content positives and controls, with both resolved and unresolved time. |
| G1, G2, G4 | Overlap, physical duplicates, disjoint incidents, strict follow-up ordering and a success between two groups. |
| C1–C6 | Four-file relationships, excluded counterparts, interior match, maximal overlapping windows, summary-only overlap, and separated probe incidents. |
| C1/C3/C4 variants | G3 variants include chronological order, line reversal, deterministic shuffle, reversed arguments, source renaming and a +172800 s global time shift. C1 also repartitions both formats across four files. |
| MIX-leap-midnight | New sources and accounts, two observed offsets, routine requests mixed with independent positives, local and cross login enrichment, and controls using the same IP in the same interval. |

## Invalid-path setup

For `E2-nonexistent` the generator leaves `missing.log` absent. For `E2-is_directory` it creates a real directory named `directory`. For `E2-unreadable` and `E3` it creates a real `denied.log` in the output directory. Before execution, arrange for opening that path for reading to fail with access denied **for the analyzer identity**. Use an unprivileged test process and the platform's permissions on the staged file, or inject a denied file-open in a controlled harness and label that check accordingly. Verify this precondition using the same identity. A readable or missing path does not exercise the denied-read case.

The maintainer-only `--freeze` option regenerates the JSONL oracle, base rules and concrete C1 inputs after an agreed fixture correction. Preserve the prior review and have the changed artifacts reviewed before relying on them. Ordinary checks use `--verify`.
