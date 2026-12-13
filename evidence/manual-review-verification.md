# Manual application review verification · 2026-12-12

The final review artifact is [work/manual-review.md](../work/manual-review.md), SHA-256 `b94697a712d93d21ad45343875b7180791e248a1d10bd78f7c5d7d297d2f876d`. All five application modules matched their entries in the [implementation inventory](implementation-sha256.txt) during the author's check. The observations concern the current application. The acceptance checks in the proposal describe a future implementation.

## Author's checks

| Check and input | Expected for a robust analyzer | Observed on current code |
| --- | --- | --- |
| Decimal conversion boundary, isolated scan | Contain a rejected size, PID or port at one row and reach the next row. | The runtime limit was 4,300. Converting a 5,000-digit decimal raised `ValueError`. A temporary two-row file used ordinary sample records. At the selected numeric conversion only, an in-process substitute called the real integer converter on the oversized value. The real exception escaped `scan` on the first of two rows in all five cases (size, PID, failed-login port, accepted-login port and closure port). Inspection confirmed the CLI does not catch that exception. No limit changes were made. |
| Plain-text and JSON rendering, actual CLI | Preserve the route in the parsed event and present untrusted controls visibly in text. | One W-API request with a horizontal tab in its route, threshold one, HTTP 429. Both commands exited 0 with one finding. Captured text had one literal tab in the finding heading. Serialized JSON had zero literal tabs and contained an escape. Decoding the JSON recovered the exact route. |
| False threshold, actual CLI | With the default threshold of four, two web failures yield zero W-LOGIN findings regardless of the path spelling. | Copied baseline web lines 3 and 4 to a temporary file. One path and the same spelling twice both gave two events and zero findings. One relative argument plus one absolute argument gave four events and a W-LOGIN in both argument orders. |
| Clock lookup, actual CLI | Changing the spelling of an auth path or its configuration key preserves UTC times and joins. | With the web and auth baselines and sample clock settings, relative/relative and absolute/absolute clock-to-auth pairs each gave 45 lines, 44 events, one malformed row, zero unresolved times, 10 local findings and two joins. Both mixed spellings retained line and event counts but gave 12 unresolved times, eight local findings and zero joins. All exited 0. |
| Combined scan with an extra alias, actual CLI | Repeating one of the files by a second name preserves the baseline counts. | Adding the absolute web alias yielded 78 lines and 15 findings. Adding the absolute auth alias instead yielded 57 lines and 13 findings, with 12 unresolved times. |
| Detail proposal and method inventory | Shorter text views preserve scan status and the full evidence contract. Each handwritten app function/method has one note. | Counted 62 lines in the current combined text report, 50 nonblank. Traced the proposed views to the existing report model and O1/O2. Compared the notes with the Python syntax trees of all five modules. Exactly 27 definitions matched 27 notes with no duplicates, and all five source links resolved. |

During the first two-row alias check the temporary directory helper returned an absolute path for both arguments. That run demonstrated repeated identical spelling only. The reported mixed-spelling results come from the corrected replay with an assertion that the first path was relative.

## Independent review

A fresh read-only application reviewer checked the initial proposal at SHA-256 `8c26c9ee49d898edd616c8032064c775ab975eb9beffe216f525eda14e052475`. Their primary inputs were the five application modules, the sample logs and configuration, and the acceptance matrix.

| Criterion | Reviewer method, expected and actual result | Initial verdict |
| --- | --- | --- |
| Method notes | Compared the notes with a syntax-tree inventory and read the implementations. All 27 handwritten definitions had a short, accurate note. | Pass |
| Numeric failure | Traced the unbounded numeric captures to integer conversion and inspected the scanner's exception handlers. The active limit was 4,300. Conversion failures can escape at all reported sites. The reviewer used source tracing for this criterion. | Pass |
| Controls in text and JSON | Independently checked a harmless tab in a W-API route. Observed one finding, a literal tab in text and a JSON escape that decoded to the original attribution. | Pass |
| File identity and clocks | Replayed the public CLI. Baseline 45 lines, 44 events and 12 findings including two joins. Both clock mismatch directions gave eight findings and no joins. Matching absolute spellings restored 12. Both alias orders turned two failures into four and a W-LOGIN. Default text occupied 62 lines. | Pass |
| Proposal and acceptance criteria | Compared the views with the accepted output and error contracts. The compact views initially aggregated row errors without guaranteeing the exact locations required by E4 for entirely unrecognized input. | Fail |

The author revised the compact views to preserve exact rejected counts and locations for E4. The new acceptance check covers both an empty file and a nonempty all-unrecognized file at all three levels. The reviewer verified the corrected file hash and compared those requirements with E4, passing criterion 5 and carrying forward criteria 1–4. **Final independent verdict on the proposal: pass on all five criteria.** User acceptance and implementation are pending.
