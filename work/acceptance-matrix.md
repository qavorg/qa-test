# Security log CLI acceptance matrix

**Review status.** This is the test specification for the assessment. Counts in the inventory are observations from the [supplied brief](../brief/qa-assessment.md). Finding totals are predictions under the test configuration below. CLI behavior, load characteristics, and publication checks await execution.

## 1. Sample inventory

`W` refers to a physical line of `webserver.log` and `A` to a physical line of `auth.log`, counting from 1 inside each code block. Ranges include both ends. Times in this inventory are seconds after 10:00 on July 3. Web records explicitly carry 2025 and +0000. For these auth examples the user confirmed year 2025 and UTC.

| Sample | Physical lines | Recognizable events | Finding evidence | Routine controls | Context only | Malformed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Web | 33 | 32 | 23 | 9 | 0 | 1 |
| Auth | 12 | 12 | 9 | 2 | 1 | 0 |
| Combined | **45** | **44** | **32** | **11** | **1** | **1** |

The four rightmost columns partition physical lines once each. “Finding evidence” includes supporting responses inside a sequence. “Routine control” means the sample gives the proposed rules insufficient grounds for an alert. Individual traffic or account activity could have a different interpretation with additional evidence.

### Web access log

| Lines | Count | Source and observed activity | Interpretation under the test configuration |
| --- | ---: | --- | --- |
| W1–W2 | 2 | `192.168.1.10` and `.11`, seconds 01–02. GET index and about pages, both 200. | Routine page requests. |
| W3–W7 | 5 | `10.0.0.50`, seconds 03–07. Five POSTs to `/login` return 401 four times and then 200. | Repeated login failures with a later HTTP response. The application login outcome is unknown. |
| W8 | 1 | `192.168.1.12`, second 08. GET products page, 200. | Routine navigation. |
| W9–W12 | 4 | `203.0.113.5`, seconds 09–12. Three admin-path GETs return 403. A fourth with a traversal indicator returns 400. | Admin probing and a traversal attempt. The log shows no file disclosure. |
| W13 | 1 | `192.168.1.13`, second 13. Search for laptop, 200. | Routine search. |
| W14, W16 | 2 | `10.0.0.88`, seconds 14 and 16. Two search targets contain SQL-like clauses and literal spaces. Both return 200. | Two distinct request-level SQL injection indicators. Database execution is unknown. |
| W15 | 1 | `192.168.1.14`, second 15. Search for `O'Brien`, 200. | Negative control for the SQL rule. An apostrophe alone must produce zero matches. |
| W17 | 1 | `192.168.1.15`, second 17. Contact form POST, 200. | Routine form submission. |
| W18–W24 | 7 | `172.16.0.20`, seconds 18–19. Seven GETs to seven distinct paths. Five requests fall in second 18, two in second 19. Statuses are one 200, one 403, five 404. | Rapid path enumeration. The successful root request contributes to the burst and is ordinary in isolation. |
| W25 | 1 | `192.168.1.16`, second 20. GET current-user API route, 200. | Routine API read. |
| W26 | 1 | Unstructured restart text. No recognizable web or auth event. | One file-and-line diagnostic. Continue with W27. |
| W27 | 1 | `192.168.1.17`, second 22. Dashboard GET, 200. | Routine page after malformed input. |
| W28–W32 | 5 | `10.0.0.99`, seconds 23–24. Five POSTs to `/api/users`. Three identical 200 lines in second 23, then 200 and 429 in second 24. | Burst ending in rate limiting. Five physical requests count. Account creation and abusive intent are unconfirmed. |
| W33 | 1 | `192.168.1.18`, second 25. Logout GET, 302. | Routine redirect. |

**Independent totals to compare with a run.** 14 web source IPs, 21 GETs and 11 POSTs. By status, 200 × 16, 302 × 1, 400 × 1, 401 × 4, 403 × 4, 404 × 5 and 429 × 1.

### Authentication log

