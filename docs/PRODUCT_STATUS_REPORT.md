# EvalForge: Product Status Report

Date: 2026-10-31. Basis: repository at `main` commit `3acfaab`, CI run on that commit, and the files listed in §7.
This is an engineering status report. It is not a release decision and not an evaluation of any model.

## 1. Summary

- **Stage:** pre-alpha. Functionally complete for the MVP scope in the PRD, apart from the open items in §5.
- **Tests:** 546 passing on Python 3.11, 3.12 and 3.13 (local). Hundreds of tests cover datasets, evaluators, runner,
  storage, comparison, regression, CLI, API, security, documentation and traceability.
- **CI:** green on `main` (`3acfaab`): Linux, macOS and Windows test matrix across three Python versions, lint, strict
  type check, dependency audit, build and artifact check, secret scan (gitleaks). The DCO job is skipped on pushes.
- **Release:** not published. No tag, no package index entry. Publication is blocked on the distribution name (OD-10).
- **Alignment with the plan:** milestones 1 to 11 are complete and approved. Milestones 13 to 15 are complete with
  open items. Milestone 12 (SQLite) is deferred by decision. Milestone 16 is stopped at the decision request, as planned.

## 2. Milestone status against IMPLEMENTATION_PLAN

| Milestone | Plan status | Verified state | Gaps against the plan |
|---|---|---|---|
| M1 Foundation | Complete | Licence, metadata, zero runtime dependencies, CI skeleton | None |
| M2 Data models | Complete | Models, validation, canonical JSON, hashes | None recorded |
| M3 Datasets | Complete | JSON and JSONL loading, limits, BOM, CRLF, hashes | None recorded |
| M4 Target interface | Complete | Callables and references, timeouts, deep copy | None recorded |
| M5 Evaluators and registry | Complete | Six built-in evaluators; custom evaluators with fingerprints | D-7 (class rules): proposed resolution, not confirmed |
| M6 Runner | Complete | Sequential runner, per-target and run timeouts, interruption | None recorded |
| M7 Normalisation and persistence | Complete | Atomic writes, lock file, integrity hashes, reader | None recorded |
| M8 Reporting | Complete | Text and JSON reports, approved footer, schema | Record not yet marked "committed" in the plan table (now on `main`) |
| M9 Comparison | Complete | Refusals, overrides, categories, metrics | Record not yet marked "committed" in the plan table |
| M10 Regression detection | Complete | Thresholds, findings, golden messages, exit status | Module is `regression.py`, not `regression/detector.py` (documented deviation) |
| M11 CLI and API | Complete | Six commands, exit codes, object API, progress lines, comparison text export | API is functions plus objects; a few design-level names are aliases, not separate classes |
| M12 SQLite | Deferred | Not started | By decision (OD-05). No work scheduled |
| M13 Security hardening | Complete (local) | Verification matrix (23 threats), static checks, network-disabled run, regex guard, audit run, process-isolation reassessment, residual-risk sheet | Secret scan now runs in CI and passes; residual risks not accepted |
| M14 Integration and E2E | Complete (local) | Quick start, seeded regression pair, traceability register, documentation checks | TST-E2E-003 (example CI commands run in CI) and TST-DOC-006 (reason-code coverage) not done |
| M15 Packaging and docs | Complete (local); CI not run | README, API and CLI references, CI workflow, governance files, DCO script, artifact check | The plan says "CI not run"; CI now runs and passes. Owner decisions pending (see §5) |
| M16 Release readiness | Stopped for approval | Checklist evidence, risk list, release notes draft, decision request | Blocked on owner decisions; nothing published, as required |

## 3. What works today (verified)

- **Command line:** `config validate`, `dataset validate`, `run`, `inspect`, `compare`, `report export`. Exit codes match
  CLI_SPECIFICATION §1.4. JSON output is one document on stdout; diagnostics go to stderr.
- **Python API:** `Dataset`, `Suite`, `Run`, `Target.from_callable` and `from_reference`, the built-in evaluators,
  `compare`, `run_from_config`, `load_config`. The API and the CLI are checked against each other by parity tests.
- **Storage:** run directories with a manifest, `cases.jsonl`, and `summary.json`; SHA-256 hashes; a lock file; owner-only
  permissions on POSIX.
- **Comparison:** refuses incompatible runs unless an override is given; overrides are shown and recorded; `--strict`
  turns overrides into refusals.
- **Packaging:** the wheel installs in a clean environment and `evalforge --version` runs (checked on macOS).

## 4. Known limits (stated in the product, not hidden)

- Targets and custom evaluators are trusted code, not sandboxed (RR-01).
- Timeouts are best-effort; a timed-out call is not stopped (RR-02).
- Regex matching has no timeout; nested repeats are refused, other slow patterns are not detected (RR-03).
- Hashes detect accidental changes, not deliberate rewrites (RR-04).
- Redaction is heuristic (RR-05).
- No model-based evaluators. Results are not safety or correctness claims.

