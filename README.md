# QA assessment

## Current checkpoint

The user approved the [acceptance matrix](work/acceptance-matrix.md) on 2026-12-11 and the test data and technology stack on 2026-12-12. The approved stack is Python with in-memory file processing and pytest.

The [functional fixtures](work/test-data/FUNCTIONAL.md) are frozen at 167 cases. One new run renames both supplied files and expects the same 12 findings with updated references. The other disables the SSH login rule and expects ten findings, including the independent cross-file probing relationship. A fresh reviewer verified both cases and all 15 files in the [approved inventory](evidence/test-data-approved-sha256.txt). The [verification record](evidence/test-data-verification.md#2026-12-12--approved-additions-and-final-fixture-inventory) closes the test-data stage.

The [benchmark](work/test-data/performance/README.md) uses 1,000 and 10,000 lines. Measure elapsed time and peak resident memory and check the four expected findings at each size. The approved scope supersedes the earlier execution plan in matrix Q4 and Q5. Sustained ingestion, late events and eviction belong in the production design discussion.

The [push verification](evidence/fixture-push-verification.md) records the approved fixture revision on `master`. The next step is implementation of the file CLI and requires separate authorization. Actual CLI behavior and performance measurements await that step.

| File or directory | Purpose |
| --- | --- |
| [Assessment brief](brief/qa-assessment.md) | Original requirements and supplied log examples. |
| [Project instructions](AGENTS.md) | Step approval, assumptions, independent verification, privacy and submission checks. |
| [Conversation transcript](TRANSCRIPT.txt) | Actual project dialogue from the first setup request, with marked privacy redactions. |
| [Decision and verification log](COLLABORATION.md) | Decisions, review findings, evidence and outstanding questions. |
| [work/](work/) | Assessment deliverables produced during approved steps. |
| [evidence/](evidence/) | Independent review records and supporting evidence. |

The eventual submission will include the CLI and instructions here for running it.
