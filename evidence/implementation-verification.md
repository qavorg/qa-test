# Implementation verification · 2026-12-12

The [12-file implementation manifest](implementation-sha256.txt) identifies the local version, including runtime, requirements, tests, README and manual guide. Its SHA-256 is `8523f0d7708777b4240dab8bcbc844799c91e554f55095f1b46fd605067d6f0c`. The [approved 15-file fixture inventory](test-data-approved-sha256.txt) is a separate input.

## Author self-check

| Check | Expected and observed | Verdict |
| --- | --- | --- |
| Local dependency setup | Created an isolated Windows Python 3.13.5 environment. Pytest 9.2.0 and tzdata 2026.6 installed there. Verified isolation, New York zone availability and `pip check`. The initial sandboxed download was blocked. The authorized retry succeeded. | Pass |
| Frozen public CLI suite | Verified the 15 input hashes. One pytest parameter per frozen JSONL case materialized and checked the inputs, called the real CLI and compared expected and actual output as described in the [guide](../work/verification-guide.md#how-to-read-the-specification-and-tests). Final result was 167 frozen cases plus two supplemental checks, **169 passed, zero skipped** in 17.44 s. Both denied-read cases used a real Windows sharing denial, verified before each CLI invocation. | Pass |
| Supplemental parsing and wording | Checked all baseline findings in text. Each has a rule, attribution, time range, actual file/line evidence, reason and investigation step. Inspected full web targets, SSH fields, sudo actor without an invented source, and the difference between HTTP 200 and explicit SSH acceptance. | Pass |
| Clean-source instructions | Copied tracked and intended untracked project files to an empty directory, excluding the environment, caches and scratch data. Replayed all three README sample commands there using the installed environment. Web gave 33 lines/32 events/7 findings, auth 12/12/3, and combined 45/44/12. Each exited 0. The manual override yielded 10 findings with X-PROBE. C4 yielded two seven-row local groups and one pair with two twelve-row windows. | Pass |
| File benchmark | Linux 6.18 WSL2, Ubuntu Python 3.14.4, GNU time, default rule settings, auth year 2024 UTC, JSON output. Generated and hashed the four inputs outside timing. Launched the CLI as the timed foreground process with bytecode writes disabled for both sizes. Checked event totals, pair identities, members, window bounds and absence of diagnostics after exit. | Pass |

| Physical lines | Parsed events | Findings | Row/run diagnostics | Wall seconds | Peak RSS (KiB) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 1,000 | 4 | 0 | 0.08 | 19,016 |
| 10,000 | 10,000 | 4 | 0 | 0.16 | 42,312 |

The benchmark uses two observations with a routine-heavy distribution. Peak RSS covers the whole CLI process, including interpreter startup, parsing, detection and JSON reporting.

## Corrections during self-check

The first full run gave 166 passes and one failure. On a pre-auth connection closure the parser emitted `invalid_user=false`, although the record has no invalid-user flag. The independent field expectation is null. The parser now preserves that distinction. All 167 cases passed on rerun, including the original inspection. The author then added two supplemental configuration checks. The final run above includes both.

A preliminary benchmark used the interpreter's default bytecode setting. The reported benchmark explicitly disabled bytecode writes in both child processes and repeated both oracle comparisons.

An evidence replay of the same suite passed all 169 checks in 17.81 s. The [case-by-case verdicts](implementation-test-results.csv) preserve the pytest identifiers and outcomes, extracted from its JUnit report. The frozen oracle entry of the same case name supplies input hashes, effective changes to settings and the expected values asserted for that run.

A final whitespace check found an extra blank line at the end of the README. Removing it changed only the README hash and the manifest hash. The preceding manifest was `586ef1c2d1c510c447975bfb4aaab9139f9528d69f6a7571437f0c94adaaca46`. The CLI, test suite, benchmark runner, commands and manual guide are byte-identical across the two manifests.

## Independent verification

The first fresh read-only implementation reviewer inspected the implementation, README, guide, benchmark code and recorded figures. They verified that GNU time encloses the foreground CLI and excludes generation and comparison. Their WSL invocation was denied and its pending approval request was interrupted. They reported no reproduced discrepancy. Their functional replay, clean copy, benchmark oracles, hash checks and timing replay remained unverified by that reviewer.

A separate fresh read-only handoff reviewer checked the final [implementation manifest](implementation-sha256.txt) at `8523f0d7708777b4240dab8bcbc844799c91e554f55095f1b46fd605067d6f0c`. They initially flagged the preceding hash in this record and confirmed the correction. Their replay used a clean temporary copy and the isolated interpreter.

| Criterion | Expected and independently observed | Verdict |
| --- | --- | --- |
| Artifact and manual commands | All 12 implementation and 15 fixture hashes matched. The documented examples exited 0 and gave 7, 3 and 12 findings. The combined run matched the 45-line, 44-event summary and malformed web line 26. Disabling A-LOGIN left 10 findings and X-PROBE. | Pass |
| Physical evidence | Traced X-LOGIN to web 3–7 and auth 1–5, including HTTP 200 and explicit SSH acceptance. X-PROBE cited web 9–12 and auth 6–8. Both matched the original physical lines. | Pass |
| Overlap, clocks and partial failures | C4 had two seven-row locals, one pair and the two exact twelve-row windows. T7 retained both UTC candidates. Missing sample context retained sudo at auth line 9. E3 demonstrated OS-level denial and exit 1 with all three findings from the readable auth file. | Pass |
| Automated suite | 169/169 passed in 17.11 s with zero skips. The guide's focused selection passed 9/9 in 1.10 s. | Pass |
| Specification and design guide | Traced the B2 example, controls, transformations, black-box comparisons, design rationale and continuous-operation limits to the frozen inputs and code. | Pass |
| Benchmark oracle and measurement method | Independently regenerated and hashed both input pairs. Verified expected event totals, four findings each, exact physical members, linked pair, UTC bounds and zero diagnostics. Checked the foreground measurement command. | Pass |
| Independent Linux time and RSS measurement | This reviewer also lacked WSL access. Elapsed time and peak RSS are the author's direct measurements above. | Unverified |

The independent verdict for the CLI and manual handoff was **pass**. User manual verification and acceptance are pending.