## 5. Open items that block or qualify a release

Owner decisions:

| ID | Item | Needed |
|---|---|---|
| OD-10 | Distribution name (`evalforge` is used on PyPI) | Choose a name; then gate G-2 checks (trademark, index) |
| OD-01 | Copyright year | Confirmed at publication |
| OD-17 | Code of conduct enforcement contact | Provide a contact; placeholder is in the file |
| OD-20 | Private security reporting channel | Provide a channel; placeholder in SECURITY.md |
| OD-24 | Secret-scanning tool | Confirm gitleaks (currently proposed) |
| OD-32 | DCO enforcement method | Confirm `scripts/check_dco.py` (proposed) |
| D-7 | Evaluator classes versus target classes | Confirm the proposed resolution |
| — | Sdist contents (tests and examples kept in the sdist, excluded from the wheel) | Confirm |
| — | Action versions in CI (checkout v4, setup-uv v6; newer exist) | Decide |
| — | Residual risks RR-01 to RR-08 | Written acceptance or rejection |

Other open decisions in OPEN_DECISIONS (OD-07, OD-14, OD-16, OD-19, OD-23, OD-29) are marked open and are not needed for the
MVP release, except where a milestone names them.

Engineering items:

- 19 requirements are listed as **Open** in `docs/TRACEABILITY.md` (no test yet). Each needs a test, a deferral, or an
  accepted gap.
- Milestone 14 gaps: TST-E2E-003 and TST-DOC-006 (see §2).
- Not verified: Linux and Windows behaviour beyond the CI matrix; the installation from the git URL; coverage (not measured);
  performance targets (not measured).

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
2. **Read the documentation** on GitHub: README, `docs/CLI_REFERENCE.md`, `docs/API_REFERENCE.md`,
   `docs/SECURITY_VERIFICATION_MATRIX.md`, `docs/TRACEABILITY.md`.
3. **Report problems:** issue templates (bug report, feature request) and a pull-request template with the checks and the
   DCO sign-off. Security reports go to SECURITY.md, not public issues.
4. **Watch CI:** the workflow runs on pushes and pull requests (see the badge in the README).

**Not yet available, or unverified**

- **Install from GitHub as a tool** (`uv tool install --from git+https://github.com/ronith012/evalforge ...`). The
  workflow example uses this with placeholders; it has not been run.
- **Use as a GitHub Actions step.** `examples/github-actions/evalforge-summary.yml` is an example only. Replace
  `OWNER/REPO/COMMIT_SHA`, and check the action versions before use. It has not run.
- **Install from PyPI.** Blocked (OD-10).
- **Releases and tags.** None. A release needs owner approval (RELEASE_CHECKLIST §1).
- **Pull requests from outside.** The DCO check runs on pull requests but has not yet run on one. External contributions are
  not accepted until it has (CONTRIBUTING.md).

## 7. Files checked

- Source: 35 modules under `src/evalforge` (about 6,700 lines), including the CLI, API, runner, storage, comparison,
  regression, reporting, and security-relevant modules.
- Tests: about 6,200 lines across 22 test files, plus fixtures and a golden output file.
- Specifications: PRD, TRD, architecture, data models, CLI and API design, security, threat model, data handling,
  artifact integrity, test strategy, evaluation methodology, implementation plan, open decisions, traceability register.
- Records: milestone records 1 to 16; release checklist and evidence; residual-risk sheet; tooling verification.
- Infrastructure: `.github/workflows/ci.yml`, issue and pull-request templates, `.gitleaks.toml`, `scripts/`, `pyproject.toml`,
  `uv.lock`, `.gitignore`.
- Examples: quick start and seeded regression pair (synthetic), summary-only workflow.

This was a file-level review and a status check, not a line-by-line audit.

## 8. Documentation that is now out of date

- `IMPLEMENTATION_PLAN.md` progress table: M8 to M10 still show "Committed: No" (they are on `main`).
- `IMPLEMENTATION_PLAN.md` M15 row: "CI not run". CI runs and passes on GitHub.
- `.github/workflows/ci.yml` header comment: "Not yet executed on GitHub". It has been executed.
- `RELEASE_CHECKLIST.md` §3: "G-1 not yet run". `docs/TOOLING_VERIFICATION.md` records it as done.
- The 63 duplicate `* 2` files in the working tree are untracked, so they are not on GitHub, but they make local test and
  type-check runs noisy until they are removed.

## 9. Recommended next steps

1. Owner decisions in §5, starting with the distribution name, the reporting channel and the enforcement contact.
2. Remove the duplicate files (with approval) and update the stale documents in §8.
3. Confirm the DCO and secret-scan methods, then open one pull request to exercise the DCO job end to end.
4. Close or accept the 19 open traceability rows, and run the two missing Milestone 14 checks.
5. Test the GitHub install path (`uv tool install --from git+...`) on a clean machine and record the result.
6. Decide on a pre-release tag only after 1 to 5. Publication stays blocked until the name is settled.