| Lines | Count | Source and observed activity | Interpretation under the test configuration |
| --- | ---: | --- | --- |
| A1–A5 | 5 | `10.0.0.50`, seconds 03–07. Four SSH password failures for `admin`, then one explicit password acceptance. | Investigate a successful SSH login after repeated failures. Ownership of the session is unknown. |
| A6–A8 | 3 | `203.0.113.5`, seconds 09–11. Three SSH failures for three distinct usernames marked invalid by the log (`test`, `root`, `ubuntu`). | Possible account enumeration. |
| A9 | 1 | Second 15. Sudo record for `johndoe` invoking a command as root against the shadow password file. No source IP in this record. | Sensitive-file command for investigation. The record establishes neither its output nor the user's authorization. |
| A10–A11 | 2 | Seconds 18 and 20. Accepted SSH public key for `deploy` from `192.168.1.100`, then a sudo service restart by `deploy` with no recorded IP. | Routine controls. A shared username alone cannot establish that the same session issued the restart. |
| A12 | 1 | `10.0.0.50`, second 25. SSH pre-auth connection closure. Its port also appears on A5, but its process ID and event type differ. | Context only. No new failure, accepted login, or evidence that the A5 session ended. |

**Totals.** Ten SSH records comprise seven password failures, one password acceptance, one public-key acceptance, and one pre-auth closure. Two sudo records bring the total to 12. Three distinct IPs appear in auth. Two of them also appear in web.

## 2. Detection rules for the acceptance tests

The user accepted these settings **for assessment tests**. Their production accuracy is unmeasured. All windows use resolved event time and include both endpoints. Source IP is the grouping key unless the rule specifies additional keys. Counts refer to logical findings, whether displayed separately or nested.

| Rule | Configured condition | Expected findings and evidence | Analyst follow-up |
| --- | --- | --- | --- |
| W-LOGIN | At least four 401s on POST `/login` within 5 s. Attach a subsequent 200 for that source and route within the same window. | 1 · W3–W7 | Check the application authentication audit for the web login outcome. |
| W-ADMIN | At least three 403s on the admin path or its descendants within 5 s. | 1 · W9–W11 | Check whether this source normally needs administrative access. |
| W-TRAVERSAL | A request target contains a parent-directory traversal indicator. | 1 · W12 | Inspect the route and application response logs for the disposition of the request. |
| W-SQL | Request target contains the configured word sequence `UNION SELECT` or `DROP TABLE`, matched case-insensitively. Match per request. | 2 · W14 and W16 individually. W13 and W15 give 0. | Review application handling of the two searches. |
| W-PATHS | At least seven distinct paths from one IP within 1 s. | 1 · W18–W24 | Compare the path sequence with expected scanning or monitoring traffic. |
| W-API | At least five POSTs to the same API route within 1 s, including a 429. | 1 · W28–W32 | Check the caller and the rate-limit policy for this endpoint. |
| A-LOGIN | At least four SSH failures for one source and account within 5 s. Attach a subsequent acceptance for that source and account within the window. | 1 · A1–A5 | Verify the accepted SSH login with the account owner. |
| A-USERS | SSH failures naming at least three distinct invalid usernames within 5 s. | 1 · A6–A8 | Check authentication history for further activity from this source. |
| A-SUDO | Sudo command references a configured sensitive file, here `/etc/shadow`. One finding per matching command. | 1 · A9. A11 gives 0. | Check whether the operator was authorized to access this file. |
| X-LOGIN | A W-LOGIN and an A-LOGIN share a source and each meets its threshold inside the same 5 s window. Include eligible login follow-ups that fit. | 1 · W3–W7 with A1–A5 for `10.0.0.50` | Reconcile the SSH acceptance with the web authentication audit. |
| X-PROBE | A W-ADMIN and an A-USERS share a source and each meets its threshold inside the same 5 s window. Attach resolved W-TRAVERSAL evidence from that source if it fits. | 1 · W9–W12 with A6–A8 for `203.0.113.5` | Examine admin access and invalid-account attempts together. |

**Expected totals with these settings.** Seven web findings, three auth findings and two cross-file findings give **12**. The malformed input diagnostic is counted separately. A12 is outside both correlation patterns. Source and time support an association, with identity, authorization and impact still to establish.

### How to count overlapping windows

