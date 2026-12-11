# Acceptance matrix author check · 2026-12-11

**Artifact checked.** `work/acceptance-matrix.md`, SHA-256 `6F4605072F755A9BB3FC02F4668C1173F05219A022CCF945469E71AE87B2B0FE`.

| Criterion | Method | Expected and observed result |
| --- | --- | --- |
| Input fidelity and coverage | Hash the original brief, extract each fenced example in memory, expand each inventory range, and compare its row count and membership to the original. | Original brief hash matches the setup record. Each of the 33 web and 12 auth rows occurs exactly once in its inventory, including W26. |
| Counts and controls | Recount source addresses, methods, statuses and SSH/sudo types. Check the distinct paths, repeated API lines, search controls, and source intersection separately. | 32 web records parse, with 14 sources and a 21/11 GET/POST split. Status totals match the matrix. Auth splits into 10 SSH and 2 sudo records. Both cross-file source IPs match. W14/W16 have the two clause indicators, W15 has neither. W18–W24 contain seven distinct paths. W28–W30 are three identical physical lines. |
| Rule predictions | Trace each rule in §2 to sample lines, compare counts against the inventory, and sum by rule family. | 23 web lines and 9 auth lines contribute evidence, leaving 11 routine controls, A12 as context and W26 as malformed. The configured logical findings total 7 web, 3 auth and 2 cross-file. |
| Acceptance scenarios | Read the cases against the user decisions and the brief. Check unique case identifiers in the scenario tables. | 29 cases cover input modes, output, controls, configuration, time policy, input errors, quality, operating context and submission. A first counting expression included inventory labels alongside test identifiers. Restricting the count to scenario identifiers resolved the check. |

**Verdict.** Pass for the authored matrix at this snapshot. These are document and sample-data checks. Runtime behavior, load measurements, clean-checkout reproduction and public access require later verification.

## Recheck after independent findings

The revised matrix has SHA-256 `FEB9873270A12089B810A79AC28875D17459606B3E2C49EA61F8DC5D90A55410` and 30 distinct acceptance cases. At the repeated New York wall time in T7, the two offsets resolve to 05:30 and 06:30 UTC according to the local timezone database. Supplying -05:00 selects 06:30 UTC. For T9 the author removed only W12's timestamp from an in-memory copy of the input. Its traversal indicator survived. The timed evidence for that source was exactly W9–W11 and A6–A8. The proposed rules still yield a standalone W12 finding and a cross-file probe finding, giving 12 findings overall. Both affected specification checks pass.
