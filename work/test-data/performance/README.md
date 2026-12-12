# Finite-file performance fixture

From the repository root, generate both sizes into a dedicated scratch directory. The generator writes `webserver.log` and `auth.log` under `1000/` and `10000/` there and replaces those four files on a rerun.

```text
python work/test-data/performance/materialize.py work/test-data/performance/generated
```

Each size splits physical lines equally between web and auth. Most web requests fetch the catalog successfully. Most auth records show an accepted public key. The same 32 routine clients cycle through both sources. Two planted episodes exercise the enabled rules.

| Episode | Expected findings | Evidence |
| --- | --- | --- |
| Repeated web and SSH login failures from one source | W-LOGIN, A-LOGIN and one X-LOGIN linking them | Lines 51–54 in each file. All eight occurrences belong to one correlation window. |
| Three admin requests denied from a second source | W-ADMIN | Web lines 497–499 at the smaller size and 4997–4999 at the larger size. |

Both runs should complete with four logical findings and zero diagnostics. The JSON oracle gives the accepted settings reference, exact evidence, expected event counts and SHA-256 hashes for the generated ASCII files with LF endings. A reference such as `A51` means physical line 51 of the selected size's auth file. [Oracle](oracle.json)

## Later CLI measurement

Use the same GNU/Linux environment, runtime, CLI revision, enabled rules, output format and storage location for both sizes. Generate the data first. Launch the CLI directly as one foreground process with both input files and the oracle's auth clock settings. Use GNU time once per size with this command pattern.

```sh
/usr/bin/time -f 'elapsed_seconds=%e peak_rss_KiB=%M' -o timing.txt CLI [settings] webserver.log auth.log > findings.txt
```

Substitute the documented invocation and use a separate results directory for each size. Elapsed wall time in seconds includes process startup, file reads, parsing, detection, output and exit. Peak resident memory in KiB is the process high-water mark over that same run. Fixture generation and later comparison with the oracle are outside the timed interval. If a duration displays as 0.00 s, record it as below the timer's display resolution.

Record the environment and runtime versions, CLI revision, effective settings, input size, observed event count, time, peak memory and whether findings, memberships and diagnostics match the oracle. These two observations provide a basic comparison of finite-file runs.
