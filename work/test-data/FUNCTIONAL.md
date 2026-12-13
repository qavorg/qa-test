# Functional fixtures

Every directory in [cases/](cases/) under a behavior group is one independently runnable scenario. Its `expected.json` contains the exact CLI arguments, exit code, summary, input digests, UTC by physical reference, diagnostics, local findings, shared windows and uncited rows. Pytest reads this file and the logs directly. See the [README walkthrough](../../README.md#add-a-case) to add a scenario.

References use the supplied filename and 1-based physical line. A local finding's `id` is a label for expected pairs. The tests compare the content of both pair endpoints independently of the CLI's display numbering. Compare windows separately and preserve repeated occurrences even if two rows contain identical bytes.

Logs are stored byte-for-byte, including empty inputs, controls and invalid UTF-8. A directory or denied-read case declares its required filesystem state in `filesystem`. Pytest sets it up on a temporary copy. An input intentionally missing is listed only in `args`.

The first 167 scenarios come from the approved fixture revision. Their oracle and generators are available in its Git history. The [migration record](../../evidence/test-refactor-verification.md) describes the transfer. Each current case has one editable expectation.

## Case index

| Case ID prefix | Scope |
|---|---|
| I1–I4, P2 | Combined, reversed arguments, single source, split input and controls. I1 also covers P1, O1, O2 and E5. |
| I1-neutral-filenames | Original I1 rows in `part-01.log` (web) and `part-02.log` (auth). The CLI recognizes their content and the case config supplies the 2025 UTC clock for `part-02.log`. Expect 7 web, 3 auth and 2 cross-file findings, with every reference under the new filenames, including the diagnostic at `part-01.log` line 26. |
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

## Operator and supplemental checks

The [manual cases](cases/manual/) include all 23 supplied logs. Their extra config files exercise the original invalid-setting and source-clock invocations. [Focused regression data](regressions/) supplies byte-sensitive records, numeric boundaries and duplicate-path controls. The [workload pairs](performance/) use a separate correctness oracle and an optional GNU/Linux measurement command.
