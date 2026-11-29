# Performance Measurement (TRD-220 to TRD-223)

Status: **Measured once, locally. Not a benchmark suite and not run on the CI reference runner.**
Date: 2026-11-29. Machine: macOS, Apple silicon. Python 3.13 (project environment).

| Target | Proposed value | Measured | Result |
|---|---|---|---|
| TRD-220: validate 10,000 JSONL cases | under 10 s | 0.10 s (one run, `parse_dataset_bytes`) | Within target |
| TRD-221: built-in evaluator on a 10 KiB output | under 1 ms per case | exact match: 0.033 ms per case (mean of 1,000) | Within target |
| TRD-222: persist one case record | under 5 ms on average | not measured | Open |
| TRD-223: memory for a 50 MiB dataset | budget to be measured | not measured | Open |

Notes:
- The targets are proposals in TRD §16. Making them gating would need a fixed reference runner and an owner decision.
- The measurements are single local runs. They show the order of magnitude, not a guaranteed figure.
