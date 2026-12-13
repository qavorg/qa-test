# Final assessment review

**The local candidate meets the technical goals of the original brief for the two supplied log formats. The public submission is incomplete.** All three README sample scans produced the expected findings on Windows. The combined scan and all 311 tests passed from clean candidate checkouts on both Windows and GNU/Linux. GitHub’s private `master` still points to a fixture checkpoint that lacks the analyzer.

## What the assessor can verify

| Requirement from the brief | Result on the local candidate |
| --- | --- |
| Accept one or more files | Web alone produced 7 findings and auth alone with its clock produced 3. Supplying both produced 12. The CLI reports skipped duplicate inputs, partial reads and empty inputs. Options work before the list of filenames. |
| Parse both supplied formats | The baseline fixtures reproduce the two supplied samples line for line. The combined scan counted 45 physical lines, parsed 44 events and identified web line 26 as malformed. The configured auth year and zone resolved all 12 yearless auth records. |
| Detect suspicious activity using configurable rules | All 11 rules matched the accepted baseline expectations. Disabling A-LOGIN removed its SSH finding and the dependent X-LOGIN association, leaving 10 findings. Tests vary rule thresholds, routes, windows and other settings. |
| Correlate findings where relevant | X-LOGIN cited web lines 3–7 and auth lines 1–5. X-PROBE cited web lines 9–12 and auth lines 6–8. Tests also check the members of each overlapping window and cases where similar activity must remain unlinked. |
| Present clear, actionable findings | Full output identifies the rule, source or actor, physical references, UTC bounds where known, observed reason and a specific investigation step. Results, summary and full are covered by 41 focused tests. Two wording defects are listed below. |
| Demonstrate quality engineering and AI collaboration | Expected results were reviewed before implementation. The suite includes 167 migrated scenarios and 23 manual cases with real files. It checks outputs, error handling and preservation of evidence. The decision log and text transcript record assumptions, reviewer disagreements and corrections. |
| Consider continuous, high-volume operation | The design explains memory growth, dense correlation windows, rotation, lateness, checkpointing, eviction and replay. The finite benchmark verified four findings and zero diagnostics at both 1,000 and 10,000 rows. The brief asks for production considerations. Live ingestion, sustained-load tests and production capacity targets were outside the agreed implementation scope. |
| Supply a public GitHub repository with the solution, run instructions and AI history | The local candidate has all three artifacts. The current remote is private and its default branch lacks the analyzer and the accepted test suite. The final transcript cutoff and exact public copy still need the user’s approval. |

The [verification record](../evidence/final-assessment-verification.md) gives the checked versions, commands and independent results. The [original brief](../brief/qa-assessment.md) sets the requirements.

## Findings for the project owner

| Priority | Observed behavior and impact | Proposed disposition |
| --- | --- | --- |
| Submission blocker | The remote default branch is private at `14d02b9`. A recipient cannot obtain the reviewed solution from it. | Review the final file list, history and redacted transcript at an agreed cutoff. With explicit publication approval, publish that candidate and verify the link without authentication. |
| Report accuracy | A single physical file containing both supplied logs produced two valid web/auth associations. The text called both “cross-file” although every reference named the same file. | Label these as web/auth correlations or derive the physical-file label from the evidence. Cover a mixed file as well as two separate files. The cited lines identify the sources today. |
| Report accuracy | With `A-LOGIN.minimum=1`, one SSH failure correctly raised a finding. Its reason said “Repeated SSH failures”. | Use the observed number of failures in the explanation. Add a one-row assertion for the reason as well as the count. |
| CLI usability | Putting `--config` between two filenames made the CLI reject the second filename and exit 2. Passing options first worked. | The README now shows the working order explicitly. Supporting interleaved options would remove this restriction. |

The three operator-facing issues concern the accepted application. This review documents them for a separate implementation decision. The README includes their current behavior.

## Project mark

The brief provides no numerical grading rubric. This is a review mark with explicit weights. The delivery points recognize the local transcript and its reconciliation, with six points reserved for a verified public submission.

| Area | Awarded | Basis |
| --- | ---: | --- |
| CLI input and parsing | 19 / 20 | Correct results on the supplied formats and data-quality cases. Interleaved option placement costs one point. |
| Configurable detection and correlation | 25 / 25 | Exact findings, linked evidence and configuration changes verified. |
| Clarity and actionability | 12 / 15 | Physical provenance and follow-up guidance are present. The mixed-file label costs two points and the one-failure wording costs one. |
| Quality engineering and reproducibility | 20 / 20 | Independent oracle, static regressions, documented setup and two clean, zero-skip platform runs. |
| Production considerations | 10 / 10 | Design and finite measurements cover the agreed brief with explicit operating limits. |
| Submission materials and delivery | 4 / 10 | AI history is present locally. The complete candidate still needs authorized public delivery. |
| **Total** | **90 / 100** | **Technical subtotal 86 / 90. The mandatory public-repository requirement is open.** |
