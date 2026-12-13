# Manual review changes · verification on 2026-12-12

The [implementation inventory](manual-review-implementation-sha256.txt) identifies the 11 files supplied for review. Its SHA-256 is `35a71352c1c6a20ff4192bfda46661e615f2e24342e4baa8f99db765ffa7cf4e`. The [approved proposal](../work/manual-review.md) and the user's follow-up cover the three fixes, three report levels, in-code docstrings, duplicate notices and real-file regressions. The [manual guide](../work/verification-guide.md#check-the-manual-review-changes) gives runnable examples.

## Author's self-check

| Criterion | Method and expected outcome | Observed |
| --- | --- | --- |
| Concise docstrings | Inspect the syntax trees of all five application modules, including newly added helpers, constructors and properties. | All 34 handwritten functions, methods and properties have direct docstrings. |
| Numeric field failures | Run the actual CLI on the operator's 5,000-digit size, PID and port samples. Check the malformed field, physical line, disposition and next finding. Separately run all five parser branches on real files at and one digit over a smaller test-process boundary. | The three wholly malformed inputs exited 1 with one rejected row each. The two-line web file exited 0 with a size diagnostic on line 1 and W-TRAVERSAL on line 2. At-boundary values survived. All five over-boundary cases rejected exactly one physical row and retained later rows and the next file. The application leaves the interpreter limit alone. |
| Safe output | Capture CLI output for the four supplied control/clean files, inspect rendered characters and compare decoded JSON with the original rows. Portable tests include ordinary Unicode, literal backslashes, embedded control characters, diagnostic paths, settings and a trailing data carriage return. | All text levels contained only printable data and renderer line breaks. Summary and full displayed control escapes where the corresponding attribution was shown. JSON preserved the raw rows and finding keys. The clean route still produced one W-API. |
| Duplicate inputs and clocks | Repeat identical, relative, absolute and dot-component names in both relevant orders. Check first-spelling evidence, per-duplicate notices, clocks, conflicts, linked directories and two distinct files containing identical bytes. | Two web failures stayed two events with zero findings when the path was repeated, and each skipped argument gave a notice. Two distinct files yielded four events and a qualifying finding. Clock aliases preserved baseline UTC and both joins. Conflicting declarations failed before scanning in both key orders. The linked-directory fixture shared its clock and gave one skip. |
| Report views and dispositions | Replay the three PowerShell guide commands and compare against complete JSON, the default invocation, partial input, grouped rejected locations, empty input, configuration errors and bounded attribution. | Each baseline view gave 45 lines, 44 events, 10 local findings, two joins, one malformed row and no unresolved times. Results had zero finding headings, summary had 12 one-line entries, and full had 12 detailed entries. Adding the absolute auth alias gave one notice with identical totals. Compact JSON options returned usage exit 2. |
| Regression suite and larger-input outputs | Run the frozen and supplemental pytest suites, including the private manual samples. Regenerate both benchmark sizes, verify the input hashes and apply the existing output oracle to complete CLI JSON. | **191 passed in 21.33 seconds, zero skipped**. This includes the previous 169 tests and 22 new cases. All 15 frozen fixture hashes matched. Both 1,000 and 10,000 lines yielded four findings with the expected members, UTC bounds and relationships. This check measured functional correctness at both sizes. |

During development, a sandboxed run reached 190 passes with one fixture setup failure. Windows denied creation of the temporary directory link. The isolated case passed with link creation available. The final regression can mark that specific host restriction as a skip. The full run reported above had link creation available and executed the case. The eight checks of the operator's supplied files also executed.

The author also replayed two operator files using the supplied clock configuration, first with a relative argument alone and then with the absolute argument followed by the relative duplicate. The two-failure file retained two events and zero findings. The auth-only file retained five events, one finding and zero unresolved times. Each duplicate run identified one skipped argument.

## Supplied files exercised by the regression suite

The inputs stayed in the local, ignored `scratch/manual-qa` directory. The digests below identify the bytes tested.

```text
07-long-number.log  064c6ff79296e3e86bcb771047a971c7847875e44f451bac1f945d4a389dbbaa
08-long-number-then-finding.log  af2f2b6d13b6eed44c219177bcda8710b37cb19aa7d4f2af90fb95500404c51f
10-terminal-control.log  62f6f0ffd413cfa38c9c08716e31f13386409a3f67aa0bfe3b52e2d68d097a59
19-long-pid.log  189e34178fc3b2dd88c3516f8e9f48c0ba52270ba5f2745ad9171002b3cdbec4
20-long-port.log  abadb12b424148d0faa42b9b15408f57d4f1aebcd3918ea83a650b76972b54a3
21-api-route-color.log  624bf6f14affb34c949027d72e052f92a26d1c128810ba33ebab908f1ec4ab48
22-api-route-bell.log  8e577e830ccc53b408eb63d3352eaa07e26fd87afee0753f7ddf040f831ca8dd
23-api-route-clean.log  f9bb098c6533255d9c12752468b2f8de3a91496beaf07321be0a9d38a0897035
```

## Independent verification

A fresh read-only reviewer verified all 11 hashes against the manifest above. They inspected source, independently ran both the full and focused suites and exercised the public CLI with the supplied inputs.

| Criterion | Reviewer expectation and observation | Verdict |
| --- | --- | --- |
| Direct docstrings | Syntax-tree inventory and source inspection matched 34 one-line docstrings to all 34 handwritten functions and methods. | Pass |
| Invalid numeric fields | All four supplied files identified the expected numeric field at line 1. The mixed sample retained the line-2 W-TRAVERSAL finding and exited 0. Real-file boundary tests passed for all five conversion cases and continued to the next valid row and file. | Pass |
| Display and evidence | Captured all 12 text reports for the four supplied control/clean files. Only printable data and renderer breaks were present. Every decoded raw JSON row and the expected finding references matched. Portable Unicode, literal backslash, path, configuration and carriage-return checks also passed. | Pass |
| File and clock identity | Both alias orders for the supplied two-row file gave two events, zero findings, a skip notice and first-spelling evidence. Dot components, distinct files, coalesced clocks and conflicting clocks worked as specified. The reviewer's sandbox prevented creation of the directory-link fixture. The author directly verified this case in the final 191-test run. | Pass for tested spellings and clocks. Linked directories independently unverified. |
| Report levels and status | Independently observed the expected 45/44 baseline with 10 local and two linked findings, zero headings for results and 12 entries for summary. Full gave every investigation step and both joins' cited windows. Default and explicit full matched byte for byte in text and JSON. Compact rejected ranges and error dispositions passed. | Pass |
| Regression suite and operator examples | Full suite 190 passed and one environment skip, focused suite 21 passed and the same skip. Repeated the combined baseline and numeric, control and duplicate examples through the CLI. | Pass with the link limitation above |

The reviewer requested no correction. User acceptance of this implementation is pending.
