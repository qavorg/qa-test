# Pre-implementation fixture verification

## Author checks

The supplied web and auth fixture bytes matched the two fenced blocks in the brief, including row order, repeated lines, spaces in request targets, and the malformed line. They contain 33 and 12 lines respectively. The brief and accepted matrix retained their recorded SHA-256 values.

The performance fixture author generated both sizes twice. The coordinating author separately generated both sizes, verified all four generated hashes against the oracle, counted the planted events and checked the remaining records were routine. No CLI ran during these checks.

The functional fixture author independently reparsed all 1,612 resolved timestamp occurrences from the physical inputs and supplied clocks. The author compared the baseline, composite, overlapping windows and transformed variants with their expected evidence. All checks passed.

The coordinating author ran `python -B work/test-data/functional.py --verify` and staged all 165 runs individually into temporary storage. The 247 mapped input files contained 1,727 offered rows including files offered in configuration-error cases. Every staged file hash and physical row map matched the frozen run specification. Each of the 73 expected correlation windows referenced distinct, resolved occurrences and had the stated UTC bounds.

## Independent review of the performance fixture

A fresh read-only reviewer used the brief, approved matrix and the three files below. The reviewer generated the two workloads in temporary storage and independently traced their rows to the expected rule predicates.

| Reviewed file under `work/test-data/performance/` | SHA-256 |
| --- | --- |
| `README.md` | `299b6d58e08e56252446c7a0eaf6e086d5a85ff9bc1c0d6b0bd8fddbe910478b` |
| `materialize.py` | `6b73d06efc31a321a58897bfca437b63a322f694bc966272438ef63447b41e1c` |
| `oracle.json` | `42a41e6a24cb783a9f2c66d9c45c1845d686cb58d5804610dc118dd3faaa7a63` |

| Criterion | Expected and observed | Verdict |
| --- | --- | --- |
| File identity, volume and clocks | All three authoring files and four generated logs matched their hashes. Each format supplied 500 or 5,000 resolved records, one per second. | Pass |
| Findings and exact evidence | Web and auth lines 51–54 gave two local login findings and one joined eight-row window. Three late web admin denials gave one additional local finding. Four findings and zero diagnostics at either size. | Pass |
| Routine controls | The other 989 or 9,989 rows were catalog fetches or accepted public keys. No further match or enrichment qualified. | Pass |
| Measurement procedure | The documented procedure records elapsed seconds and peak resident memory in KiB for one file CLI process, with matching settings and an evidence comparison at each size. | Pass by inspection |

The measurements themselves await implementation. The full reviewer response is in the project transcript.

## Independent review of the functional fixtures

The same reviewer, independent of both fixture authors, used the brief, accepted matrix, [fixture pack](../work/test-data/FUNCTIONAL.md) and [hash inventory](test-data-sha256.txt). The reviewer staged all 165 cases, parsed the physical records and enumerated the qualifying windows independently of the materializer's labels.

| Criterion | Expected and observed | Verdict |
| --- | --- | --- |
| Supplied records, parsing, clocks and errors | The baseline matched both source blocks, with 45 rows, 44 recognizable events, one malformed row and 7 web, 3 auth and 2 cross-file findings. All 13 control records in P2 gave zero findings. Field inventories, normalized times, the ambiguous and disambiguated clock cases, and E1–E6 dispositions matched. | Pass for fixture design |
| Inclusive thresholds and near misses | B1–B6 and B8 matched the physical predicates. For both join rules B7 retained both local findings and yielded 1/1/0 relationships at 4/5/6 seconds and 0/1/1 below/at/above either side's count. The positive count variants contained 8 or 9 login rows, or 6 or 7 probe rows. | Pass |
| Stable physical evidence and correlations | G3 retained exact memberships under reorder, repartition, source renaming and clock shift wherever specified. C3 retained only the 10-row interior set. C4 had one pair with two distinct 12-row sets. C5 had zero pairs. The two nine-row C6 windows excluded both later traversal events. | Pass |
| Independent data and reproducibility | All 15 file hashes matched. Regeneration preserved the file/line maps. The independent logs cover other sources, users, clock offsets and UTC leap-day rollover. The mixed case gave seven uncited controls, four local findings and one enriched relationship. | Pass |

