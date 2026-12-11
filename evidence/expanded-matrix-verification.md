# Expanded acceptance matrix verification · 2026-12-11

## Author self-check

Reviewed `work/acceptance-matrix.md` at SHA-256 `8E9D54BF2B6053B74CE622466A92C23469862D42AB13757917BA7B76E93A2199`. The previously reviewed matrix was `FEB9873270A12089B810A79AC28875D17459606B3E2C49EA61F8DC5D90A55410`.

| Criterion | Method | Expected and observed result |
| --- | --- | --- |
| Sample regression | Compared the inventory with the previous matrix, expanded its row references and recounted statuses and auth types against the original brief. Reviewed the rule totals. | All 45 original rows are accounted for once, including 44 recognizable events and one malformed line. The 7 web, 3 auth and 2 cross-file predictions are preserved. The brief hash matches the setup record. |
| Coverage | Traced B1–B8 to six count rules, two join rules and three per-record rules. Counted the numbered cases independently and checked distinct identifiers. | 44 CLI/data case families and 7 quality/submission checks, giving 51 numbered entries. Parameterized rows contain multiple checks. |
| Correlation | Enumerated eligible five-second intervals over the elapsed times in C3–C6, checked both local thresholds and removed duplicate or strictly contained evidence sets. Traced C6's three distinct invalid usernames per interval and the separate traversal times. | C3 yields exactly one 10-row set at 8–13 and zero after moving the auth records. C4 yields two 12-row sets under one relationship. C5 yields zero. C6 yields two same-source relationships with nine rows each and excludes the traversal events. |
| Operating context and QA independence | Read the pass conditions for Q3–Q5 against the approved workflow and the user's concerns. | Q3 requires independent preparation, separate review and frozen expectations before implementation. Q4–Q5 hold rate, keys and lateness under control, vary duration or load, check working memory and retained state, account for external evidence and test safe reclamation. Operational bounds and workload values await test design. |

**Author verdict.** Pass for the specification at this snapshot. Execution results and memory measurements are pending.

## Independent review of the first revision

**Independent read-only review of `work/acceptance-matrix.md`**  
SHA-256 `8E9D54BF2B6053B74CE622466A92C23469862D42AB13757917BA7B76E93A2199`

| Criterion | Verdict | Expected and observed |
| --- | --- | --- |
| 1. Baseline, boundaries and negatives | **Fail — join count coverage** | I recounted the brief. Its 45 lines yield 44 recognizable events and one malformed line at W26. The test settings predict 7 web, 3 auth and 2 cross-file findings. B1–B6 cover local count and time boundaries, and B8 covers all three content rules. B7 varies elapsed time while keeping both sides exactly at threshold. It leaves the one-below and one-above count cases inside the shared interval untested for each side of both joins. |
| 2. Aggregation, order and cross-file evidence | **Pass** | I traced the grouping keys and enumerated inclusive five-second intervals using physical occurrences and distinct usernames where required. C3 has one interior set at 8–13 and none after the shift. C4 has one pair with two twelve-row sets at 0–5 and 1–6, covering fourteen distinct rows. C5 has no qualifying interval. C6 has two pairs with nine rows each at 6–11 and 36–41. Both traversal rows fall outside. C1–C2 specify exact four-file relationships and separate eligible counterparts. G3 verifies membership and physical references after reordering. Including C4 in G3 would exercise reordering on a pair with multiple maximal windows. |
| 3. Long-running memory and correctness | **Pass** | I traced Q4–Q5 against a single continuously active key. Extending duration at fixed load tests for retained history even when the open-finding count stays at one. Exact early, interior and late evidence, a predeclared budget and tolerance, live and peak memory, separate output and spill costs, and post-drain reclamation make the check measurable. Runtime results remain unverified. |
| 4. Independent fixtures, case count and scope | **Pass** | I counted 51 uniquely identified acceptance cases and obligations in sections 3–4, including families with multiple runs. Q3 places independent authorship, separate review and frozen expectations before implementation. The fixture deliverable requires matrix acceptance and separate approval. |

