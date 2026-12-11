# Coverage proposal verification · 2026-12-11

**Author check.** Verified the baseline matrix hash and matched the proposed coverage to its six count rules, two correlation rules and three per-record rules. Enumerated the two local bursts from the proposal and checked their distinct evidence memberships. The first proposal snapshot of `COLLABORATION.md` had SHA-256 `148A0E6920A606E2BE264A7BAC5106017A0E2E250646A01AE58B649C739F54A4`.

## Independent review of the first proposal

I verified both supplied SHA-256 hashes, traced the coverage claims to the matrix, and checked the proposed sequence against the one-step approval workflow.

| Criterion | Verdict | Expected and observed |
| --- | --- | --- |
| Baseline gaps and rule coverage | Pass | The review accurately identifies the existing checks. Its proposals cover all six count-based rules, three content rules and two joins, with positive cases, near misses and count or time boundaries where applicable. |
| Overlap, ordering and joins | Fail | The local burst and shuffle expectations are checkable. One join case still has two plausible outputs. If the same pair qualifies at seconds 0–3 and again at 5–8, combining its supporting rows produces an eight-second span. Specify whether the single relationship lists both qualifying windows separately or cites one deterministically selected window. This also makes evidence membership checkable after shuffling. |
| Independent QA and approval scope | Pass with one sequencing correction | The proposal separates synthetic expectations from production calibration and requests approval only for the matrix revision. It calls for freezing expectations before CLI execution. To capture the user’s proposed sequence, explicitly place independent fixture authorship and review **before implementation begins**, as a separately approved step. |

I reviewed the recommendations only. Runtime behavior and production threshold accuracy remain unverified.

## Author correction and recheck

The revised proposal snapshot has SHA-256 `875B75BB0C8DE47F88FCA6CB6C89CC1D843715E7E2D6A617C12B07C8D3FDBFA5`. The author checked that seconds 0–3 and 5–8 each satisfy the five-second span while their union spans eight seconds. The proposal keeps the two qualifying evidence sets under one relationship. It also explicitly places independent fixture authorship, review and freeze before implementation, after separate user approval.

## Independent recheck

**Pass on all three review criteria.** I verified both file hashes and rechecked the corrected proposal.

1. **Rule coverage — pass.** The proposed checks cover all 11 rules and distinguish existing sample coverage from additional boundary and near-miss cases.
2. **Overlap, ordering and joins — pass.** One qualifying pair produces one relationship. Its distinct maximal evidence sets each satisfy the five-second bound and retain the same membership after input reordering.
3. **Independent QA and approval scope — pass.** Only the matrix revision awaits approval now. Fixture authorship requires separate approval after matrix acceptance, followed by independent review and frozen expectations before implementation begins.

Both earlier findings are resolved. CLI behavior and production threshold accuracy remain unverified.
