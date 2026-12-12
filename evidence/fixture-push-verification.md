# Approved fixture checkpoint on master

On 2026-12-12 the user authorized pushing the test-data checkpoint and verifying its contents. GitHub accepted a fast-forward from `30e97d2` to `eb144cd`. A separate `git ls-remote --exit-code origin refs/heads/master` read returned the full [approved commit](https://github.com/qavorg/qa-test/commit/eb144cd9b6045c060f52f14aed39f09edc2343e2), `eb144cd9b6045c060f52f14aed39f09edc2343e2`.

## Coordinator checks

| Item | Expected and observed in the tree identified by the live ref |
| --- | --- |
| Approved files | All 15 fixture files matched the [approved SHA-256 inventory](test-data-approved-sha256.txt). The inventory itself matched `00ae3b3e39e083966facb009973dec2a5bf98f76caa7c592d4b19dc70073eb64`. |
| Functional cases | The oracle contains 167 cases. `I1-neutral-filenames` expects 12 findings. `D2-disable-A-LOGIN` expects ten. The [amendment review](test-data-verification.md#2026-12-12--approved-additions-and-final-fixture-inventory) records exact evidence and diagnostics. |
| Requirements and records | The brief and accepted matrix matched their recorded hashes. The committed tree contains the project checkpoint, technology decision, decision log, review evidence and transcript. |

This checkpoint verifies committed test assets and decisions. CLI execution and actual elapsed-time and memory measurements belong to the implementation stage.

## Independent snapshot review

A fresh read-only reviewer extracted the fixture blobs from `eb144cd9b6045c060f52f14aed39f09edc2343e2` and replayed the generators in temporary storage. The reviewer passed five criteria.

| Criterion | Expected and observed |
| --- | --- |
| Fixture identity | The inventory path set matched the full 15-file fixture tree, and every SHA-256 matched. |
| Functional cases | The generator verified 167 distinct cases and reproduced the original hash for the first 165 entries. The two additions each used 45 rows with 44 recognizable events and one malformed web line. |
| Added expectations | The neutral filenames preserved all 12 findings and the renamed auth clock. Disabling A-LOGIN preserved ten findings, including the seven-row X-PROBE. Only A1–A5 became newly uncited. |
| Benchmark | Both sizes regenerated with all four log hashes intact. At each size, the physical rows supported three local findings and one cross-file finding, with zero diagnostics. |
| Stack, scope and records | The committed checkpoint records Python, in-memory processing and pytest. The 1,000- and 10,000-line runs cover elapsed time and peak resident memory. Continuous ingestion, late events and eviction are design topics. The decision log and transcript were present. |

The reviewer marked actual analyzer behavior and performance unverified pending implementation.