Across the 165 runs, the reviewer compared 1,691 expected scanned rows, 329 local findings, 67 relationships and 73 maximal windows. There were zero discrepancies. The difference between offered and scanned rows comes from configuration errors before analysis.

**Freeze.** The first inventory had SHA-256 `652fa1c1a6668b53e21e9534edabe46e1c139ee439e90b7c61395673f3104fcc`. During review the coordinating author added an LF checkout attribute for Python files so the materializers keep their hashes across checkouts. Only `work/test-data/.gitattributes` changed in the pack. The reviewer verified all files against the final inventory at SHA-256 `355844fab114b3002fd50d17a2e31342f6d033253451c2b03a2a288cb7094c02`.

**Execution and acceptance.** The reviewed expectations are frozen for user review. Actual CLI output, denied-read behavior under the test identity and resource measurements await execution. The functional guide gives the denied-read setup. The status of the advanced Q4–Q5 execution scope is a separate user decision.

## 2026-12-12 · Approved additions and final fixture inventory

The user accepted the test data and requested both cases identified in the [scope review](test-data-scope-review.md). The [approved inventory](test-data-approved-sha256.txt) covers 15 files and has SHA-256 `00ae3b3e39e083966facb009973dec2a5bf98f76caa7c592d4b19dc70073eb64`. The [earlier inventory](test-data-sha256.txt) identifies the first 165 cases reviewed above.

**Author checks.** An independent QA author amended the materializer, case guide and oracle. The author and coordinator each materialized the two new cases, checked their settings and compared physical input bytes, line maps, diagnostics and expected findings with I1. Both runs offer 45 lines and expect 44 events plus a diagnostic for web line 26. The original 165 entries form an exact byte prefix of the 167-entry oracle. The twelve other inventoried files retain their original hashes, including both baseline logs, all four composite files and the performance pack.

| Approved case | Expected result |
| --- | --- |
| `I1-neutral-filenames` | `part-01.log` is the web source and `part-02.log` carries the 2025 UTC auth clock. All seven web findings, three auth findings and two relationships retain the full I1 evidence under the new filenames. The diagnostic resolves to `part-01.log` line 26. |
| `D2-disable-A-LOGIN` | The sole override disables A-LOGIN. Seven web findings, two auth findings and X-PROBE remain. W-LOGIN retains W3–W7. X-PROBE retains W9–W12 and A6–A8. A1–A5 are parsed, timed and newly uncited. The W26 diagnostic remains. |

**Independent review.** A fresh reviewer with no inherited conversation materialized both cases using the documented generator. The reviewer compared the physical bytes to the supplied blocks, traced row references and group memberships, and checked both inventories.

| Criterion | Observed result | Verdict |
| --- | --- | --- |
| Neutral input names | Both format mappings and the renamed auth clock were correct. Every I1 group and cross-file window matched. The sole diagnostic cited the renamed web file at line 26. | Pass |
| Disabled prerequisite | Only A-LOGIN was disabled. The ten remaining findings included X-PROBE with its original seven-row window at 10:00:09–10:00:12 UTC. Only A1–A5 became uncited. The expected outcome was complete with a zero exit and the W26 diagnostic. | Pass |
| Reproducible amendment | Both cases materialized. All 15 hashes matched the approved inventory. The first 165 oracle entries reproduced the original hash `35ad32854276ef7284d437e7f9142ac037fe62b13b6613990b647cced7109204`. | Pass |

The user approved the fixture design and both additions. The independent pass verifies their expected results. Actual findings and resource measurements await CLI implementation.
