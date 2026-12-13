# Test automation proposal review · 2026-12-12

The final [proposal](../work/test-automation-plan.md) has SHA-256 `61bc4ff15ee8ab44935fc794c1be8075232a00752be9d50f114e819552b578e0`.

## Author's self-check

| Check | Method and result |
| --- | --- |
| Current test coverage | `python -B -m pytest --collect-only -q -p no:cacheprovider work/tests` collected 191 items. Inspected both test modules and the benchmark. The suite contains 167 frozen cases, two supplemental cases and 22 manual-review cases, eight of which require the local manual folder. |
| Static fixture size and equivalence | Read the functional generator (634 lines) and built its case definitions in memory. All 167 definitions matched their frozen JSONL entries, and all 251 declared input byte streams matched their frozen SHA-256 hashes. Total log bytes were 152,067 counting repeated content. The two denied-read setup files are additional. |
| Larger and manual inputs | Counted 23 manual logs and two JSON configs. Checked the benchmark rows in memory against all four existing input digests. The complete input pairs total 942,917 bytes. |
| Scope and usability | All ten files under `work/` in the previous implementation inventory matched their hashes. Traced the plan to the user's requirements and parsed the illustrative pytest example as Python. The proposed refactor and its clean-source parity run are pending approval. |

## Independent review

A fresh read-only reviewer checked the initial plan, SHA-256 `4bc422b111f4b899d9923112ac10d0ea1c4a50aa4dd625ae5e368dc113915c05`.

| Criterion | Reviewer method, expectation and observation | Verdict |
| --- | --- | --- |
| Current inventory | Counted definitions and parameters, traced both runners and reconstructed fixture bytes in memory. Confirmed 191 cases, the eight scratch dependencies, 251 functional inputs plus two denied-read placeholders, and both benchmark sizes and hashes. | Pass |
| Proposed maintenance workflow | Traced B2-at and a manual regression from input through invocation and expectation. Verified the three cited admin requests in B2-at and the proposed shared runner, fixtures, docstrings, README example and manual pack inventory. | Pass |
| Coverage preservation | Compared the migration gates with frozen comparisons, manual assertions, filesystem conditions and benchmark oracles. Confirmed the branch-level map, physical window comparisons, multiplicity, pair identity, negative controls, deliberate expectation mismatch, clean-source run and capable-host replay. | Pass |

The author clarified that the checked-in case becomes the sole editable expectation after migration. The old oracle and inventory supply historical evidence.

The same reviewer checked the final plan hash and that clarification. **Final verdict: pass on all three proposal criteria.** The clean-source run and assertion parity remain implementation acceptance checks.
