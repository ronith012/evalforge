# EvalForge: Product Status Report

Date: 2026-12-01. Basis: repository at `main` commit `519e863` (PR #1 merged), the CI run on that commit, the
uncommitted working-tree changes listed in §1, and the files listed in §7.
This is an engineering status report. It is not a release decision and not an evaluation of any model.

## 1. Summary

- **Stage:** pre-alpha. Functionally complete for the MVP scope in the PRD, apart from the open items in §5.
- **Tests:** 582 passing locally on macOS (working tree, project venv). The CI matrix passed on `519e863` (Linux, macOS and
  Windows; Python 3.11, 3.12 and 3.13). The working tree has changes not yet committed: `docs/TRACEABILITY.md` (eight rows
  moved to Verified), `tests/test_partly_closed.py` and `tests/test_log_levels.py`. These have not run in CI.
- **CI on `519e863`:** every job succeeded except the **DCO check on PR #1**, which failed because the branch's commits have no
  `Signed-off-by` lines. The owner asked for PR #1 to be merged as is. The DCO check is not a required status check.
  Jobs: test matrix, lint and strict type check, dependency audit, build and artifact check, wheel install on three
  operating systems, example workflow commands, secret scan (gitleaks v8.30.1).
- **Release:** not published. No tag, no package index entry. Publication is blocked on gate G-2 (trademark and index checks)
  for the proposed name `regressionforge` (OD-10).
- **Plan alignment:** Milestones 1 to 11 and 13 to 15 are complete. Milestone 12 (SQLite) is deferred by decision (OD-05).
  Milestone 16 is stopped at the owner decision request, as planned. Logging and verbosity flags were added outside the plan
  (see §2).

## 2. Milestone status against IMPLEMENTATION_PLAN

| Milestone | Plan status | Verified state | Gaps against the plan |
|---|---|---|---|
| M1 Foundation | Complete | Licence, metadata, zero runtime dependencies, CI skeleton | None |
| M2 Data models | Complete | Models, validation, canonical JSON, hashes | None recorded |
| M3 Datasets | Complete | JSON and JSONL loading, limits, BOM, CRLF, hashes | None recorded |
| M4 Target interface | Complete | Callables and references, timeouts, deep copy | None recorded |
| M5 Evaluators and registry | Complete | Six built-in evaluators; custom evaluators with fingerprints | D-7 (class rules): proposed resolution, not confirmed |
| M6 Runner | Complete | Sequential runner; records every case (NOT_EXECUTED for cases after an interruption or fault); per-target and run timeouts | None recorded |
| M7 Normalisation and persistence | Complete | Atomic writes, lock file, integrity hashes, reader | None recorded |
| M8 Reporting | Complete | Text and JSON reports, approved footer, schema | None (committed in 6ba80b8) |
| M9 Comparison | Complete | Refusals, overrides, categories, metrics | None (committed in 6ba80b8) |
| M10 Regression detection | Complete | Thresholds, findings, golden messages, exit status | Module is `regression.py`, not `regression/detector.py` (documented deviation) |
| M11 CLI and API | Complete | Six commands, exit codes, object API, progress lines, comparison text export | API is functions plus objects; a few design-level names are aliases, not separate classes |
| M12 SQLite | Deferred | Not started | By decision (OD-05). No work scheduled |
| M13 Security hardening | Complete (local) | Verification matrix (23 threats), static checks, network-disabled run, regex guard, pip-audit run, process-isolation reassessment, residual-risk sheet. Secret scan runs in CI and passes. | Residual risks RR-01 to RR-08 not accepted |
| M14 Integration and E2E | Complete | Quick start, seeded regression pair, traceability register, documentation checks, reason-code coverage (TST-DOC-006), example workflow commands in CI (TST-E2E-003) | None recorded |
| M15 Packaging and docs | Complete; CI runs and passes on GitHub | README, API and CLI references, CI workflow, governance files, DCO script, artifact check; wheel installs on Linux, macOS and Windows in CI | Owner decisions pending (see §5) |
| M16 Release readiness | Stopped for approval | Checklist evidence, risk list, release notes draft, decision request | Blocked on owner decisions; nothing published, as required |
| Logging and verbosity (TRD-190 to 194) | Outside the plan; added at the owner's request | Logger hierarchy with NullHandler; `-v`, `-vv`, `-q`, `--no-color` on every command; level tests | New CLI behaviour not in any approved milestone. Owner to confirm acceptance |

## 3. What works today (verified)

- **Command line:** `config validate`, `dataset validate`, `run`, `inspect`, `compare`, `report export`. Exit codes match
  CLI_SPECIFICATION §1.4. JSON output is one document on stdout; diagnostics go to stderr. Logs go to stderr and follow the
  verbosity flags.
- **Python API:** `Dataset`, `Suite`, `Run`, `Target.from_callable` and `from_reference`, the built-in evaluators,
  `compare`, `run_from_config`, `load_config`. The API and the CLI are checked against each other by parity tests.
- **Storage:** run directories with a manifest, `cases.jsonl`, and `summary.json`; SHA-256 hashes; a lock file; owner-only
  permissions on POSIX. Every case record carries the run ID and a case hash.
- **Comparison:** refuses incompatible runs unless an override is given; overrides are shown and recorded; `--strict`
  turns overrides into refusals. Runs with an unsupported schema major are refused.
- **Redaction:** target error text and evaluator messages are redacted before anything is written to disk.
- **Install from GitHub:** `uvx --from "git+https://github.com/ronith012/evalforge" evalforge --version` ran successfully
  against `519e863` on macOS (prints `0.0.0.dev0`).
- **Packaging:** the wheel installs in a clean environment on all three operating systems in CI.

## 4. Known limits (stated in the product, not hidden)

- Targets and custom evaluators are trusted code, not sandboxed (RR-01).
- Timeouts are best-effort; a timed-out call is not stopped (RR-02). A run that still has threads running says so in its summary.
- Regex matching has no timeout; nested repeats are refused, other slow patterns are not detected (RR-03).
- Hashes detect accidental changes, not deliberate rewrites (RR-04).
- Redaction is heuristic (RR-05).
- The dataset loader reads the whole file. On a 49 MiB file the peak was about +304 MiB; no memory budget is set (TRD-223).
- No model-based evaluators. Results are not safety or correctness claims.

## 5. Open items that block or qualify a release

Owner decisions (each needs a yes, no, or alternative from the owner):

| ID | Item | Needed |
|---|---|---|
| OD-10 | Distribution name | Confirm `regressionforge` (proposed 2026-11-08). Gate G-2 (trademark and other indexes) is not run, so publication stays blocked |
| OD-01 | Copyright year | Confirmed at publication |
| OD-17 | Code of conduct enforcement contact | Provide a contact; placeholder in CODE_OF_CONDUCT.md |
| OD-20 | Private security reporting channel | Provide a channel; placeholder in SECURITY.md |
| OD-24 | Secret-scanning tool | Confirm gitleaks v8.30.1 (running in CI) |
| OD-32 | DCO policy | PR #1 merged with a failing DCO check. Decide: sign off existing commits, or accept unsigned history. `scripts/check_dco.py` is in place |
| D-7 | Evaluator classes versus target classes | Confirm the proposed resolution |
| — | Coverage tool (TRD-236) | Approve a tool. Coverage is not measured |
| — | TRD-223 memory budget for the dataset loader | Set a budget or accept the current behaviour |
| — | Sdist contents (tests and examples kept in the sdist, excluded from the wheel) | Confirm |
| — | CI action versions (checkout v4, setup-uv v6, upload-artifact v4; newer versions exist) | Decide whether to upgrade |
| — | Residual risks RR-01 to RR-08 | Written acceptance or rejection for each |
| — | Logging scope (§2) | Confirm the logging flags are accepted as built |
| — | Milestone 16 | Decide whether to proceed once the items above are settled |

Other open decisions in OPEN_DECISIONS (OD-07, OD-14, OD-16, OD-19, OD-23, OD-29) are marked open and are not needed for the
MVP release, except where a milestone names them.

Engineering items:

- The traceability register has **2 Open** rows and **7 Partly** rows (`docs/TRACEABILITY.md`; eight rows moved to Verified
  in the working tree, not yet committed). Partly rows: PRD-F-030, PRD-NF-005, TRD-001, TRD-081, TRD-117, TRD-151, TRD-235.
  TRD-117 may be Not applicable, which is a scope decision.
- Not verified: Linux and Windows behaviour beyond the CI matrix; the git install on Linux and Windows; coverage (not measured);
  performance targets (not measured); the uncommitted tests have not run in CI.

## 6. Using EvalForge from GitHub

**Available now**

1. **Clone and run locally** (the path that is verified):
   ```sh
   git clone https://github.com/ronith012/evalforge.git
   cd evalforge
   uv sync --locked
   uv run pytest
   cd examples/quickstart && uv run --project ../.. evalforge run
   ```
2. **Install as a tool from GitHub** (verified on macOS against `519e863`):
   ```sh
   uvx --from "git+https://github.com/ronith012/evalforge" evalforge --version
   ```
3. **Read the documentation** on GitHub: README, `docs/CLI_REFERENCE.md`, `docs/API_REFERENCE.md`,
   `docs/SECURITY_VERIFICATION_MATRIX.md`, `docs/TRACEABILITY.md`.
4. **Report problems:** issue templates (bug report, feature request) and a pull-request template with the checks and the
   DCO sign-off. Security reports go to SECURITY.md, not public issues.
5. **Watch CI:** the workflow runs on pushes and pull requests (see the badge in the README).

**Not yet available, or unverified**

- **GitHub Actions step.** `examples/github-actions/evalforge-summary.yml` is pinned to commit `05a6f31`, not to `main`.
  It uses `actions/checkout@v4`, `astral-sh/setup-uv@v6` and `actions/upload-artifact@v4`. It has not been run from outside
  this repository.
- **Install from PyPI.** Blocked (OD-10, gate G-2).
- **Releases and tags.** None. A release needs owner approval (RELEASE_CHECKLIST §1).
- **Pull requests from outside.** The DCO check ran on PR #1 and failed. External contributions should wait for the DCO policy
  (OD-32) to be decided (CONTRIBUTING.md).

## 7. Files checked

- Source: 37 modules under `src/evalforge` (about 6,850 lines), including the CLI, API, runner, storage, comparison,
  regression, reporting, logging, and security-relevant modules.
- Tests: 28 test files (about 6,700 lines), plus fixtures and a golden output file. Two test files are not yet committed.
- Specifications: PRD, TRD, architecture, data models, CLI and API design, security, threat model, data handling,
  artifact integrity, test strategy, evaluation methodology, implementation plan, open decisions, traceability register.
- Records: milestone records 1 to 16; release checklist and evidence; residual-risk sheet; tooling verification.
- Infrastructure: `.github/workflows/ci.yml`, issue and pull-request templates, `.gitleaks.toml`, `scripts/`, `pyproject.toml`,
  `uv.lock`, `.gitignore`.
- Examples: quick start and seeded regression pair (synthetic), summary-only workflow.

This was a file-level review and a status check, not a line-by-line audit.

## 8. Changes since the 2026-10-31 report

These were out of date in the earlier report and are now resolved:

- M8 to M10 are marked committed in the plan (6ba80b8).
- The CI header comment no longer says "not yet executed".
- Gate G-1 is ticked in RELEASE_CHECKLIST §3 (evidence: docs/TOOLING_VERIFICATION.md).
- The secret scan has run in CI and passes. It is no longer "pending owner permission".
- The duplicate `* 2` files in the working tree were removed after the owner asked for cleanup (84 files, after checking that the originals were newer or identical).
- TST-E2E-003 (example workflow commands in CI) and TST-DOC-006 (reason-code coverage) are done.
- The "19 Open" count in the earlier report is now 2 Open. Eight Partly rows moved to Verified.
- The earlier report said the package name was undecided. `regressionforge` is now proposed (OPEN_DECISIONS §7). It still needs gate G-2.

## 9. Recommended next steps

1. Owner decisions in §5, starting with the name (OD-10 and G-2), the reporting channel (OD-20) and the enforcement contact (OD-17).
2. Decide the DCO policy (OD-32). Then either sign off the existing commits or accept the unsigned history, and record which.
3. Commit the working-tree changes (the register update and the two test files) on a branch, open a pull request, and let CI run them.
4. Close or accept the 2 Open and 7 Partly register rows.
5. Test the git install on a clean Linux and Windows machine and record the result. Repin the GitHub Actions example to the current commit once the owner approves it.
6. Decide on a pre-release tag only after 1 to 5. Publication stays blocked until G-2 is recorded.
