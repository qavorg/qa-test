# Final assessment verification · 2026-12-13

## What was checked

The original [brief](../brief/qa-assessment.md) has SHA-256 `121c8af99628cddf1386b6903c36fe6102555b823b44daa1951fcefed22f86e8`. Both baseline inputs matched their corresponding blocks line for line. The user's acceptance of the application and refactored tests preceded this whole-project review.

The fresh reviewer started from the 641-entry [refactor inventory](test-refactor-sha256.txt) with SHA-256 `47b5da894f91a3b6d3867e2b25d23f08ef42cde45cc9bd0a114965999b3a266e`. Only the root README and performance README differ from that inventory at the end of this review. Their final SHA-256 values are `2eb2faba3a290ee5434c5d144397575c5bfde05034b02643a6b2320dd3c20169` and `b32536c02cceef42bbcfd3d7d825c5a1234299197dd2068e9ec0acc198819352`.

The author assembled the non-ignored candidate files in a temporary local Git repository and cloned it. The fresh checkout started with an empty Git status, 672 tracked files and no virtual environment. The runnable content under `work/` comprises 634 files. Their aggregate SHA-256 was `082530338f9c09a1213c662241938c88679f3211a023a69fd7345cbf98621c66` in the working source and Windows clone. To reproduce it, take the Git candidate paths under `work/`, omit Markdown and `.gitkeep`, and sort by repository-relative path using forward slashes. Hash each file, converting CRLF to LF only for Python files and `work/sample-config.json`. Hash the UTF-8 concatenation of lowercase hex digest, two spaces, path and LF for each entry. All log bytes are hashed verbatim. Git's Windows checkout converted line endings on 14 Python files and the sample config.

## Author's self-check

| Execution from a clean checkout | Expected | Observed |
| --- | --- | --- |
| Windows PowerShell, Python 3.13.5. Create `.venv`, install `work/requirements-test.txt`, run the three text examples and combined JSON. | Successful setup. 7 web, 3 auth and 12 combined findings. | All four scans exited 0. Combined output had 45 lines, 44 events, web line 26 malformed, zero unresolved times, 10 local findings and two associations. Both windows cited the exact rows listed in the [assessment review](../work/final-assessment-review.md). |
| Windows full and selected README pytest commands | Every selected test passes, including the directory-alias check in the full run. | Full suite 311 passed in 26.02 s, zero skips. C4 alone passed. The report module passed all 41 tests. The workload-only command passed both tests. The guide's C4/T7/E3 selection passed nine tests. |
| GNU/Linux, Python 3.13.18. Clone in a fresh directory, create `.venv`, install the pinned requirements, run the combined CLI and the full suite. | Same combined output and passing tests. | 12 findings, then 311 passed in 9.33 s, zero skips. The base Ubuntu interpreter lacked the optional venv bootstrap package. A temporary Python installation with venv support provided the documented prerequisite without changing system packages. |
| README levels, alias and guide examples | Identical totals, progressively more evidence, one duplicate notice, two C4 windows. | Results/summary/full emitted 3/15/63 lines. An absolute alias produced one skip. C4 had 12 physical references in each of two windows. The real oversized input produced a size diagnostic followed by a finding. The manual route sample displayed the escaped control. |
| Disable A-LOGIN on the supplied pair, retaining its clock | A-LOGIN and X-LOGIN disappear. | Ten findings remained, including X-PROBE. |
| Optional GNU/Linux benchmark, Python 3.14.4, GNU time | At each input size the oracle verifies four findings with exact evidence and zero diagnostics. | 1,000 events in 0.07 s, peak RSS 19,516 KiB. 10,000 events in 0.16 s, peak RSS 42,476 KiB. These are individual finite runs. |

## Additional operator checks

1. Combined the two supplied samples into one file and attached the sample auth clock to that path. The CLI returned two valid associations, all citing the same filename. The count still described them as “cross-file”.
2. Used the first supplied SSH failure and a clock with `A-LOGIN.minimum=1`. The single cited row qualified. Its explanation asserted repeated SSH failures.
3. Passed the web filename, then `--config` with the sample config, then the auth filename. The CLI rejected the second filename and exited 2. Passing options before the two filenames succeeded.

## Delivery and transcript checks

Authenticated read-only GitHub queries returned `PRIVATE`, default branch `master`, and commit `14d02b9e66717503aacd3c23fc8318d12f3b21b3`. Its Git tree contains an earlier transcript and fixture set. It lacks `work/analyze_logs.py`, the current suite and the dependency file. The temporary review clone demonstrates the complete local candidate. The existing remote cannot serve as the public submission.

The author checked the five reachable commits and 47 distinct historical file blobs, plus the 672 files assembled before adding this review. A scoped search for personal home-directory paths and common token or private-key signatures returned zero matches. These checks cover named patterns. The final proposed commit, its history and the transcript at the publication cutoff still require inspection and approval.

The author reconciled exchanges 1–22 with the five project chat records. All 103 primary user and assistant entries were accounted for, including the refactor closing reply carried into exchange 23. Setup redactions matched the surrounding source wording and the selected answer matched the recorded reply. The transcript header identifies editorial labels, privacy redactions and omitted environment/tool metadata. Exchange 23 adds the final-review dialogue and substantive reviewer responses. The closing reply belongs in the next snapshot. Acceptance of the exact public copy and the evaluator's acceptance of the redactions remain open.

## Independent verdict

A fresh read-only assessor checked the original 641-entry candidate inventory, ran the CLI and tests in an isolated Windows copy and inspected the assessment against the brief. The substantive responses appear in [transcript exchange 23](../TRANSCRIPT.txt).

| Criterion | Reviewer observation | Verdict |
| --- | --- | --- |
| Inputs and formats | Independently matched the supplied fixture rows, reproduced 7/3/12 findings, and located the single malformed row. The interleaved option exited 2. | Pass for required inputs and formats. |
| Configurable detection and correlation | Disabling A-LOGIN removed exactly two findings. Both supplied cross-file memberships matched, as did the two individual 12-row C4 windows. | Pass. |
| Actionable output | All 12 default full findings offered investigation guidance. The reviewer reproduced the incorrect physical-file label and “Repeated” for a one-row finding in both JSON and summary. | Pass on baseline. Fail on the two wording checks. |
| Quality and production context | 310 passed, one directory-link test skipped in 31.32 s because the reviewer’s host denied link creation. Both workload correctness checks passed. The guide covers rotation, lateness, retention and replay. | Pass. Independent GNU/Linux timing and execution of the skipped test on this host are unverified. |
| Run instructions and collaboration history | The reviewer replayed the baseline using an installed environment and checked the author's clean-install results and transcript reconciliation. | Pass for local use. Final transcript approval is unverified. |
| Public delivery | The reviewer inspected the local Git tree at the revision identified by the author's authenticated query. It lacks the CLI. | Fail for the current remote. |

The reviewer confirmed the 90/100 arithmetic and flagged an overbroad platform claim in assessment SHA-256 `4299a248fe4e2cf4cb36466b3db329665744e3de2d319937ac9c6dec3f6295d5`. The author specified the three sample commands on Windows and the combined command and suite on both platforms. The reviewer independently checked the revised opening and verified final assessment SHA-256 `dce32e37c379e8053f6140f7ca263a8610669a6faa50724279e08686e8e9b143`. **Correction verdict: pass.** The application observations and release gate stand.
