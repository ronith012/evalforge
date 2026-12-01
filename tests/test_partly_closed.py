# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Tests that close the partly verified requirements (see docs/TRACEABILITY.md).

Covers PRD-F-015, PRD-NF-008, TRD-075, TRD-117 (not applicable, see the register), TRD-131, TRD-164,
TRD-217 and TRD-218.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Mapping
from pathlib import Path

import pytest

from cli_project import Project, invoke
from evalforge import api
from evalforge.canon import JSONValue
from evalforge.datasets import Dataset
from evalforge.errors import EvalForgeError
from evalforge.evaluators.builtin import ExactMatch
from evalforge.models import Case, EvaluatorResult
from evalforge.objects import Suite
from evalforge.reporting.text import render_run
from evalforge.status import Status
from evalforge.targets import from_callable

SECRET: str = "sk-" + "TEST" + "0123456789abcdefXYZ"


def _echo(case_input: object) -> object:
    assert isinstance(case_input, dict)
    return case_input["q"]


def _one_case_dataset() -> Dataset:
    return Dataset.from_cases([Case(id="c1", input={"q": "x"}, expected="x")])


# PRD-F-015: the manifest records the run's identity and environment -------------------------------


def test_manifest_records_the_required_run_fields(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    _, out, _ = invoke(capsys, ["run", "--config", str(project.config), "--format", "json"])
    manifest = json.loads(
        (Path(json.loads(out)["stored"]) / "manifest.json").read_text(encoding="utf-8")
    )
    for key in (
        "run_id",
        "schema_version",
        "status",
        "dataset",
        "target",
        "evaluators",
        "io_mode",
        "redaction",
    ):
        assert key in manifest, key
    assert manifest["status"] == "COMPLETED"
    assert "evalforge_version" in json.dumps(manifest)


# PRD-NF-008: every stored case carries the run ID and its case hash --------------------------


def test_stored_case_records_carry_run_and_case_identity(
    project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    _, out, _ = invoke(capsys, ["run", "--config", str(project.config), "--format", "json"])
    run_dir = Path(json.loads(out)["stored"])
    run_id = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))["run_id"]
    records = [
        json.loads(line)
        for line in (run_dir / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert records
    for record in records:
        assert record["run_id"] == run_id
        assert record["case_sha256"].startswith("sha256:")


# TRD-075: a run with threads still running says so in the summary --------------------------------


def test_summary_warns_about_timed_out_threads_still_running(tmp_path: Path) -> None:
    def slow(value: object) -> object:
        time.sleep(0.6)
        return "late"

    suite = Suite([_exact()], timeout_seconds=0.05, grace_seconds=0.0)
    run = suite.run(_one_case_dataset(), from_callable(slow), run_root=tmp_path)
    assert "may still be running" in render_run(run.stored)


def _exact() -> ExactMatch:
    return ExactMatch(name="exact")


# TRD-131: runs with an unsupported schema major cannot be compared ---------------------------


def test_comparison_refuses_a_run_with_an_unsupported_schema_major(tmp_path: Path) -> None:
    suite = Suite([_exact()])
    baseline = suite.run(_one_case_dataset(), from_callable(_echo), run_root=tmp_path)
    candidate = suite.run(_one_case_dataset(), from_callable(_echo), run_root=tmp_path)
    assert baseline.path is not None and candidate.path is not None
    manifest_path = candidate.path / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["schema_version"] = "2.0"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(EvalForgeError) as exc:
        api.compare_stored(str(baseline.run_id), str(candidate.run_id), run_root=tmp_path)
    assert exc.value.code == "SCHEMA_VERSION_UNSUPPORTED"


# TRD-164: with --format json, stdout is one JSON document even on failure --------------------


@pytest.mark.parametrize(
    "argv",
    [
        ["dataset", "validate", "missing.jsonl", "--format", "json"],
        ["inspect", "deadbeefdeadbeef", "--format", "json"],
        ["compare", "deadbeefdeadbeef", "cafecafecafecafe", "--format", "json"],
    ],
)
def test_json_failures_print_one_json_document_on_stdout(
    argv: list[str], project: Project, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out, _ = invoke(capsys, [*argv[:0], *argv])
    assert code != 0
    assert isinstance(json.loads(out), dict)


# TRD-217: dataset content never triggers an import -------------------------------------------


def test_dataset_content_never_imports_a_module(tmp_path: Path) -> None:
    name = "phantom_module_for_trd217"
    sys.modules.pop(name, None)
    dataset = Dataset.from_cases(
        [Case(id="c1", input={"q": f"{name}:run", "callable": f"{name}:run"}, expected="x")]
    )
    Suite([_exact()]).run(dataset, from_callable(_echo), run_root=tmp_path)
    assert name not in sys.modules


# TRD-218: evaluator messages are redacted before storage -------------------------------------


class _LeakyEvaluator:
    name = "leaky"
    type_name = "custom"
    version = "1.0"
    requires_expected = False
    parameters: Mapping[str, JSONValue] = {}

    def identity(self) -> dict[str, str]:
        return {"module": "tests", "qualname": "_LeakyEvaluator"}

    def evaluate(self, case: Case, output: object, duration_ms: float) -> EvaluatorResult:
        return EvaluatorResult(
            name="leaky",
            status=Status.FAIL,
            score=0.0,
            reason_code="CUSTOM_FAIL",
            message=f"the output contains {SECRET}",
        )


def test_evaluator_messages_are_redacted_before_storage(tmp_path: Path) -> None:
    suite = Suite([_LeakyEvaluator()])
    run = suite.run(_one_case_dataset(), from_callable(_echo), run_root=tmp_path)
    assert run.path is not None
    stored = (run.path / "cases.jsonl").read_text(encoding="utf-8")
    assert SECRET not in stored
    assert "[REDACTED:" in stored
