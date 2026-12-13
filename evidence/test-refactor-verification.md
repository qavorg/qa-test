# Static test suite verification · 2026-12-13

The [source and fixture inventory](test-refactor-sha256.txt) identifies the final 641 reviewed files, including the coverage map. Its SHA-256 is `47b5da894f91a3b6d3867e2b25d23f08ef42cde45cc9bd0a114965999b3a266e`. All five application modules matched their [accepted hashes](manual-review-implementation-sha256.txt). The [approved plan](../work/test-automation-plan.md) defines the migration criteria.

## Author's self-check

| Check | Expected and observed |
| --- | --- |
| Original outcomes | Captured all 191 original pytest IDs and an exact pre-refactor copy. Ran it with the original fixture inventory and operator files against the accepted application. With real directory links available, **191 passed in 21.77 s**, zero skips. A restricted-host run had 190 passes and one directory-link skip. |
| Input and expectation parity | Checked all 251 declared functional log instances against their original input hashes. Reversed the case-local physical references to the original row labels for **every** one of the 167 oracle records. Arguments, clock/rule settings, exit class, counts, UTC times, diagnostics, complete local groups, pair endpoints, individual windows and uncited rows all matched. The two denied-read placeholders and expected missing/directory conditions were retained. |
| Supplemental inspections | Checked the original P1 field expectations against their relocated physical-line representation, the O1 wording guidance, O2 counts and T7 candidates/selected instant. T1 continues to compare the clock reported per source against its supplied year and zone. The original fixture oracle and generators are traceable in Git at revision `14d02b9`. |
| Manual regressions | All 23 source logs matched the operator's original bytes, including zero-byte, invalid UTF-8, numeric and control cases. Checked the two supplied configs, with the auth clock path rebased to its case directory. Dedicated invocations cover configured authentication, invalid config, missing input, partial input and duplicate spellings. No scratch data is required for collection or execution. |
| Static checkout | Exported 645 source files from a temporary Git index made from the working source, including scoped Git attributes. All **302 log files** matched byte-for-byte after checkout. Confirmed the export contained no scratch directory, generators or original JSONL oracle. Used the installed project interpreter for the replay. |
| Current suite | **311 passed in 26.46 s**, zero skips on the corrected clean export. The earlier export also passed 311 in 25.25 s. Both included real read denial and the linked-directory case. Static case checks cover all 167 original cases and all 23 manual logs. The original 191 test items and their replacement IDs appear in the [coverage map](test-refactor-coverage.csv). Splitting parametrized behaviors, exercising the remaining operator files and adding the inventory and workload checks account for the new item count. |
| Report levels and README | The 41 tests in the reporting module include explicit totals-only, one-line summary, full windows/advice, default equivalence, valid JSON and invalid compact JSON. Other modules cover errors and notices at all three text levels. The documented CLI baseline examples yielded 7, 3 and 12 findings. The named C4 test passed, and the guide's CLI command reported the two expected windows. |
| Maintaining a case | In a disposable export, copied B2-below and added a third denied admin request. Filled in the expected W-ADMIN finding from the three physical rows and updated its input digest. Running it by its new ID discovered the folder and passed without changing Python or a central list. |
| Sensitivity to a wrong window | In a disposable C4 copy, replaced one expected member of the first shared window. The change preserved the number of members and the union across windows. Pytest failed the named case at the relationship comparison. |
| Workload separation | Pytest reads the two static input pairs and checks their output against the existing correctness oracle. It runs no timer. Separately invoked the optional GNU/Linux command on the same 1,000 and 10,000 rows. Both sizes returned four verified findings and zero diagnostics. This replay covered the existing finite workloads only. |

### Coverage by behavior

| Original assertions | Where they run now |
| --- | --- |
| Frozen functional contract and file digests | [Static case comparison](../work/tests/test_cases.py) checks status, counts, run/row diagnostics, raw physical rows, resolved times, finding and window multiplicity, attribution, pair endpoints and uncited evidence. |
| Branches formerly embedded in the general test | [Parsing checks](../work/tests/test_parsing.py) for P1/T1/T7, [reporting](../work/tests/test_reporting.py) for I1/O1/O2, and [input errors](../work/tests/test_input_errors.py) for P2 and the denied-read E3 text outcome. |
| Wider C5 join and pre-scan missing config | Named tests in parsing and input errors retain exact window membership and the configuration diagnostic. |
| Real numeric/control inputs and raw evidence | Case expectations check the affected field and physical location. Named decimal, control, JSON round-trip and carriage-return tests supplement those expectations. |
| Repeated arguments, clocks and links | [Path and clock tests](../work/tests/test_paths_and_clocks.py) cover both orders, first-spelling evidence, notices, coalesced/conflicting clocks, distinct files and a real linked directory. |
| Benchmark oracle | [Workload correctness tests](../work/tests/test_workloads.py) and the separate [timing runner](../work/tests/benchmark.py) share the same evidence comparison. |

## Independent verification

A fresh read-only reviewer checked the initial manifest `8c836eae029fac3cbcdc9889a53599bdb6397e73fe2e475efe518c0987aa4b57`. Their clean suite had 310 passes and one directory-link capability skip. They independently matched all 167 original oracles, 251 input digests, 348 local findings, 76 individual cross windows and all 191 mapping rows.

The reviewer found one lost input combination. The old clock test used UTC for a sole absolute key and used +0000 when coalescing both key spellings. The initial refactor supplied +0000 for every absolute key. The author restored all three original configurations in both argument orders. All six focused checks passed. The coverage map now names each combination. All 640 manifested source files matched the corrected clean export byte-for-byte. The remaining manifest entry is the coverage evidence CSV.

The test and fixture directories were staged in the actual local Git index for review. All 302 log blobs matched their working-file bytes, including CRLF, missing final terminators, invalid UTF-8 and control-character cases.

### Final independent verdict

The reviewer verified all 641 entries in the corrected manifest.

| Criterion | Reviewer method, expected and actual result | Verdict |
| --- | --- | --- |
| Frozen evidence | Reconstructed and compared the 167 oracles and all input digests, including 348 local findings and 76 shared windows. A deliberate multiplicity error in a disposable C4 expectation failed at the window comparison despite an identical combined evidence set. | Pass |
| Regression mapping | Collected both suites and confirmed that every one of the 191 old node IDs maps to collected replacements. Replayed all six corrected clock cases and verified the original declarations and argument orders. | Pass |
| Operator inputs | Compared all 23 log files byte-for-byte, checked both configs and verified that the relocated clock key preserves its setting. The clean suite exercised the operator fixtures without scratch inputs. | Pass |
| Maintainability | Inspected static discovery, direct physical references, shared subprocess access, named tests and function docstrings. The suite uses a single CLI process runner. | Pass |
| Report levels and README | Independently ran the 41 focused report tests, reproduced the 7/3/12 CLI handoff, replayed C4 and followed the README to create and run a three-row case in a temporary copy. | Pass |
| Workload separation | Both static workload correctness checks passed during ordinary pytest. The reviewer traced the GNU timing command separately to the same inputs. | Pass |

The reviewer's old suite returned **190 passed, one skipped**, and the corrected clean suite returned **310 passed, one skipped**. Their environment denied both methods of creating the directory alias. Its independent execution there remains unverified. The author verified the real link on the final revision in the zero-skip run. A review tool emitted machine-local path metadata. The evidence records only project-relative references. User acceptance of this test suite remains pending.
