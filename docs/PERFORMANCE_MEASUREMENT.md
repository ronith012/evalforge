# Performance Measurement (TRD-220 to TRD-223)

Status: **Measured once, locally. Not a benchmark suite and not run on the CI reference runner.**
Date: 2026-11-29 (TRD-222 and TRD-223 added 2026-11-30). Machine: macOS, Apple silicon. Python 3.13 (project environment).

| Target | Proposed value | Measured | Result |
|---|---|---|---|
| TRD-220: validate 10,000 JSONL cases | under 10 s | 0.10 s (one run, `parse_dataset_bytes`) | Within target |
| TRD-221: built-in evaluator on a 10 KiB output | under 1 ms per case | exact match: 0.033 ms per case (mean of 1,000) | Within target |
| TRD-222: persist one case record | under 5 ms on average | 0.033 ms per case (mean of 2,000 appends, with flush) | Within target |
| TRD-223: memory for a 50 MiB dataset | budget to be measured; loading must stream | 49 MiB file (60,248 cases): 2.3 s to load; peak memory rose by about 304 MiB | Open: the loader reads the whole file and builds every case, so it does not stream. A budget is needed. |

Notes:
- The targets are proposals in TRD §16. Making them gating would need a fixed reference runner and an owner decision.
- The measurements are single local runs. They show the order of magnitude, not a guaranteed figure.