1. **Local findings.** For the same rule and grouping key, combine qualifying windows that share a threshold-contributing physical record, including chains of such windows. Record the first and last evidence times and each supporting file/line once. Separate groups with no shared trigger produce separate findings. Optional follow-ups cannot bridge groups. A login success can enrich a qualifying failure sequence only when it is strictly later than the final required failure in that sequence and still fits its window. A timestamp tie supplies no such ordering. Physical rows with identical text remain separate observations. Per-record rules still produce one finding per matching row.
2. **Cross-file eligibility.** Look for a common interval in which the contributing events independently meet **both** local predicates, including grouping keys and distinct-value requirements. Search inside each local finding even when its full duration exceeds five seconds. Overlap between summary intervals alone is insufficient. Neither optional enrichment nor a chain through a third finding can establish the relationship.
3. **What the analyst sees.** Report each qualifying pair of local findings once per correlation rule. Under that relationship, show each distinct maximal evidence set. A set is maximal if adding any further eligible row from that pair or its enrichment would violate a predicate or the five-second span. Keep each window's exact membership. A shared reference may appear in several windows and occurs only once within each. Two eligible counterpart findings give two relationships. Unresolved-time events retain the behavior in T3–T9.

## 3. CLI and data-quality acceptance cases

“Sample” uses the records above. “Variant” uses only the described fixture change. Before execution, materialize the supplied examples with their original characters, order, and duplicates. File and line references in a variant refer to the input actually passed. These cases are ready for later CLI verification.

| ID | Input or action | Observable pass condition |
| --- | --- | --- |
| I1 | Sample, both files, sample auth clock. Repeat with argument order reversed. | In both orders, 45 physical lines, 44 recognizable events, one diagnostic at W26. Identical sets of 7 web, 3 auth and 2 cross-file findings with the evidence in §2. |
| I2 | Sample, web only, no auth clock configuration. | 33 lines, 32 events, one W26 diagnostic, exactly the 7 web findings. W27–W33 are processed. Cross-file findings = 0. |
| I3 | Sample, auth only, sample clock configured. | 12 lines, 12 events, zero timestamp or parse diagnostics, exactly the 3 auth findings. Cross-file findings = 0. I3 also works without a web file from which to infer the year. |
| I4 | Variant, partition the web sample into two web files after W5, run together with sample auth. | Counts and semantic findings match I1. W-LOGIN and X-LOGIN cite evidence across the split, including the correct new file and physical line for each web event. |
| P1 | Sample, inspect parsed access and auth fields. | Status and method totals match §1. Both quoted search targets survive parsing through the end of the target. All 12 auth rows retain event type, account and observed source where present. Sudo rows carry their actor, target user and command. |
| P2 | Variant, run only the 11 routine controls, A12 and W18 (the root request alone from that IP). | 13 recognizable events, zero findings and zero malformed-line diagnostics under the test settings and sample clock. |
| D1 | Variant, isolate the W-PATHS records. Run with six paths, all seven, then all seven with the last moved to second 20. | Respectively 0, 1, 0 path findings. The supplied 18–19 second endpoints are exactly 1 s apart. |
| D2 | Sample. Raise W-PATHS minimum from 7 to 8, then restore 7. Separately disable W-SQL. | Raising the threshold removes precisely W-PATHS, restoring it recovers the original output. Disabling W-SQL removes just W14 and W16. Changes require configuration only. |
| D3 | Variant, move all A1–A5 ten minutes later together. Separately change only their source IP to a different one absent from the sample. | Each run retains both source-local login findings and loses X-LOGIN. X-PROBE remains. Either a time mismatch or an IP mismatch prevents the join. |
| O1 | Inspect findings for W14, A9 and X-LOGIN. | Each names the rule, supporting file and lines, source IP or recorded actor, event time or explicit unresolved status, reason and a specific investigation step. X-LOGIN shows both files and distinguishes an accepted SSH password from an HTTP 200. A9 has no invented IP. |
| O2 | Compare totals for I1 and P2. | A reader can distinguish findings, malformed records, unresolved event times and an analyzed input with zero matches. Counts of findings and lines reconcile separately. |

### Clock and missing-time cases

**Confirmed policy.** The 2025 UTC interpretation applies to the provided examples. Year and timezone are configurable for incomplete source timestamps. A recognizable event whose timestamp remains missing, invalid or ambiguous keeps its file and line and is eligible for rules independent of time. Emit a diagnostic and omit the event from **all** time windows and cross-file correlation. Its time stays explicitly unresolved. W26 belongs to a different category because there is no recognizable event to retain.

