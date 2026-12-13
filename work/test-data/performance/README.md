# Finite-file workload checks

The checked-in folders [1000/](1000/) and [10000/](10000/) each hold two logs and the corresponding clock config. The ordinary pytest command checks their hashes and output evidence. After the [environment setup](../../../README.md#run-from-the-repository-root), run just these two checks from the repository root with `.\.venv\Scripts\python -m pytest -q work/tests/test_workloads.py` in PowerShell or `.venv/bin/python -m pytest -q work/tests/test_workloads.py` on GNU/Linux.

Each size splits physical lines equally between web and auth. Most web requests fetch the catalog successfully. Most auth records show an accepted public key. The same 32 routine clients cycle through both sources. Two planted episodes exercise the enabled rules.

| Episode | Expected findings | Evidence |
| --- | --- | --- |
| Repeated web and SSH login failures from one source | W-LOGIN, A-LOGIN and one X-LOGIN linking them | Lines 51–54 in each file. All eight occurrences belong to one correlation window. |
| Three admin requests denied from a second source | W-ADMIN | Web lines 497–499 at the smaller size and 4997–4999 at the larger size. |

Both runs should complete with four logical findings and zero diagnostics. The JSON oracle gives the accepted settings reference, exact evidence, expected event counts and SHA-256 hashes for the checked-in ASCII files with LF endings. A reference such as `A51` means physical line 51 of the selected size's auth file. [Oracle](oracle.json)

## Optional GNU/Linux measurement

From the repository root with GNU time installed, run:

```sh
python3 -B work/tests/benchmark.py
```

The runner measures the foreground CLI using the same two checked-in log pairs and configs. It writes the report and timing output to a temporary directory, then checks the result against the oracle. Elapsed time includes CLI startup, reading, detection and output. Peak resident memory is reported in KiB. Hash verification and oracle comparison take place outside the measured process. The default pytest suite performs correctness checks only.
