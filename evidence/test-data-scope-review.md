# Test-data scope review against the assessment brief

On 2026-12-12 a fresh independent QA reviewer compared the test data and proposed in-memory file CLI with the original task. The reviewer worked read-only with no inherited conversation or prior verdicts.

**Reviewed inputs.** The [brief](../brief/qa-assessment.md) had SHA-256 `121c8af99628cddf1386b6903c36fe6102555b823b44daa1951fcefed22f86e8`. The [approved matrix](../work/acceptance-matrix.md) had SHA-256 `93373f2169dc50e4b789a0f71bb3a329ed97a111446c7a90541124e5104899fc`. All 15 files in the [frozen inventory](test-data-sha256.txt) matched their hashes. The inventory SHA-256 was `355844fab114b3002fd50d17a2e31342f6d033253451c2b03a2a288cb7094c02`.

| Criterion | Method and expected result | Actual result and verdict |
| --- | --- | --- |
| File input, parsing and settings | Compare the supplied blocks with baseline bytes. Trace single-file, partitioned-file and configuration cases to the brief. | Both files matched. W26 alone was malformed. The single-file cases expect seven web or three auth findings. D2 checks removal of one path finding or two SQL findings by configuration. **Pass for design.** |
| Detection and correlation | Trace the baseline positives and controls to physical occurrences and compare the two cross-file expectations. | The login relationship has four failures on each side followed by an HTTP 200 and an explicit SSH acceptance. The other pair connects denied admin requests with three distinct invalid SSH users. Benign punctuation, duplicate requests and mismatched sources or times have appropriate expectations. Seven web, three auth and two cross-file findings are supported. **Pass for design.** |
| Actionable output | Inspect O1 for traceable evidence, interpretation and a concrete investigative action. | O1 closely covers three examples. It preserves uncertainty about the web login and the unknown IP on the sudo event. The reviewer recommended checking basic usability for every emitted finding when running the CLI. **Pass for design. CLI output unverified.** |
| Production and submission scope | Regenerate both workloads and trace production and release obligations to the brief. | All four generated file hashes matched. Both sizes preserve the same four expected findings. A finite-file benchmark and discussion of continuous use fit the task. Measurements, clean-checkout commands, approved transcript and public access await later steps. **Pass for planned coverage. Execution unverified.** |

## Reviewer disposition

The reviewer recommended closing fixture design and keeping the frozen expectations. The detailed overlapping-window rules, per-line clock offsets and long-lived-source scenarios already exceed the examples in the brief. Further expansion would add little value before an analyst can inspect actual CLI output. The user's scope decision makes Q4 and Q5 design discussion. Measured evidence will come from the 1,000- and 10,000-line finite-file runs.

The reviewer identified two public-CLI checks that can reuse I1. Both can run alongside the existing configuration and file-input tests.

| Check for implementation | Expected result |
| --- | --- |
| Give the two original files neutral names. Use the documented format-selection behavior and associate the original auth clock with its new filename. | Retain 45 rows, 44 recognizable events, the same seven web, three auth and two linked findings, and the malformed diagnostic at web line 26. Findings and diagnostics cite the actual filenames and physical lines. |
| Disable only A-LOGIN in the baseline settings. | Remove the local A-LOGIN and its dependent X-LOGIN. Keep W-LOGIN, X-PROBE and their expected evidence. Expect seven web, two auth and one cross-file finding, ten total, plus the W26 diagnostic. |

The coordinating author independently confirmed that every nonempty mapped filename in the frozen oracle starts with `web` or `auth` and that no run explicitly disables A-LOGIN. The author traced the ten-finding expectation to the original local groups and relationship prerequisites and reran the verifier for all 165 cases. The new checks remain recommendations for implementation. User acceptance of the stage is separate from the independent verdict.

**Subsequent decision.** The user accepted both additions and approved the test data and stack. The [amendment record](test-data-verification.md#2026-12-12--approved-additions-and-final-fixture-inventory) identifies the 167-case version.