| ID | Input or action | Observable pass condition |
| --- | --- | --- |
| T1 | Sample A1 alone. Supply auth year 2025 and UTC, then 2024 and UTC+02:00. | The same raw record resolves to July 3 at 10:00:03 UTC in 2025 and July 3 at 08:00:03 UTC in 2024. The record identifies the source of the supplied clock context. |
| T2 | Both samples, auth configured as 2025 UTC+02:00. Repeat with 2024 UTC. | Web timestamps retain their explicit 2025 +0000 in both runs. All 10 source-local findings survive. Cross-file findings fall from 2 to 0 due to the two-hour or one-year mismatch. |
| T3 | Auth only, omit the year, the zone, then both. No other source clock metadata is supplied. | In each run all 12 events retain their original text or time fields and file/line. All 12 are reported as unresolved. A-SUDO remains the sole finding. The two timed auth rules and both joins yield 0. |
| T4 | Variant, remove the entire timestamp from W14 and A9 while preserving the recognizable event fields. Separately replace each timestamp with an impossible calendar date. | In each variant both lines are retained, both locations have time diagnostics, and W-SQL and A-SUDO still match their respective records with unresolved times. Neither line enters a timed rule. |
| T5 | Variant, remove just the timestamp from A1 in the full samples, leaving the actor and failure intact. | One time diagnostic for A1. Only three resolved `admin` failures remain. A-LOGIN and X-LOGIN disappear, W-LOGIN and X-PROBE survive. W26 still produces its separate diagnostic. |
| T6 | Variant, provide two auth sources with different explicit year/zone settings. Give each a copy of A1, using the T1 settings per source. Reverse file order. | Both copies resolve to their own T1 instants in either order. The event times are independent of the host clock, locale and argument order. |
| T7 | Variant, use A9's command at local time `2025-11-02 01:30:00` in `America/New_York`. Omit the offset, then supply the authoritative event offset `-05:00`. | First run reports the location and an ambiguous time (the two possible UTC instants are 05:30 and 06:30). A-SUDO yields one finding with unresolved time. Second run resolves to `2025-11-02 06:30:00 UTC` and still yields one A-SUDO finding. |
| T8 | Variant, place auth events in two yearless source segments spanning December 31 and January 1. Run with zone only, then supply the years 2025 and 2026 for the respective segments. | Without year context both events remain unresolved. With explicit segment years the instants fall on consecutive calendar dates in the configured zone. File order does not decide the year. |
| T9 | Both samples, sample auth clock. Remove only W12's timestamp, preserving its request and physical line. Inspect the evidence attached to both W-TRAVERSAL and X-PROBE. | W12 has a time diagnostic and keeps its standalone W-TRAVERSAL finding with unresolved time. X-PROBE still fires with exactly W9–W11 and A6–A8. W12 is absent from every timed or cross-file finding. All 12 logical findings survive, along with the separate malformed diagnostic at W26. |

### Invalid input and run outcomes

The user accepted these error dispositions. They allow an operator to distinguish a completed scan with row diagnostics from a partial scan or an invocation that could not analyze its input. Actual CLI flags, message wording and numeric error codes are open.

| ID | Input or action | Observable pass condition |
| --- | --- | --- |
| E1 | No input paths. | Usage error, nonzero exit, concise guidance that at least one path is required. |
| E2 | One nonexistent path, unreadable file or directory passed as a file, tested separately. | Nonzero exit and a diagnostic identifying the input and cause. No successful scan claimed. |
| E3 | Sample auth with valid clock plus an unreadable input. | Auth contributes its 3 findings. Output identifies the failed input, marks the run partial and returns nonzero. |
| E4 | Empty file. Separately, a file with only unrecognized lines. | Empty file reports 0 lines, 0 events and 0 findings as a completed scan. All-unrecognized input reports 0 events, the exact rejected line count and locations, and a nonzero outcome. |
| E5 | A valid file with an unrecognized line between recognizable events, including the W26 sample. | Completed scan with row diagnostic and the later records counted. No security finding originates from the malformed text. |
| E6 | Supply a nonexistent timezone, an invalid configured year, or an invalid rule setting such as a negative window. | Each produces a configuration error identifying the offending value or setting and a nonzero exit before analysis. An invalid configured clock and a missing timestamp in a record have distinct outcomes. |

### Boundaries for every rule

