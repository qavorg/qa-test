# Independent acceptance matrix review · 2026-12-11

## Initial review

I independently reviewed `work/acceptance-matrix.md`, SHA-256 `6F4605072F755A9BB3FC02F4668C1173F05219A022CCF945469E71AE87B2B0FE`. The sample counts and predicted findings pass. Two test-specification details need revision.

| Criterion | Method and expected result | Actual result | Verdict |
| --- | --- | --- | --- |
| 1. Requirement coverage | Traced each explicit brief requirement and the confirmed clock policy to a matrix entry. | I1–I4, P1, D1–D3, O1–O2, T1–T8 and Q1–S2 cover input, parsing, configurable detection, actionable output, correlation, quality, operating context, AI history and public submission. The confirmed unresolved-time policy is stated accurately. | pass |
| 2. Sample inventory and findings | Parsed both brief code blocks independently, counted physical rows and fields, then grouped matching events by source and inclusive time window. Expected the inventory and §2 evidence to reconcile. | Web has 33 lines, 32 events, 14 IPs, 21 GETs and 11 POSTs. All seven status counts agree. Auth has 12 events, comprising seven failures, two acceptances, one closure and two sudo records. Both shared IPs match. I reproduced all seven web findings, three auth findings and two joins with the listed evidence. The 45 rows partition into 32 finding-evidence rows, 11 routine controls, one context row and one malformed row. | pass |
| 3. Observable acceptance conditions | Traced single-file, configuration, invalid-input and unresolved-time cases. Expected a case that detects accidental inclusion of an unresolved event in cross-file evidence. | I2–I3, D1–D3 and E1–E6 have observable outcomes. T5 removes a prerequisite for a join. It leaves one distinct regression unchecked. An implementation could attach an unresolved W12 to X-PROBE using only its IP and still pass these cases. | fail |
| 4. Decision status, reproducibility and scope | Checked which choices the user confirmed, whether material fixtures have an independent expected result, and which claims require later execution. | Confirmed choices and proposed settings are distinguished. Runtime, scale and publication evidence are correctly pending. T7 leaves its regional zone, repeated local time, authoritative offset and exact expected UTC instant unspecified. | fail |

For criterion 3, add a full-sample variant with only W12’s timestamp removed. Expect a time diagnostic at W12, its standalone traversal finding, and an X-PROBE finding supported by W9–W11 and A6–A8. W12 must be absent from the join. The total stays at 12 findings, so the check must inspect evidence membership.

For criterion 4, give T7 a concrete repeated hour and an exact UTC oracle. For example, `2025-11-02 01:30` in `America/New_York` is ambiguous without an offset. With authoritative offset `-05:00`, expect `2025-11-02 06:30 UTC`. A-SUDO should still match in both runs.

CLI execution, high-volume behavior and publication remain **unverified** under this read-only matrix review.

## Review after correction

**All four criteria pass** for `work/acceptance-matrix.md`, SHA-256 `FEB9873270A12089B810A79AC28875D17459606B3E2C49EA61F8DC5D90A55410`.

| Criterion | Independent check and result | Verdict |
| --- | --- | --- |
| 1. Requirement coverage | Traced the revised cases to the confirmed clock policy. The matrix retains coverage of every explicit brief requirement. | pass |
| 2. Sample inventory and findings | The baseline counts agree with the independent recount of 45 physical lines, 44 recognizable events, one malformed row, 11 routine controls and one context row. The predicted findings remain seven web, three auth and two cross-file. | pass |
| 3. Observable acceptance conditions | For T9, removed only W12’s time and regrouped the resolved events by source. X-PROBE retains exactly W9–W11 and A6–A8, spanning two seconds. W12 still supports one standalone W-TRAVERSAL finding and contributes to no timed or cross-file finding. All 12 findings survive. W12 and W26 have distinct diagnostics. | pass |
| 4. Decision status, reproducibility and scope | Checked T7 with the `America/New_York` time-zone database. On November 2, 2025, both 05:30 UTC and 06:30 UTC map to 01:30 local. The supplied offset `-05:00` selects 06:30 UTC. A-SUDO matches once in either run. I counted **26 numbered CLI and data-quality scenarios**, plus four quality and submission checks, for **30 numbered checks**. Proposed settings, confirmed decisions and pending execution remain distinguishable. | pass |

Both previous findings are resolved. CLI behavior, load measurements, clean-checkout reproduction and public access remain **unverified**. This read-only review verified the specification and its expected results.