**Correction requested.** Extend B7 for each join by varying each side independently to one below, exactly at and one above its threshold **inside the common interval**. Keep the opposite side qualified. In the below-threshold variant, place the missing trigger just outside the common interval so both local findings still exist. Expect 0, 1 and 1 relationships, with exact evidence in both positive cases. For the auth side of X-PROBE, count distinct invalid usernames.

## Author correction and recheck

Revised matrix SHA-256 `93373F2169DC50E4B789A0F71BB3A329ED97A111446C7A90541124E5104899FC`. B7 now exercises 12 independent count variants across the two sides of the two joins. The author enumerated the valid common intervals and checked local grouping completeness. In all below cases the second-6 row completes the local finding only. In the positive cases the unique set has 8 or 9 references for X-LOGIN and 6 or 7 for X-PROBE. G3 now also permutes the C4 repeated-window case. The number of numbered families remains 51.

The final record check matched both reviewer replies to the transcript and verified the matrix hash and document links. Git's whitespace check flagged the first reviewer's two-space Markdown line break in the transcript. The transcript preserves that formatting.

## Independent recheck

**Independent review passed all four criteria.** I verified `work/acceptance-matrix.md` at SHA-256 `93373F2169DC50E4B789A0F71BB3A329ED97A111446C7A90541124E5104899FC`.

| Criterion | Verdict | Verification |
| --- | --- | --- |
| Baseline and rule boundaries | Pass | The baseline remains 45 lines, 44 recognizable events, one malformed line and 12 predicted findings. I enumerated all twelve revised B7 variants. Both local findings survive every run. Varying either side yields 0, 1 and 1 relationships below, at and above threshold. Positive X-LOGIN sets contain 8 or 9 references. Positive X-PROBE sets contain 6 or 7, counting distinct invalid usernames on the auth side. The second-6 trigger completes only the local finding. |
| Aggregation, order and cross-file evidence | Pass | C3–C6 retain their verified predictions. G3 now explicitly checks C4 under reversal, shuffling and file argument reordering. The expected result is one pair with two twelve-row sets at seconds 0–5 and 1–6. Fourteen distinct physical references must map back to their actual rows. |
| Continuous processing and memory | Pass | Q4–Q5 specify fixed-load duration comparisons, in-policy late arrivals, exact evidence, predeclared memory limits, separate storage costs and post-drain reclamation. Runtime measurements await execution. |
| Independent fixtures and scope | Pass | The matrix contains 51 named cases and obligations. Q3 requires separate authorization for fixture authorship, a different reviewer and frozen expected results before implementation. |

The revision resolves the earlier B7 finding. User acceptance remains pending.

## Local commit packaging review after user acceptance

**Independent packaging verdict: pass for local commit review.**

| Criterion | Verdict | Expected and observed |
| --- | --- | --- |
| Staged scope | Pass | Enumerated the index against `0324af4`. Exactly the nine approved files are staged. The brief’s SHA-256 matches `HEAD`. |
| Matrix identity and review | Pass | The staged matrix hashes to `93373F2169DC50E4B789A0F71BB3A329ED97A111446C7A90541124E5104899FC`. The independent recheck identifies that hash and records four passes after correction. |
| Checkpoint and decision | Pass | `README.md` and the latest `COLLABORATION.md` entry record acceptance and closure. Fixture design awaits separate approval. |
| Transcript continuity | Pass | The committed transcript is an exact byte prefix. The appended speaker sequence places the correction and recheck before the assistant’s result, then the user’s approval and local commit request. Exact reconciliation against the original chat remains unverified because the approved inputs contain only the transcript. |
| Privacy and links | Pass | Targeted scans found no machine paths, email addresses or common credential signatures. Existing redactions are marked. All 21 relative Markdown links in the staged Markdown files resolve, including the recheck anchor. |
| Whitespace preservation | Pass | `git diff --cached --check` reports two trailing-space findings at `TRANSCRIPT.txt:450` and `evidence/expanded-matrix-verification.md:18`. Both preserve the same two-space Markdown line break in the quoted reviewer response. |

Verified nine-file package SHA-256 `FCBB99E53981575FA94467E7401C152AF926E2D2BA2D43472699A539B3EB4C99`.