B1–B8 describe independent test families. For B1–B6, run the three count cases at the same resolved second. Then hold the count at the minimum and move the last required record to each specified elapsed time, with all earlier records at second 0. Keep all other predicates true. In each positive case expect one finding with all qualifying input rows, including the extra row in the above-threshold case. Each negative case gives zero findings for the rule under test.

| ID | Rule and count cases (below / at / above) | Time spans in seconds (inside / on / outside) | Single-predicate negative control |
| --- | --- | --- | --- |
| B1 | W-LOGIN, 3 / 4 / 5 matching 401s | 4 / 5 / 6 | Change one of exactly four matching POSTs to another route. |
| B2 | W-ADMIN, 2 / 3 / 4 denied admin-path requests | 4 / 5 / 6 | Change one of exactly three responses from 403 to 200. |
| B3 | W-PATHS, 6 / 7 / 8 distinct paths | 0 / 1 / 2 | Send seven requests to six distinct paths. |
| B4 | W-API, 4 / 5 / 6 POSTs to one API route, one 429 in each case | 0 / 1 / 2 | Change only the 429 to 200 in the five-request case. The burst still has five physical rows. |
| B5 | A-LOGIN, 3 / 4 / 5 failures for one account and source | 4 / 5 / 6 | Move one of four failures to another account. |
| B6 | A-USERS, 2 / 3 / 4 distinct invalid usernames from one source | 4 / 5 / 6 | Use three failures for two distinct invalid usernames. |
| B7 | X-LOGIN and X-PROBE, separately. Supply exactly the required web triggers at second 0 and exactly the required auth triggers at second 4, 5 or 6. Also vary the count on each side inside the shared window as specified below. | 4 / 5 / 6 | Both local findings survive in each time run. Expect 1, 1, 0 relationships respectively. Each positive window contains exactly the required rows from both sides. |
| B8 | W-TRAVERSAL, W-SQL and A-SUDO. For each, provide one independent matching record and one close negative in the supported format. | Per-record rules apply even with unresolved time. | Compare a parent-directory path segment with an ordinary dotted filename, a configured SQL clause with an ordinary apostrophe, and a sensitive-file argument with a routine service command. For each pair expect exactly the positive row as evidence. |

Across these families, count results are **0 / 1 / 1** and time results are **1 / 1 / 0** for the selected threshold rule. A missing expected finding is a false negative against the specification. An extra finding is a false positive against it. Check exact occurrence IDs as well as counts so a mistaken substitution cannot pass. A benign action that satisfies an accepted heuristic is a separate question for production calibration.

**B7 shared-window count cases.** For each join, vary the web side while holding auth fixed, then vary auth while holding web fixed. X-LOGIN requires four web and four same-account SSH failures. X-PROBE requires three admin denials and three distinct invalid SSH usernames. Put the fixed side's minimum at second 0. Put one below, exactly, or one above the varied side's minimum at second 5. Only in the below case, add its missing qualifying trigger at second 6, using a distinct invalid username when testing A-USERS. Both local findings exist in every run. The trigger at second 6 can complete the local finding but falls outside the join window anchored at 0. Expect **0 / 1 / 1 relationships**. Each positive case has one maximal set containing every fixed row at 0 and every varied row at 5. That gives 8 or 9 references for X-LOGIN and 6 or 7 for X-PROBE.

### Ordering, aggregation and cross-file evidence

Times below are elapsed seconds on a common resolved clock. Each listed occurrence is a distinct physical row, including those at the same second. Only the described inputs are present. These are small, hand-checkable scenarios for the specification. The independent QA author will supply separate data and expected results.

| ID | Input or transformation | Observable pass condition |
| --- | --- | --- |
| G1 | For one W-LOGIN key, supply one failure at each second 0–4 and 20–23. Separately run identical failures on four distinct lines at second 0. | First run gives two findings with exactly the five early and four late records, respectively. Second run gives one finding with all four references. Each physical occurrence contributes once per finding. |
| G2 | In separate runs for W-LOGIN and A-LOGIN, place four failures at seconds 0–3. Test a valid success at second 3, 4 or 6. Reverse input order. | One four-trigger finding in each run. Only the success at second 4 is attached. The result is independent of line order. A success with an unresolved time likewise stays outside the finding. |
| G3 | Run the composite in C1, the long sequence in C3 and the repeated pair in C4 chronologically, reversed within each file, shuffled, and with file arguments reversed. Consistently rename source IDs or shift all instants while preserving the predicates. | Compare rules, keys, multiplicities and exact event membership, including each correlation window, after applying the known ID/time mapping. C4 retains one pair and the same two overlapping maximal sets. First/last times shift by the same amount. Every reported file/line identifies its actual row in that variant. |
| G4 | For one W-LOGIN key, put four failures at second 0, four at second 6 and a success at second 5. For a content-only rule, separately supply two identical matching rows. | Two login findings with four distinct trigger rows each. Only the first has the success. The content-only run gives two findings, one per physical row. |
| C1 | Across two web and two auth files, interleave sources P, Q and R. At P and Q independently, give each side four login failures at seconds 0–3 (one SSH account per source). At R, give three web admin denials and three distinct invalid SSH users at seconds 0–2. Split each side's triggers across its two files. No enrichment. | Six local findings. Exactly three relationships: X-LOGIN(P,P), X-LOGIN(Q,Q) and X-PROBE(R,R). The login windows have eight rows each, the probe window six. Every pair cites only its own source's rows in all four files. Repartitioning must preserve logical membership and update file/line references. |
| C2 | For each join rule, isolate one qualifying C1 pair. In separate variants change the source on one side, swap only its auth group for the other auth rule type at the same IP/time, omit one side, move one side ten seconds later, or give all triggers on one side unresolved times. Separately take the C1 login pair at P and duplicate its SSH triggers under a different account. | Each negative variant yields zero relationships. In the two-account case expect three local findings and exactly two X-LOGIN pairs. Each window contains the four common web rows and its own four SSH rows. Source agreement supports investigation without proving a shared identity. |
| C3 | **Interior match.** For one source, give one web login failure each second from 0 through 20 inclusive. Give four SSH failures for one account, two at second 8 and two at 13. Separately move only the auth failures to 26, 26, 31, 31. | Both runs have one 21-row W-LOGIN and one four-row A-LOGIN. The first run has exactly one X-LOGIN. Its single maximal set contains the six web rows at 8–13 and all four auth rows. The auth endpoints force that exact five-second interval. The second run has zero joins. Checking only the full duration or the first and last local windows would miss the interior result. |
| C4 | **Repeated match of the same pair.** One web and one SSH login failure each second from 0 through 6, same source and SSH account. Supply no success. | Two local findings of seven rows each. One X-LOGIN relationship with exactly two maximal sets: all twelve rows at 0–5, and all twelve at 1–6. Fourteen distinct rows across the relationship. Neither a single six-second evidence window nor two alerts satisfies this case. |
| C5 | **Summary overlap without a match.** For one source, supply a web login failure at every second 0–6. Give four SSH failures for one account at 6, 10, 11, 11. | Two local findings and zero joins. The auth triggers require seconds 6–11. Only one web trigger lies there. The summary intervals touch at second 6, but no common interval contains four triggers of each kind. |
| C6 | **Two probe incidents at one source.** Supply one W-ADMIN denial per second at 0–20 and 30–50. Three distinct invalid users fail at 6, 8, 11 and again at 36, 38, 41. Add standalone traversal requests returning 400 at 12 and 42. Use the same admin path for all denials. | Six local findings (two per rule) and exactly two X-PROBE pairs. The early pair cites the six denials at 6–11 and three early auth rows. The later pair cites the six denials at 36–41 and three later auth rows. Each has one maximal window. The two traversal rows retain their standalone findings and fall outside both joins. |

## 4. Quality evidence, operating context and submission

| ID | Obligation and check | Evidence required to pass later |
| --- | --- | --- |
| Q1 | Demonstrate quality engineering. Run the CLI from its public entry point and exercise positive, negative, boundary, configuration and error cases above. | Record input version, effective settings, expected and actual results, pass/fail and discrepancies. An independent reviewer repeats representative cases including both joins, a single-file run and unresolved time. |
| Q2 | Consider continuous high-volume use in an evolving environment. Inspect the design and exercise a generated, labeled stream of repeated benign and flagged events at increasing file sizes. | Document input reading, retention and eviction of active groups, how late or rotated inputs affect results, and how rules can evolve. Record event count, environment, elapsed time, peak memory and whether expected counts survived. A throughput target or live collector would need separate agreement. |
| Q3 | **Independent test design before implementation.** After matrix acceptance and approval of the fixture step, a fresh QA author uses the requirements, formats and test settings to create versioned synthetic inputs and a manifest of expected results. Include independent dates, offsets, sources, users, traffic mixes, the boundary families, and at least one four-file case. | A different fresh reviewer traces the expected results to physical rows. Freeze the reviewed inputs, clock settings, stable occurrence IDs, file/line maps, expected local findings, pairs, per-window memberships, excluded rows, diagnostics and run outcomes before implementation begins. Later compare CLI output to this version. Record and review any correction to the manifest. |
| Q4 | **One continuously active source.** Keep event rate, active keys, rule windows and allowed lateness fixed. Extend a chained burst across runs of duration D, 2D and 4D after warm-up. Plant isolated qualifying counterparts near the beginning, middle and end. Include an in-policy late counterpart whose event time falls in a still-eligible window. | Before execution, record D, rates, lateness, working-memory budget, measurement tolerance, observation points, and the independent expected memberships. All expected correlations survive, with their exact evidence and no duplicate alerts. Measure live retained records/bytes and process memory over time, including peak. At equal active load the steady working set stays within the declared bounds across durations. A steadily growing in-memory list for one open finding fails even if the number of open findings stays at one. |
| Q5 | **Eviction and capacity.** Hold duration fixed, vary active keys and burst density separately, then advance event time past the last eligible window plus allowed lateness and drain pending work. Exercise the declared capacity and an event beyond the supported lateness policy. | Record maximum active keys, pending events, memory and any temporary or durable storage. Compare pre-load, peak and post-drain live state. Expired per-event working state is reclaimed. Evidence and per-window membership for completed output remain retrievable. Inside the declared limits all expected findings survive. Beyond a limit, report or account for late, spilled, delayed, or dropped work per the stated policy and disclose any loss of coverage. |
| S1 | Run the README instructions from a clean checkout using the documented prerequisites. | Both single-file commands and a combined invocation reproduce their expected findings. Instructions explain rules, clock settings, diagnostics and the sample-only clock choice. |
| S2 | Include actual AI collaboration and supply a public GitHub repository containing the solution and run instructions. | Reconcile the text transcript through the agreed cutoff, review privacy redactions and exact files/history with the user, and record approval. After separately authorized publication, verify public access to the approved revision, README, solution and transcript. Evaluator acceptance of redactions remains open. |

**Memory interpretation.** The finite-file result must tolerate arbitrary record order (G3). A continuous design must state when it considers earlier event times complete, how much lateness it accommodates, and what happens outside that policy. With unbounded lateness, an exact result may need external history or deferred finalization. Document where sorting buffers, active window state, long-lived finding summaries and detailed evidence live. Output or storage can grow with the number of genuine matches even at constant traffic. Measure those bytes separately from resident working memory and account for external sorting or spill. Eviction must preserve the eligible subwindows needed for cases such as C3. Report measurements from the execution path actually exercised and label any continuous-service conclusions that remain design-only.

## 5. Decisions for review

| Decision and status | Why it matters | Check or resolution |
| --- | --- | --- |
| **Confirmed by user.** Sample auth clock and handling of unresolved time. | Controls eligibility for timed findings without losing usable content evidence. | I1–I3 and T1–T9. |
| **Confirmed for assessment tests.** Detection settings, inclusive windows, grouping, unordered finite-file behavior, cross-file evidence and invalid-input dispositions. | Exact findings depend on these semantics. Line counts are independent of thresholds. Production suitability requires representative labeled data. | D1–D3, E1–E6, B1–B8, G1–G4 and C1–C6. Recheck the sample totals after any change. |
| **Confirmed sequence.** Independent fixture authorship, separate review and frozen expectations precede implementation. | Independent expected results make discrepancies visible when exercising new data. | Q3. The next deliverable requires separate approval. |
| **Interface details for review.** Per-source clock settings, precedence for explicit offsets and reporting fields. | Operators need repeatable results and visibility into partial coverage. | O1–O2 and T1–T9. CLI flags, defaults and numeric exit codes remain open. |
| **Production exercise for review.** Memory budget, workload envelope and lateness policy are unset. D, 2D and 4D are comparative test durations. | Memory depends on active keys, input density, lateness and evidence volume. The brief specifies no production target. | Q2, Q4 and Q5. Freeze the resource limits and workload before measurement. Report any unverified continuous behavior. |
